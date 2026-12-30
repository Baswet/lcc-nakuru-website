<?php
declare(strict_types=1);
// Event banners and sermons: one private file each, edited in the admin, read by the public feeds in api/.
// The first records come from data/banners.json and data/content.json ("videos"); a record added there later joins by itself.

const LCC_ZONE = 'Africa/Nairobi';

function lcc_store_file(string $name): string { return LCC_PRIVATE . '/store-' . $name . '.json'; }

function lcc_store_seed(string $name): array {
    if ($name === 'banners') { $j = json_decode((string)@file_get_contents(LCC_ROOT . '/data/banners.json'), true); return is_array($j) ? $j : []; }
    if ($name === 'devotions') { $j = json_decode((string)@file_get_contents(LCC_ROOT . '/data/devotions.json'), true); return is_array($j) ? array_map(function ($d) { unset($d['_sizes'], $d['theme']); return $d; }, $j) : []; }
    if ($name === 'homes') { $j = json_decode((string)@file_get_contents(LCC_ROOT . '/data/home-churches.json'), true); return is_array($j) ? $j : []; }
    return array_map(function ($v) { return $v + ['description' => '', 'thumb' => '', 'featured' => false, 'status' => 'published', 'created' => '', 'updated' => '']; }, lcc_read_content()['videos'] ?? []);
}

function lcc_store(string $name): array {
    $j = is_file(lcc_store_file($name)) ? json_decode((string)file_get_contents(lcc_store_file($name)), true) : null;
    $s = is_array($j) && isset($j['items']) ? $j : ['items' => [], 'known' => []];
    foreach (lcc_store_seed($name) as $x) { if (!in_array($x['id'], $s['known'], true)) { $s['items'][] = $x; $s['known'][] = $x['id']; } }
    return $s;
}

/** Change a store while nobody else can: $fn gets the items and returns the new ones, or null to leave them alone. */
function lcc_store_change(string $name, callable $fn): bool {
    $lock = fopen(LCC_PRIVATE . '/store.lock', 'c'); if (!$lock || !flock($lock, LOCK_EX)) { return false; }
    $s = lcc_store($name); $new = $fn($s['items']); $ok = false;
    if (is_array($new)) {
        $f = lcc_store_file($name); $dir = LCC_PRIVATE . '/backups'; if (!is_dir($dir)) { mkdir($dir, 0700, true); }
        if (is_file($f)) {
            copy($f, $dir . '/' . $name . '-' . date('Ymd-His') . '.json');
            $old = glob($dir . '/' . $name . '-*.json') ?: []; sort($old); foreach (array_slice($old, 0, -40) as $o) { unlink($o); }
        }
        $s['items'] = array_values($new); $s['known'] = array_values(array_unique(array_merge($s['known'], array_column($new, 'id')))); $s['saved'] = date('c');
        $ok = lcc_put_json($f, $s);
    }
    flock($lock, LOCK_UN); fclose($lock);
    return $ok;
}

function lcc_now(): DateTime { return new DateTime('now', new DateTimeZone(LCC_ZONE)); }
function lcc_when(string $s): ?DateTime { try { return $s === '' ? null : new DateTime($s, new DateTimeZone(LCC_ZONE)); } catch (Exception $e) { return null; } }

/** When an event is over. Same rule as over() in assets/js/stage.js and ends() in tools/event_stage.py. */
function lcc_banner_ends(array $b): DateTime {
    $s = $b['start_time'] ?? ''; $e = $b['end_time'] ?? ''; $d = ($b['end'] ?? '') ?: ($b['start'] ?? '');
    $t = lcc_when($d . ' ' . ($e ?: ($s >= '18:00' ? '06:00' : '23:59'))) ?? lcc_now();
    return $d === ($b['start'] ?? '') && $s !== '' && $t->format('H:i') <= $s ? $t->modify('+1 day') : $t;
}
/** draft, archived, scheduled, expired or published */
function lcc_banner_state(array $b, ?DateTime $now = null): string {
    $now = $now ?? lcc_now(); $st = $b['status'] ?? 'draft'; if ($st !== 'published') { return $st === 'archived' ? 'archived' : 'draft'; }
    $to = lcc_when($b['show_until'] ?? ''); if (lcc_banner_ends($b) <= $now || ($to && $to <= $now)) { return 'expired'; }
    $from = lcc_when($b['show_from'] ?? ''); return $from && $from > $now ? 'scheduled' : 'published';
}
function lcc_banner_sort(array $a): array { usort($a, function ($x, $y) { return [empty($x['featured']) ? 1 : 0, $x['order'] ?? 99, $x['start']] <=> [empty($y['featured']) ? 1 : 0, $y['order'] ?? 99, $y['start']]; }); return $a; }
function lcc_banner_public(array $b): array { if (($b['info_url'] ?? '') === '' && is_file(LCC_ROOT . '/whats-on-' . $b['id'] . '.html')) { $b['info_url'] = 'whats-on-' . $b['id'] . '.html'; } return array_diff_key($b, array_flip(['created', 'updated', 'created_by', 'updated_by', 'status', 'artwork', 'show_from', 'programme', 'speakers', 'details', 'off_home'])); }
function lcc_sermon_sort(array $a): array { $a = array_values($a); foreach ($a as $k => $v) { $a[$k]['_k'] = $k; } usort($a, function ($x, $y) { return [$y['date'] ?? '', $y['order'] ?? 0, $x['_k']] <=> [$x['date'] ?? '', $x['order'] ?? 0, $y['_k']]; }); return array_map(function ($v) { unset($v['_k']); return $v; }, $a); }

/** A public feed. The browser asks each time and gets "304 not changed" until something is saved, starts or ends. */
function lcc_feed(array $data): void {
    $j = (string)json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE); $tag = '"' . md5($j) . '"';
    header('Content-Type: application/json; charset=utf-8'); header('X-Content-Type-Options: nosniff'); header('Cache-Control: no-cache'); header('ETag: ' . $tag);
    if (str_replace(['W/', '-gzip', '-br'], '', (string)($_SERVER['HTTP_IF_NONE_MATCH'] ?? '')) === $tag) { http_response_code(304); exit; }
    echo $j; exit;
}

/** Store an uploaded picture as WebP at two widths. Returns [path, message]; the path is '' when it was refused. */
function lcc_picture(?array $f, string $name): array {
    if (!$f || ($f['error'] ?? UPLOAD_ERR_NO_FILE) === UPLOAD_ERR_NO_FILE) { return ['', '']; }
    if (in_array($f['error'], [UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE], true) || ($f['size'] ?? 0) > 8 * 1048576) { return ['', 'That picture is too large. Use one under 8 MB.']; }
    if ($f['error'] !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'])) { return ['', 'The picture did not arrive. Please try again.']; }
    $i = @getimagesize($f['tmp_name']); $ext = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png', IMAGETYPE_WEBP => 'webp'][$i ? $i[2] : 0] ?? '';
    if ($ext === '') { return ['', 'Only JPG, PNG or WebP pictures can be used.']; }
    if ($i[0] * $i[1] > 40000000) { return ['', 'That picture has too many pixels. Make it smaller than 7000 by 5000.']; }
    $dir = LCC_ROOT . '/assets/uploads'; if (!is_dir($dir)) { mkdir($dir, 0755, true); }
    $base = 'assets/uploads/' . $name . '-' . bin2hex(random_bytes(4));
    if (!function_exists('imagecreatefromstring') || !function_exists('imagewebp')) {
        if (!move_uploaded_file($f['tmp_name'], LCC_ROOT . "/$base.$ext")) { return ['', 'The picture could not be saved.']; }
        chmod(LCC_ROOT . "/$base.$ext", 0644); return ["$base.$ext", ''];
    }
    @ini_set('memory_limit', '256M'); $im = @imagecreatefromstring((string)file_get_contents($f['tmp_name'])); if (!$im) { return ['', 'That picture could not be read.']; }
    if ($ext === 'jpg' && function_exists('exif_read_data')) { $r = [3 => 180, 6 => 270, 8 => 90][@exif_read_data($f['tmp_name'])['Orientation'] ?? 0] ?? 0; if ($r) { $im = imagerotate($im, $r, 0); } }
    $w = imagesx($im); $h = imagesy($im);
    foreach (['' => 1800, '-s' => 800] as $sfx => $max) {
        $nw = min($w, $max); $nh = (int)round($h * $nw / $w); $o = imagecreatetruecolor($nw, $nh); imagealphablending($o, false); imagesavealpha($o, true);
        imagecopyresampled($o, $im, 0, 0, 0, 0, $nw, $nh, $w, $h); $ok = imagewebp($o, LCC_ROOT . "/$base$sfx.webp", 84); if (!$ok) { return ['', 'The picture could not be saved.']; }
        chmod(LCC_ROOT . "/$base$sfx.webp", 0644);
    }
    return ["$base.webp", ''];
}
function lcc_picture_size(string $p): array { $i = $p === '' ? false : @getimagesize(LCC_ROOT . '/' . $p); return $i ? [$i[0], $i[1]] : [0, 0]; }
function lcc_link(string $s): bool { return $s === '' || preg_match('~^https://[^\s"<>]+$~', $s) || preg_match('~^[a-z0-9-]+\.html(#[A-Za-z0-9-]+)?$~', $s); }

function lcc_youtube_id(string $s): string {
    $s = trim($s); if (preg_match('~^[A-Za-z0-9_-]{11}$~', $s)) { return $s; }
    return preg_match('~^https?://(?:www\.|m\.|music\.)?(?:youtube(?:-nocookie)?\.com/(?:watch\?(?:[^#\s]*&)?v=|embed/|shorts/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])~', $s, $m) ? $m[1] : '';
}
/** Title and channel from YouTube's open oEmbed address: no key. Null when it does not answer; the form still works by hand. */
function lcc_youtube_about(string $id): ?array {
    $u = 'https://www.youtube.com/oembed?format=json&url=' . rawurlencode('https://www.youtube.com/watch?v=' . $id);
    if (function_exists('curl_init')) { $c = curl_init($u); curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 6, CURLOPT_CONNECTTIMEOUT => 4]); $r = curl_exec($c); $code = (int)curl_getinfo($c, CURLINFO_HTTP_CODE); }
    else { $r = @file_get_contents($u, false, stream_context_create(['http' => ['timeout' => 6]])); $code = $r === false ? 0 : 200; }
    $j = $code === 200 ? json_decode((string)$r, true) : null;
    return is_array($j) ? ['title' => (string)($j['title'] ?? ''), 'channel' => (string)($j['author_name'] ?? '')] : null;
}
