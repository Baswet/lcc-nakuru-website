<?php
declare(strict_types=1);
/**
 * LCC Management Centre: the one door. Signs people in, checks what they may do, and sends each request to its screen.
 * Passwords are stored as hashes; every POST carries a token; sessions end after 45 minutes without use.
 */
require dirname(__DIR__) . '/private/bootstrap.php';
lcc_headers();
header("Content-Security-Policy: default-src 'self'; img-src 'self' data: blob: https://i.ytimg.com; media-src 'self' blob:; frame-src 'self' https://www.youtube-nocookie.com; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'");
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
lcc_session();
foreach (['core', 'site', 'media', 'inbox', 'screens'] as $f) { require LCC_PRIVATE . "/mc/$f.php"; }
require LCC_PRIVATE . '/manage.php';

if (!extension_loaded('pdo_sqlite')) { http_response_code(503); exit('The Management Centre needs the PHP extension pdo_sqlite. Ask the web host to switch it on.'); }
mc_sync_owner();
$post = ($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST';
$act = mc_s('action', 30);
$api = mc_g('api', 20);
if ($post && !lcc_csrf_ok(is_string($_POST['csrf'] ?? null) ? $_POST['csrf'] : null)) {
    if ($api !== '') { lcc_json(403, ['error' => $_POST ? 'You have been signed out. Open the Management Centre again in another tab, sign in, and try once more.' : 'That file is too large for the server.']); }
    http_response_code(403); mc_door('That page had expired', '<p><a class="btn" href="./">Open it again</a></p>', $_POST ? '' : 'The files together were too large for the server.');
}

// ---------- a link to choose a password
$key = mc_g('key', 60) ?: mc_s('key', 60);
if ($key !== '') {
    $r = mc_one('SELECT r.uid,u.user,u.name FROM resets r JOIN users u ON u.id=r.uid WHERE r.token=? AND r.expires>? AND u.active=1', [hash('sha256', $key), time()]);
    if (!$r) { mc_door('This link has run out', '<p>Password links work once, for a short time. Ask a Super Administrator for a new one.</p><p><a class="btn alt" href="./">Sign in</a></p>'); }
    $why = '';
    if ($act === 'set_pass') {
        $a = (string)($_POST['new'] ?? ''); $why = mc_pass_bad($a, (string)($_POST['again'] ?? ''), $r['user']);
        if ($why === '') { mc_q('UPDATE users SET hash=? WHERE id=?', [password_hash($a, PASSWORD_DEFAULT), $r['uid']]); mc_q('DELETE FROM resets WHERE uid=?', [$r['uid']]); mc_log('Access', $r['name'] . ' chose a password'); $_SESSION = []; session_regenerate_id(true); $_SESSION['door'] = 'Your password is set. Sign in with it now.'; mc_to(''); }
    }
    mc_door('Welcome, ' . strtok($r['name'], ' '), mc_form('set_pass', '<p>Your username is <b>' . lcc_e($r['user']) . '</b>. Choose a password.</p>' . mc_in('new', 'Password', '', 'password', 'autocomplete="new-password" minlength="12" required', 'At least 12 characters. A short sentence is easy to remember.') . mc_in('again', 'The same password again', '', 'password', 'autocomplete="new-password" minlength="12" required') . '<button>Save my password</button>', ['key' => $key]), $why);
}

// ---------- signing in and out
if (!empty($_SESSION['uid'])) {
    $u = mc_load_user((int)$_SESSION['uid']);
    if (!$u || !hash_equals((string)($_SESSION['mark'] ?? ''), substr(hash('sha256', $u['hash']), 0, 16))) { $_SESSION = []; session_regenerate_id(true); }
    elseif (time() - (int)($_SESSION['seen'] ?? 0) > 2700) { $_SESSION = []; session_regenerate_id(true); $_SESSION['door'] = 'You were signed out because nothing happened for 45 minutes.'; }
    else { $_SESSION['seen'] = time(); mc_me($u); }
}
if ($act === 'logout') { if (mc_me()) { mc_log('Access', 'Signed out'); } $_SESSION = []; session_regenerate_id(true); mc_to(''); }
if (!mc_me()) {
    if ($api !== '') { lcc_json(401, ['error' => 'You have been signed out. Sign in again in another tab, then try once more.']); }
    if (!mc_num('SELECT COUNT(*) FROM users WHERE hash<>""')) { mc_door('Almost ready', '<p>The first account is made on the server, so that nobody else can make it. In the hosting Terminal, inside the website folder, run:</p><p><code>php tools/set-admin-password.php yourname</code></p><p>Choose a password of at least 12 characters, then open this page again.</p>'); }
    $say = (string)($_SESSION['door'] ?? ''); $ok = strpos($say, 'Your password is set') === 0; unset($_SESSION['door']);
    if ($act === 'login') {
        $ip = 'ip' . hash('sha256', (string)($_SERVER['REMOTE_ADDR'] ?? '')); $user = mc_s('user', 120); $un = 'u' . hash('sha256', strtolower($user)); $ok = false;
        if (mc_tries($ip) >= 20 || mc_tries($un) >= 8) { $say = 'Too many attempts. Wait an hour, then try again.'; http_response_code(429); }
        else {
            $r = mc_one('SELECT id,hash FROM users WHERE active=1 AND hash<>"" AND (user=? OR (email<>"" AND email=?)) ORDER BY user=? DESC LIMIT 1', [$user, $user, $user]);
            $good = password_verify((string)($_POST['pass'] ?? ''), $r['hash'] ?? '$2y$10$abcdefghijklmnopqrstuuW0R0ZK5yq0d8yq0d8yq0d8yq0d8yq0d'); // the same work whether or not the name exists
            if ($r && $good) {
                session_regenerate_id(true); $go = (string)($_SESSION['want'] ?? ''); $_SESSION = ['uid' => (int)$r['id'], 'seen' => time(), 'mark' => substr(hash('sha256', $r['hash']), 0, 16)];
                mc_me(mc_load_user((int)$r['id'])); $_SESSION['admin'] = mc_can('events', 'sermons'); $_SESSION['devotions'] = mc_can('devotions'); $_SESSION['user'] = mc_me()['name']; mc_q('UPDATE users SET seen=? WHERE id=?', [mc_now(), $r['id']]); mc_q('DELETE FROM tries WHERE who=?', [$un]); mc_log('Access', 'Signed in'); mc_to($go);
            }
            mc_tries($ip, true); mc_tries($un, true); $say = 'That name and password do not match.'; http_response_code(401);
        }
    } elseif (($_SERVER['QUERY_STRING'] ?? '') !== '' && preg_match('~^(go|manage)=[\w&=%.+-]*$~', (string)$_SERVER['QUERY_STRING'])) { $_SESSION['want'] = (string)$_SERVER['QUERY_STRING']; }
    mc_door('LCC Management Centre', mc_form('login', mc_in('user', 'Username or email', mc_s('user', 120), 'text', 'autocomplete="username" autocapitalize="none" required autofocus') . mc_in('pass', 'Password', '', 'password', 'autocomplete="current-password" required') . '<button>Sign in</button>') . '<details><summary>I have forgotten my password</summary><p>Ask a Super Administrator. They can send you a link to choose a new one.</p></details>', $say, $ok);
}
$_SESSION['admin'] = mc_can('events', 'sermons'); $_SESSION['devotions'] = mc_can('devotions'); // lets the public pages show this person their own unpublished events and sermons

// ---------- requests from the editor and the library
if ($api !== '') { mc_api($api); }
if (mc_g('view') === 'preview') { mc_preview(mc_g('p', 80)); }

// ---------- events and sermons keep their own managers
$m = mc_g('manage', 10);
if (in_array($m, ['banners', 'sermons', 'devotions', 'homes'], true)) { mc_need($m === 'banners' ? 'events' : $m); manage($m, $act); }

// ---------- changes
if ($post) {
    if (strpos($act, 'sub_') === 0) { mc_sub_post($act); }
    if (strpos($act, 'story_') === 0) { mc_testimony_post($act); }
    if (strpos($act, 'media_') === 0) { mc_media_post($act); }
    if (strpos($act, 'notice_') === 0) { mc_notice_post($act); }
    if (strpos($act, 'pray_') === 0) { mc_prayer_post($act); }
    if (strpos($act, 'user_') === 0 || $act === 'roles_save') { mc_access_post($act); }
    if (in_array($act, ['republish', 'backup', 'restore', 'download'], true)) { mc_settings_post($act); }
    if ($act === 'form_save') { mc_form_save(); }
    if ($act === 'facts_save') { mc_facts_post(); }
    if ($act === 'page_new') { mc_page_new(); }
    if ($act === 'my_pass') {
        $u = mc_me(); $a = (string)($_POST['new'] ?? ''); $why = password_verify((string)($_POST['old'] ?? ''), $u['hash']) ? mc_pass_bad($a, (string)($_POST['again'] ?? ''), $u['user']) : 'The password you have now is not right.';
        if ($why === '') { $h = password_hash($a, PASSWORD_DEFAULT); mc_q('UPDATE users SET hash=? WHERE id=?', [$h, $u['id']]); session_regenerate_id(true); $_SESSION['mark'] = substr(hash('sha256', $h), 0, 16); mc_log('Access', 'Changed their password'); mc_say('Your password is changed. Other devices are signed out.'); } else { mc_say('Not changed. ' . $why, false); } mc_to('go=me');
    }
    mc_to('');
}

// ---------- screens
switch (mc_g('go', 20)) {
    case 'content': mc_content_screen(); break;
    case 'pages': if (isset($_GET['new'])) { mc_page_new_screen('other'); } mc_pages_screen(); break;
    case 'edit': mc_editor(mc_g('p', 80)); break;
    case 'media': mc_media_screen(); break;
    case 'forms': mc_forms_screen(); break;
    case 'prayer': mc_prayer_screen(); break;
    case 'sermons': mc_to('manage=sermons');
    case 'devotions': mc_to('manage=devotions');
    case 'homes': mc_homes_requests(); break;
    case 'ministries': mc_ministries_screen(); break;
    case 'events': mc_need('events'); if (mc_g('tab') === 'notices') { mc_notices_screen(); } if (mc_g('tab') === 'prayer') { mc_prayer_services(); } mc_to('manage=banners');
    case 'giving': mc_giving_screen(); break;
    case 'contacts': mc_contacts_screen(); break;
    case 'access': mc_access_screen(); break;
    case 'settings': mc_settings_screen(); break;
    case 'search': mc_search_screen(); break;
    case 'me': mc_me_screen(); break;
    default: mc_overview();
}
