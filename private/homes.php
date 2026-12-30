<?php
declare(strict_types=1);
// Home Churches: the zones, as the public page and the Management Centre read them. The first list comes from data/home-churches.json.
// A zone's position is the middle of its neighbourhoods. It is never a meeting address.
require_once __DIR__ . '/devotions.php';

function hm_id(string $s): string { return trim((string)preg_replace('~[^a-z0-9]+~', '-', strtolower($s)), '-'); }
/** Every zone in order, with its number. */
function hm_all(): array { $o = []; foreach (lcc_store('homes')['items'] as $i => $z) { $z['n'] = $i + 1; $o[] = $z; } return $o; }
function hm_live(): array { return array_values(array_filter(hm_all(), function ($z) { return ($z['status'] ?? '') === 'published'; })); }
function hm_at($p): ?array { return is_array($p) && count($p) === 2 && is_numeric($p[0]) && is_numeric($p[1]) && abs($p[0] + .3) < .5 && abs($p[1] - 36.1) < .6 ? [round((float)$p[0], 5), round((float)$p[1], 5)] : null; }
function hm_line(array $z): string {
    if (trim((string)($z['line'] ?? '')) !== '') { return (string)$z['line']; }
    $a = array_column($z['areas'], 'name'); if (!$a) { return 'Come and grow, pray and share life with people who live nearby.'; }
    $l = array_pop($a); return 'For neighbours around ' . ($a ? implode(', ', $a) . ' and ' : '') . $l . '. Come and grow, pray and share life together.';
}
function hm_list(array $Z): string {
    $h = ''; foreach ($Z as $z) { $i = lcc_e($z['id']);
        $h .= '<li class="hm-z" id="zone-' . $i . '"><span class="hm-zp">' . dv_pic((string)$z['photo'], '', '120px', (string)$z['pos']) . '</span><b class="hm-n">' . $z['n'] . '</b><div><h3><a href="#zone-' . $i . '" data-zone="' . $i . '">' . lcc_e($z['name']) . '</a></h3><p>' . lcc_e(implode(', ', array_column($z['areas'], 'name'))) . '</p>' . (($z['when'] ?? '') . ($z['place'] ?? '') !== '' ? '<p class="hm-meet">' . lcc_e(implode(', ', array_filter([$z['when'] ?? '', $z['place'] ?? '']))) . '</p>' : '') . '<a class="hm-j" href="#join" data-join="' . $i . '">Join This Home Church<span class="sr-only">, ' . lcc_e($z['name']) . '</span></a></div></li>'; }
    return $h;
}
function hm_options(array $Z): string { $h = '<option value="">Choose a zone</option>'; foreach ($Z as $z) { $h .= '<option value="' . lcc_e($z['id']) . '">' . $z['n'] . '. ' . lcc_e($z['name']) . '</option>'; } return $h . '<option value="any">I am not sure yet</option>'; }
function hm_json(array $Z): string {
    $o = []; foreach ($Z as $z) { $at = hm_at($z['at'] ?? null);
        $o[] = ['id' => $z['id'], 'n' => $z['n'], 'name' => $z['name'], 'at' => $at, 'line' => hm_line($z), 'areas' => array_map(function ($a) { return ['name' => $a['name'], 'at' => hm_at($a['at'] ?? null)]; }, $z['areas']), 'pic' => dv_pic((string)$z['photo'], (string)$z['alt'], '(max-width:760px) 180px, 260px', (string)$z['pos']), 'place' => $z['place'] ?? '', 'when' => $z['when'] ?? '']; }
    return (string)json_encode($o, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP);
}
/** Put the zones as they are now into the page. */
function hm_fill(string $h, array $Z): string {
    foreach (['~(<ol class="hm-list"[^>]*>).*?(</ol>)~s' => hm_list($Z), '~(<select id="hm-zone"[^>]*>).*?(</select>)~s' => hm_options($Z), '~(<script type="application/json" id="hm-data">).*?(</script>)~s' => hm_json($Z)] as $re => $new) { $h = (string)preg_replace_callback($re, function ($m) use ($new) { return $m[1] . $new . $m[2]; }, $h, 1); }
    return $h;
}
