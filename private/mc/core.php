<?php
declare(strict_types=1);
// LCC Management Centre: database, people and permissions, activity record, page frame.
require_once dirname(__DIR__) . '/stores.php';
require_once __DIR__ . '/pages.php';

define('MC_DB', LCC_PRIVATE . '/mc.sqlite');
define('MC_BASE', LCC_PRIVATE . '/base');

const MC_PERMS = [
    'pages' => 'Edit every page', 'publish' => 'Publish and unpublish', 'media' => 'Use the media library', 'forms' => 'Change the forms',
    'submissions' => 'Read all form submissions', 'enquiries' => 'Read contact enquiries', 'prayer_all' => 'Read every prayer request and assign it', 'prayer' => 'Read prayer requests shared with the prayer team',
    'testimonies' => 'Review and publish testimonies', 'sermons' => 'Manage sermons', 'devotions' => 'Write and publish the Daily Devotion', 'homes' => 'Look after Home Church zones and requests to join', 'ministries' => 'Manage all ministries and departments', 'own' => 'Look after the ministries assigned to them',
    'events' => 'Manage events and announcements', 'giving' => 'Change giving information', 'contacts' => 'Change contact details and service times', 'users' => 'Manage people and roles', 'settings' => 'Settings, backups and the activity record',
];
const MC_ROLES = [
    'super' => ['Super Administrator', ['*']],
    'editor' => ['Website Editor', ['pages', 'publish', 'media', 'ministries', 'events', 'sermons', 'devotions', 'homes', 'contacts']],
    'ministry' => ['Ministry Editor', ['own', 'publish', 'media']],
    'prayer' => ['Prayer Team', ['prayer']],
    'forms' => ['Forms Administrator', ['forms', 'submissions', 'enquiries']],
    'sermons' => ['Sermon Editor', ['sermons', 'devotions', 'media']],
];

function mc_grant(PDO $db, array $roles, string $perm): void { foreach ($roles as $k) { $q = $db->prepare('SELECT perms FROM roles WHERE id=?'); $q->execute([$k]); $p = json_decode((string)$q->fetchColumn(), true); if (is_array($p) && !in_array($perm, $p, true)) { $p[] = $perm; $db->prepare('UPDATE roles SET perms=? WHERE id=?')->execute([json_encode($p), $k]); } } }
function mc_db(): PDO {
    static $db = null; if ($db) { return $db; }
    $db = new PDO('sqlite:' . MC_DB, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC, PDO::ATTR_TIMEOUT => 8]);
    $db->exec('PRAGMA foreign_keys=ON'); $v = (int)$db->query('PRAGMA user_version')->fetchColumn(); if ($v >= 3) { return $db; }
    if ($v === 2) { // 31 December 2026: website editors may also look after the Home Church zones
        $db->exec('BEGIN IMMEDIATE'); if ((int)$db->query('PRAGMA user_version')->fetchColumn() === 2) { mc_grant($db, ['editor'], 'homes'); $db->exec('PRAGMA user_version=3'); } $db->exec('COMMIT'); return $db;
    }
    if ($v === 1) { // 30 December 2026: editors who look after sermons may also write the Daily Devotion
        $db->exec('BEGIN IMMEDIATE'); if ((int)$db->query('PRAGMA user_version')->fetchColumn() === 1) { mc_grant($db, ['editor', 'sermons'], 'devotions'); mc_grant($db, ['editor'], 'homes'); $db->exec('PRAGMA user_version=3'); } $db->exec('COMMIT'); return $db;
    }
    @chmod(MC_DB, 0600); $db->exec('PRAGMA journal_mode=DELETE'); $db->beginTransaction();
    foreach ([
        'CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, user TEXT NOT NULL UNIQUE COLLATE NOCASE, name TEXT NOT NULL, email TEXT NOT NULL DEFAULT "", hash TEXT NOT NULL DEFAULT "", role TEXT NOT NULL, assigned TEXT NOT NULL DEFAULT "[]", active INTEGER NOT NULL DEFAULT 1, seen TEXT, created TEXT)',
        'CREATE TABLE IF NOT EXISTS roles(id TEXT PRIMARY KEY, name TEXT NOT NULL, perms TEXT NOT NULL)',
        'CREATE TABLE IF NOT EXISTS resets(token TEXT PRIMARY KEY, uid INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL)',
        'CREATE TABLE IF NOT EXISTS tries(who TEXT NOT NULL, at INTEGER NOT NULL)',
        'CREATE TABLE IF NOT EXISTS pages(slug TEXT PRIMARY KEY, own INTEGER NOT NULL DEFAULT 0, kind TEXT NOT NULL DEFAULT "", title TEXT NOT NULL DEFAULT "", status TEXT NOT NULL DEFAULT "published", draft TEXT, live TEXT, updated TEXT, by TEXT, published TEXT)',
        'CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY, page TEXT NOT NULL, doc TEXT NOT NULL, at TEXT NOT NULL, by TEXT NOT NULL, note TEXT NOT NULL DEFAULT "")',
        'CREATE INDEX IF NOT EXISTS v_page ON versions(page,id)',
        'CREATE TABLE IF NOT EXISTS media(path TEXT PRIMARY KEY, title TEXT NOT NULL DEFAULT "", alt TEXT NOT NULL DEFAULT "", cat TEXT NOT NULL DEFAULT "", original TEXT NOT NULL DEFAULT "", at TEXT, by TEXT)',
        'CREATE TABLE IF NOT EXISTS swaps(old TEXT PRIMARY KEY, new TEXT NOT NULL, at TEXT, by TEXT)',
        'CREATE TABLE IF NOT EXISTS subs(file TEXT PRIMARY KEY, status TEXT NOT NULL DEFAULT "new", who INTEGER, follow TEXT NOT NULL DEFAULT "", share TEXT NOT NULL DEFAULT "", updated TEXT, by TEXT)',
        'CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, ref TEXT NOT NULL, text TEXT NOT NULL, at TEXT NOT NULL, by TEXT NOT NULL)',
        'CREATE TABLE IF NOT EXISTS rec(kind TEXT NOT NULL, id TEXT NOT NULL, status TEXT NOT NULL DEFAULT "draft", ord INTEGER NOT NULL DEFAULT 0, data TEXT NOT NULL, created TEXT, updated TEXT, by TEXT, PRIMARY KEY(kind,id))',
        'CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT NOT NULL, at TEXT, by TEXT)',
        'CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, at TEXT NOT NULL, by TEXT NOT NULL, area TEXT NOT NULL, what TEXT NOT NULL)',
    ] as $q) { $db->exec($q); }
    $in = $db->prepare('INSERT OR IGNORE INTO roles VALUES(?,?,?)'); foreach (MC_ROLES as $k => $r) { $in->execute([$k, $r[0], json_encode($r[1])]); }
    $n = json_decode((string)@file_get_contents(MC_BASE . '/content.json'), true)['notice'] ?? null;
    if (!empty($n['show']) && !empty($n['text'])) { $db->prepare('INSERT OR IGNORE INTO rec VALUES("notice","top-line","published",0,?,?,?,"The website")')->execute([json_encode(['title' => $n['text'], 'link' => $n['link'] ?? '', 'place' => 'bar'], JSON_UNESCAPED_UNICODE), mc_now(), mc_now()]); }
    $db->exec('PRAGMA user_version=3'); $db->commit(); return $db;
}
function mc_q(string $sql, array $a = []): PDOStatement { $sql = strtr($sql, '"', "'"); /* text, never a column name */ if (strpos($sql, ' ON CONFLICT(') !== false) { return mc_put_row($sql, $a); } $s = mc_db()->prepare($sql); $s->execute($a); return $s; }
/** "INSERT … ON CONFLICT(key) DO UPDATE SET …" in two plain steps, because the server's SQLite may be older than that sentence. */
function mc_put_row(string $sql, array $a): PDOStatement {
    if (!preg_match("~^INSERT INTO (\\w+)(?:\\(([\\w,]+)\\))? VALUES\\((.+?)\\) ON CONFLICT\\(([\\w,]+)\\) DO UPDATE SET (.+)$~s", $sql, $m)) { throw new RuntimeException('Unreadable: ' . $sql); }
    $s = mc_db()->prepare('INSERT OR IGNORE INTO ' . $m[1] . ($m[2] !== '' ? "($m[2])" : '') . " VALUES($m[3])"); $s->execute($a); if ($s->rowCount() > 0) { return $s; }
    $cols = $m[2] !== '' ? explode(',', $m[2]) : array_column(mc_db()->query("PRAGMA table_info($m[1])")->fetchAll(), 'name'); $val = []; $i = 0; foreach (explode(',', $m[3]) as $n => $v) { if (trim($v) === '?') { $val[$cols[$n]] = $a[$i++]; } }
    $set = []; $in = []; foreach (preg_split('~,\s*~', $m[5]) as $p) { [$c, $v] = explode('=', $p, 2); if (strpos($v, 'excluded.') === 0) { $set[] = "$c=?"; $in[] = $val[substr($v, 9)]; } else { $set[] = "$c=$v"; } }
    $w = []; foreach (explode(',', $m[4]) as $k) { $w[] = "$k=?"; $in[] = $val[$k]; }
    $s = mc_db()->prepare("UPDATE $m[1] SET " . implode(', ', $set) . ' WHERE ' . implode(' AND ', $w)); $s->execute($in); return $s;
}
function mc_all(string $sql, array $a = []): array { return mc_q($sql, $a)->fetchAll(); }
function mc_one(string $sql, array $a = []): ?array { return mc_q($sql, $a)->fetch() ?: null; }
function mc_num(string $sql, array $a = []): int { return (int)mc_q($sql, $a)->fetchColumn(); }
function mc_now(): string { return lcc_now()->format('Y-m-d H:i:s'); }
function mc_kv(string $k, $d = null) { $r = mc_one('SELECT v FROM kv WHERE k=?', [$k]); return $r ? json_decode($r['v'], true) : $d; }
function mc_kv_set(string $k, $v): void { mc_q('INSERT INTO kv VALUES(?,?,?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, at=excluded.at, by=excluded.by', [$k, mc_json($v), mc_now(), mc_me()['name'] ?? 'The website']); }
function mc_json($v): string { return (string)json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE); }
function mc_log(string $area, string $what): void { mc_q('INSERT INTO audit(at,by,area,what) VALUES(?,?,?,?)', [mc_now(), mc_me()['name'] ?? 'The website', $area, mb_substr($what, 0, 300)]); }
/** Nothing uploaded may ever run as a program, even if the rule file goes missing. */
function mc_guard_uploads(): void { $d = LCC_ROOT . '/assets/uploads'; if (!is_dir($d)) { @mkdir($d, 0755, true); } if (!is_file("$d/.htaccess")) { @file_put_contents("$d/.htaccess", "<FilesMatch \"\\.(?i:php\\d?|phtml|phar|cgi|pl|py|sh)$\">\n  Require all denied\n</FilesMatch>\nOptions -Indexes\n"); } }
/** The server writes times with its own zone; staff read them in Nairobi time. */
function mc_local(string $d): string { try { return $d === '' ? '' : (new DateTime($d))->setTimezone(new DateTimeZone(LCC_ZONE))->format('Y-m-d H:i:s'); } catch (Exception $e) { return $d; } }
function mc_nice(?string $d, bool $time = true): string {
    if (!$d) { return ''; } $t = lcc_when(substr($d, 0, 19)); if (!$t) { return ''; } $n = lcc_now(); $day = $t->format('Y-m-d'); $h = $time && strlen($d) > 10 ? ', ' . $t->format('H:i') : '';
    if ($day === $n->format('Y-m-d')) { return 'Today' . $h; } if ($day === (clone $n)->modify('-1 day')->format('Y-m-d')) { return 'Yesterday' . $h; } return $t->format($t->format('Y') === $n->format('Y') ? 'j M' : 'j M Y') . $h;
}
/** Records with free fields: notices, testimonies, ministries, events pages. */
function mc_recs(string $kind): array { return array_map(function ($r) { return ['id' => $r['id'], 'status' => $r['status'], 'updated' => $r['updated'], 'created' => $r['created'], 'by' => $r['by'], 'ord' => (int)$r['ord']] + (array)json_decode($r['data'], true); }, mc_all('SELECT * FROM rec WHERE kind=? ORDER BY ord, created DESC', [$kind])); }
function mc_rec(string $kind, string $id): ?array { foreach (mc_recs($kind) as $r) { if ($r['id'] === $id) { return $r; } } return null; }
function mc_rec_put(string $kind, string $id, string $status, array $d, int $ord = 0): void { foreach (['id', 'status', 'updated', 'created', 'by', 'ord'] as $k) { unset($d[$k]); } mc_q('INSERT INTO rec VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(kind,id) DO UPDATE SET status=excluded.status, ord=excluded.ord, data=excluded.data, updated=excluded.updated, by=excluded.by', [$kind, $id, $status, $ord, mc_json($d), mc_now(), mc_now(), mc_me()['name'] ?? 'The website']); }

// ---------------------------------------------------------------- people
function mc_me(?array $set = null): ?array { static $me = null; if ($set !== null) { $me = $set ?: null; } return $me; }
function mc_role(string $id): array { $r = mc_one('SELECT * FROM roles WHERE id=?', [$id]); return $r ? ['id' => $id, 'name' => $r['name'], 'perms' => (array)json_decode($r['perms'], true)] : ['id' => $id, 'name' => $id, 'perms' => []]; }
function mc_load_user(int $id): ?array { $u = mc_one('SELECT * FROM users WHERE id=? AND active=1', [$id]); if (!$u) { return null; } $r = mc_role($u['role']); $u['role_name'] = $r['name']; $u['perms'] = $r['perms']; $u['assigned'] = (array)json_decode($u['assigned'], true); return $u; }
function mc_can(string ...$p): bool { $me = mc_me(); if (!$me) { return false; } if (in_array('*', $me['perms'], true)) { return true; } return (bool)array_intersect($p, $me['perms']); }
function mc_need(string ...$p): void { if (!mc_can(...$p)) { http_response_code(403); mc_page('Not part of your work', '', '<p class="lead">Your account does not include this part of the Management Centre. If you need it, ask a Super Administrator.</p><p><a class="btn" href="./">Back to the overview</a></p>'); } }
/** The first account is made on the server with tools/set-admin-password.php. Running it again also brings back a forgotten password. */
function mc_sync_owner(): void {
    $c = lcc_config(); if (empty($c['admin_hash']) || empty($c['admin_user'])) { return; } $mark = hash('sha256', $c['admin_user'] . $c['admin_hash']); if (mc_kv('owner') === $mark) { return; }
    mc_q('INSERT INTO users(user,name,email,hash,role,created) VALUES(?,?,"",?,"super",?) ON CONFLICT(user) DO UPDATE SET hash=excluded.hash, role="super", active=1', [$c['admin_user'], ucfirst($c['admin_user']), $c['admin_hash'], mc_now()]); mc_kv_set('owner', $mark);
}
function mc_link_token(int $uid, int $hours): string { $t = bin2hex(random_bytes(24)); mc_q('DELETE FROM resets WHERE uid=? OR expires<?', [$uid, time()]); mc_q('INSERT INTO resets VALUES(?,?,?)', [hash('sha256', $t), $uid, time() + $hours * 3600]); return $t; }
function mc_url(): string { $s = !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off' ? 'https' : 'http'; $h = lcc_read_content()['site']['url'] ?? ''; if ($s === 'https' && preg_match('~^https://[\w.-]+/$~', $h)) { return $h . 'admin/'; } $host = (string)($_SERVER['HTTP_HOST'] ?? ''); return preg_match('~^[\w.:\[\]-]+$~', $host) ? "$s://$host/admin/" : './'; }
function mc_tries(string $who, bool $add = false): int { mc_q('DELETE FROM tries WHERE at<?', [time() - 3600]); if ($add) { mc_q('INSERT INTO tries VALUES(?,?)', [$who, time()]); } return mc_num('SELECT COUNT(*) FROM tries WHERE who=?', [$who]); }
function mc_people(string ...$perms): array { $out = []; foreach (mc_all('SELECT id FROM users WHERE active=1 ORDER BY name') as $r) { $u = mc_load_user((int)$r['id']); if ($u && (!$perms || in_array('*', $u['perms'], true) || array_intersect($perms, $u['perms']))) { $out[(int)$u['id']] = $u['name']; } } return $out; }

// ---------------------------------------------------------------- small helpers for the screens
function mc_s(string $k, int $max = 300): string { $v = $_POST[$k] ?? ''; return is_string($v) ? lcc_clean($v, $max) : ''; }
function mc_g(string $k, int $max = 120): string { $v = $_GET[$k] ?? ''; return is_string($v) ? lcc_clean($v, $max) : ''; }
function mc_say(string $m, bool $ok = true): void { $_SESSION['flash'] = [$m, $ok]; }
function mc_to(string $q): void { header('Location: ./' . ($q !== '' ? '?' . $q : ''), true, 303); exit; }
function mc_hid(string $act, array $x = []): string { $h = '<input type="hidden" name="csrf" value="' . lcc_e(lcc_csrf_token()) . '"><input type="hidden" name="action" value="' . lcc_e($act) . '">'; foreach ($x as $k => $v) { $h .= '<input type="hidden" name="' . lcc_e($k) . '" value="' . lcc_e($v) . '">'; } return $h; }
function mc_form(string $act, string $inner, array $x = [], string $attr = ''): string { return '<form method="post" action="./" ' . $attr . '>' . mc_hid($act, $x) . $inner . '</form>'; }
function mc_in(string $k, string $l, $v = '', string $type = 'text', string $x = '', string $hint = ''): string { return '<label class="f">' . $l . ($type === 'area' ? '<textarea name="' . $k . '" ' . ($x ?: 'rows="4"') . '>' . lcc_e($v) . '</textarea>' : '<input name="' . $k . '" type="' . $type . '" value="' . lcc_e($v) . '" ' . $x . '>') . ($hint !== '' ? '<small>' . $hint . '</small>' : '') . '</label>'; }
function mc_opts(array $o, $v): string { $h = ''; foreach ($o as $k => $l) { $h .= '<option value="' . lcc_e($k) . '"' . ((string)$k === (string)$v ? ' selected' : '') . '>' . lcc_e($l) . '</option>'; } return $h; }
function mc_pick(string $k, string $l, array $o, $v, string $hint = ''): string { return '<label class="f">' . $l . '<select name="' . $k . '">' . mc_opts($o, $v) . '</select>' . ($hint !== '' ? '<small>' . $hint . '</small>' : '') . '</label>'; }
function mc_tick(string $k, string $l, bool $on): string { return '<label class="tick"><input type="checkbox" name="' . $k . '" value="1"' . ($on ? ' checked' : '') . '> ' . $l . '</label>'; }
function mc_st(string $k, string $l = ''): string { return '<span class="st s-' . lcc_e($k) . '">' . lcc_e($l !== '' ? $l : ucfirst(str_replace('-', ' ', $k))) . '</span>'; }
function mc_sure(string $label, string $ask, string $act, array $x, string $yes = 'Yes, delete it'): string { return '<details class="sure"><summary>' . $label . '</summary><div><p>' . $ask . '</p>' . mc_form($act, '<button class="bad">' . $yes . '</button>', $x) . '</div></details>'; }
/** A picture chosen from the library: a hidden field, the picture, and the button that opens the library. */
function mc_photo(string $k, string $l, string $v, string $hint = ''): string { return '<div class="ph" data-photo><b>' . $l . '</b><input type="hidden" name="' . $k . '" value="' . lcc_e($v) . '"><div class="ph-s">' . ($v !== '' ? '<img src="../' . lcc_e($v) . '" alt="">' : '<span>No picture chosen</span>') . '</div><p><button type="button" class="alt" data-choose>Choose a picture</button><button type="button" class="link" data-clear' . ($v === '' ? ' hidden' : '') . '>Remove</button></p>' . ($hint !== '' ? '<small>' . $hint . '</small>' : '') . '</div>'; }
function mc_tabs(array $t, string $now): string { $h = '<nav class="tabs" aria-label="Show">'; foreach ($t as $k => $x) { $h .= '<a href="?' . lcc_e($x[1]) . '"' . ((string)$k === $now ? ' aria-current="true"' : '') . '>' . $x[0] . (!empty($x[2]) ? ' <b>' . (int)$x[2] . '</b>' : '') . '</a>'; } return $h . '</nav>'; }
function mc_paged(array $rows, int $per, string $q): array { $n = max(1, (int)ceil(count($rows) / $per)); $p = max(1, min($n, (int)mc_g('n', 5) ?: 1)); $h = ''; if ($n > 1) { $h = '<nav class="pg" aria-label="Pages of this list">' . ($p > 1 ? '<a href="?' . lcc_e($q) . '&amp;n=' . ($p - 1) . '">Newer</a>' : '') . '<span>' . $p . ' of ' . $n . '</span>' . ($p < $n ? '<a href="?' . lcc_e($q) . '&amp;n=' . ($p + 1) . '">Older</a>' : '') . '</nav>'; } return [array_slice($rows, ($p - 1) * $per, $per), $h]; }

// ---------------------------------------------------------------- the frame
function mc_areas(): array {
    return [
        'overview' => ['Overview', [], 'M4 4h7v9H4zM13 4h7v5h-7zM13 11h7v9h-7zM4 15h7v5H4z'],
        'content' => ['Website Content', ['pages', 'contacts'], 'M5 19l3.5-.8L19 7.700 16.300 5 5.800 15.500zM14 7.300l2.700 2.700'],
        'pages' => ['Pages & Sections', ['pages', 'own'], 'M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6'],
        'media' => ['Media Library', ['media'], 'M3 6h14v12H3zM7 3h14v12M3 15l4-4 4 4 2-2 4 4'],
        'forms' => ['Forms & Submissions', ['forms', 'submissions', 'own'], 'M4 13V5h16v8M4 13h5l1.500 3h3L15 13h5v6H4z'],
        'prayer' => ['Prayer & Testimonies', ['prayer', 'prayer_all', 'testimonies'], 'M12 20s-7-4.300-7-9.500A3.800 3.800 0 0112 8a3.800 3.800 0 017 2.500C19 15.700 12 20 12 20zM12 3v2'],
        'sermons' => ['Sermons & Videos', ['sermons'], 'M3 5h18v14H3zM10 9l5 3-5 3z'],
        'devotions' => ['Daily Devotion', ['devotions'], 'M12 6.500C10 5 6.500 4.500 3.500 5v13.500c3-.5 6.500 0 8.500 1.500 2-1.500 5.500-2 8.500-1.500V5c-3-.5-6.500 0-8.500 1.500zM12 6.500V20'],
        'homes' => ['Home Churches', ['homes'], 'M4 11l8-7 8 7M6 10v10h12V10M12 17.500s-2.800-2-2.800-4a1.500 1.500 0 012.800-.8 1.500 1.500 0 012.800.8c0 2-2.800 4-2.800 4z'],
        'ministries' => ['Ministries & Departments', ['ministries', 'own'], 'M12 11a3 3 0 100-6 3 3 0 000 6zM5 13a2.300 2.300 0 100-4.600M19 13a2.300 2.300 0 110-4.600M6.500 19c0-3.500 2.500-5.500 5.500-5.500s5.500 2 5.500 5.500M2.500 18c0-2 .8-3.300 2.200-3.800M21.500 18c0-2-.8-3.300-2.200-3.800'],
        'events' => ['Events & Announcements', ['events'], 'M4 6h16v14H4zM4 10h16M8 3v4M16 3v4M8 14h3v3H8z'],
        'giving' => ['Giving Information', ['giving'], 'M3 7h18v11H3zM3 11h18M6 15h4'],
        'contacts' => ['Contacts & Enquiries', ['enquiries', 'contacts'], 'M4 5h16v12H9l-5 4zM8 9h8M8 13h5'],
        'access' => ['Users & Access', ['users'], 'M9 12a4 4 0 100-8 4 4 0 000 8zM2.500 20c0-4 3-6 6.500-6 1.200 0 2.300.2 3.300.7M16 14a2.500 2.500 0 100 5 2.500 2.500 0 000-5zM18 14.800L21.500 11'],
        'settings' => ['Settings', ['settings'], 'M4 7h9M17 7h3M4 17h3M11 17h9M15 5v4M9 15v4M4 12h12M18 10v4'],
    ];
}
function mc_ver(string $p): string { return '../' . $p . '?v=' . substr(md5_file(LCC_ROOT . '/' . $p), 0, 8); }
function mc_page(string $title, string $area, string $body, array $o = []): void {
    $f = $_SESSION['flash'] ?? null; unset($_SESSION['flash']); $me = mc_me(); $nav = '';
    if ($me) { foreach (mc_areas() as $k => $a) { if ($a[1] && !mc_can(...$a[1])) { continue; } $nav .= '<li><a href="' . ($k === 'overview' ? './' : '?go=' . $k) . '"' . ($k === $area ? ' aria-current="page"' : '') . '><svg viewBox="0 0 24 24" aria-hidden="true"><path d="' . $a[2] . '"/></svg><span>' . lcc_e($a[0]) . '</span></a></li>'; } }
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>' . lcc_e($title) . ' · LCC Management Centre</title><link rel="icon" href="../assets/img/brand/lcc-icon-64.png"><link rel="stylesheet" href="' . mc_ver('assets/css/mc.css') . '"></head><body class="' . ($me ? 'in' : 'out') . ' a-' . ($area ?: 'none') . '" data-csrf="' . lcc_e(lcc_csrf_token()) . '">';
    if ($me) {
        echo '<a class="skip" href="#main">Skip to the page</a><aside class="bar"><a class="home" href="./"><img src="../assets/img/brand/lcc-emblem-160.webp" width="44" height="44" alt=""><span><b>LCC</b>Management Centre</span></a><button type="button" class="menu" aria-expanded="false" aria-controls="nav">Menu</button><nav id="nav" aria-label="Management Centre"><ul>' . $nav . '</ul></nav></aside>'
            . '<header class="strip"><form role="search" action="./" method="get"><input type="hidden" name="go" value="search"><label class="sr" for="mc-q">Search the Management Centre</label><input id="mc-q" type="search" name="q" value="' . lcc_e(mc_g('go') === 'search' ? mc_g('q') : '') . '" placeholder="Find a page, picture, person or sermon"></form><a class="see" href="../" target="_blank" rel="noopener">See the website</a><details class="who"><summary>' . lcc_e($me['name']) . '</summary><div><p>' . lcc_e($me['role_name']) . '</p><a href="?go=me">My account</a>' . mc_form('logout', '<button class="link">Sign out</button>') . '</div></details></header>';
    }
    echo '<main id="main" tabindex="-1">' . (empty($o['bare']) ? '<div class="head">' . (isset($o['up']) ? '<p class="up"><a href="?' . lcc_e($o['up'][0]) . '">← ' . lcc_e($o['up'][1]) . '</a></p>' : '') . '<h1>' . lcc_e($title) . '</h1>' . (isset($o['act']) ? '<div class="act">' . $o['act'] . '</div>' : '') . (isset($o['lead']) ? '<p class="lead">' . $o['lead'] . '</p>' : '') . '</div>' : '')
        . ($f ? '<p class="say' . ($f[1] ? '' : ' bad') . '" role="status">' . lcc_e($f[0]) . '</p>' : '') . $body . '</main>' . ($me ? '<dialog class="lib" id="lib" aria-labelledby="lib-h"><div class="lib-t"><h2 id="lib-h">Choose a picture</h2><button type="button" class="link" data-close>Close</button></div><div class="lib-b"></div></dialog>' : '')
        . '<script src="' . mc_ver('assets/js/mc.js') . '"></script>' . implode('', array_map(function ($s) { return '<script src="' . mc_ver($s) . '"></script>'; }, $o['js'] ?? [])) . '</body></html>';
    exit;
}
