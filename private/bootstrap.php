<?php
declare(strict_types=1);
// Shared helpers for api/ and admin/. PHP 7.4 – 8.4 compatible.

define('LCC_ROOT', dirname(__DIR__));
define('LCC_PRIVATE', __DIR__);
define('LCC_CONTENT', LCC_ROOT . '/data/content.json');

function lcc_config(): array {
    $f = LCC_PRIVATE . '/config.php';
    if (!is_file($f)) { return []; }
    $c = require $f;
    return is_array($c) ? $c : [];
}

function lcc_session(): void {
    if (session_status() === PHP_SESSION_ACTIVE) { return; }
    $secure = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off');
    session_name('lcc_sid');
    session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => $secure, 'httponly' => true, 'samesite' => 'Strict']);
    ini_set('session.use_strict_mode', '1');
    session_start();
}

function lcc_headers(): void {
    header('X-Content-Type-Options: nosniff');
    header('X-Frame-Options: DENY');
    header('Referrer-Policy: same-origin');
    header("Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'");
}

function lcc_csrf_token(): string {
    lcc_session();
    if (empty($_SESSION['csrf'])) { $_SESSION['csrf'] = bin2hex(random_bytes(32)); }
    return $_SESSION['csrf'];
}

function lcc_csrf_ok(?string $t): bool {
    lcc_session();
    return is_string($t) && !empty($_SESSION['csrf']) && hash_equals($_SESSION['csrf'], $t);
}

function lcc_json(int $code, array $data): void {
    http_response_code($code);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($data);
    exit;
}

function lcc_clean(string $s, int $max): string {
    $s = trim(str_replace("\0", '', $s));
    $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s) ?? '';
    return function_exists('mb_substr') ? mb_substr($s, 0, $max) : substr($s, 0, $max);
}

function lcc_e($s): string { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }

function lcc_read_content(): array {
    $j = json_decode((string)@file_get_contents(LCC_CONTENT), true);
    return is_array($j) ? $j : [];
}

/** Atomic write with a timestamped backup of the previous version. */
function lcc_write_content(array $c): bool {
    $dir = LCC_PRIVATE . '/backups';
    if (!is_dir($dir)) { mkdir($dir, 0700, true); }
    if (is_file(LCC_CONTENT)) { copy(LCC_CONTENT, $dir . '/content-' . date('Ymd-His') . '.json'); }
    $json = json_encode($c, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    if ($json === false) { return false; }
    $tmp = LCC_CONTENT . '.tmp';
    return file_put_contents($tmp, $json, LOCK_EX) !== false && rename($tmp, LCC_CONTENT);
}

function lcc_rate_ok(string $bucket, int $max): bool {
    $ip = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? 'x') . $bucket);
    $f = LCC_PRIVATE . '/rate.json';
    $fh = fopen($f, 'c+'); if (!$fh) { return true; }
    flock($fh, LOCK_EX);
    $d = json_decode((string)stream_get_contents($fh), true) ?: [];
    $now = time();
    foreach ($d as $k => $ts) { $d[$k] = array_values(array_filter((array)$ts, function ($t) use ($now) { return $t > $now - 3600; })); if (!$d[$k]) unset($d[$k]); }
    $ok = count($d[$ip] ?? []) < $max;
    if ($ok) { $d[$ip][] = $now; }
    ftruncate($fh, 0); rewind($fh); fwrite($fh, json_encode($d)); flock($fh, LOCK_UN); fclose($fh);
    return $ok;
}

/** Notification only: no names or answers leave the server by email. */
function lcc_notify(array $cfg, string $type): void {
    if (!empty($cfg['notify_email']) && filter_var($cfg['notify_email'], FILTER_VALIDATE_EMAIL)) {
        @mail($cfg['notify_email'], 'New ' . $type . ' submission on the LCC website', "A new $type submission is waiting in the website admin.");
    }
}

/** The Home Church zones a person may ask to join: id => name. */
function lcc_zones(): array {
    static $o = null; if ($o !== null) { return $o; } require_once __DIR__ . '/stores.php'; $o = [];
    foreach (lcc_store('homes')['items'] as $z) { if (($z['status'] ?? '') === 'published' || defined('MC_DB')) { $o[$z['id']] = $z['name']; } } return $o += ['any' => 'Not sure yet'];
}
/** The structured forms. Each field: [label, longest length, required, list of allowed values or a check]. */
function lcc_forms(): array {
    $name = ['Name', 100, true, null];
    $phone = ['Phone', 20, true, 'phone'];
    $email = ['Email', 120, false, 'email'];
    return [
        'department' => [
            'title' => 'Department registration', 'group' => 'department',
            'thanks' => 'We have your registration. Someone from the church will be in touch.',
            'fields' => [
                'name' => $name, 'phone' => $phone, 'email' => $email,
                'department' => ['Department', 30, true, ['ushering' => 'Ushering', 'one-accord' => 'One Accord', 'protocols' => 'Protocol', 'security' => 'Security', 'media' => 'Media', 'intercession' => 'Intercession', 'hospitality' => 'Hospitality', 'offering' => 'Offering', 'evangelism' => 'Evangelism']],
                'involvement' => ['Place in LCC now', 20, true, ['new' => 'New here', 'attend' => 'Attends regularly', 'member' => 'Member', 'serving' => 'Already serves in a department']],
                'availability' => ['When they can serve', 200, true, null], 'skills' => ['Skills or experience', 600, true, null],
                'why' => ['Why they would like to join', 800, true, null], 'message' => ['Anything else', 800, false, null],
            ],
        ],
        'outreach' => [
            'title' => 'Offer to help', 'group' => 'area',
            'thanks' => 'We have your offer. Someone from the church will be in touch.',
            'fields' => [
                'name' => $name, 'phone' => $phone, 'email' => $email,
                'area' => ['Area', 20, true, ['care' => 'Care Ministry', 'store' => 'Tabitha and Cornelius Store', 'destiny' => 'Child of Destiny', 'thursday' => 'Rehabilitation programme', 'any' => 'Wherever needed']],
                'skills' => ['Skills or experience', 600, false, null], 'message' => ['Message', 800, true, null],
            ],
        ],
        'home' => [
            'title' => 'Home churches', 'group' => 'zone',
            'thanks' => 'Thank you for reaching out. We are glad you would like to connect with a Home Church. The LCC team will be in touch.',
            'fields' => [
                'zone' => ['Zone', 60, true, lcc_zones()],
                'name' => $name, 'phone' => $phone, 'email' => $email,
                'place' => ['Neighbourhood', 80, false, null],
                'contact_by' => ['Best way to reach them', 10, true, ['call' => 'Phone call', 'sms' => 'Text message', 'whatsapp' => 'WhatsApp', 'email' => 'Email']],
                'message' => ['Message', 800, false, null],
                'wish' => ['Would like to', 10, false, ['join' => 'Join a home church', 'host' => 'Talk about hosting', 'ask' => 'Ask a question']],
                'availability' => ['Days that suit them', 200, false, null],
            ],
        ],
        'ask' => [
            'title' => 'Question', 'group' => 'about',
            'thanks' => 'We have your question. Someone from the church will be in touch.',
            'fields' => [
                'about' => ['About', 20, true, ['mappers' => 'Mappers', 'kingdom-kids' => 'Kingdom Kids', 'grade-7-9' => 'Grade 7-9', 'sprinters' => 'Sprinters', 'youth-ablaze' => 'Youth Ablaze', 'dynamites' => 'The Dynamites', 'momentum' => 'Momentum', 'academy' => 'King’s Crest Academy', 'rites' => 'Rites of Passage', 'books' => 'Books and publications', 'truth-tv' => 'Truth TV']],
                'who' => ['Asking as', 10, true, ['parent' => 'Parent or guardian', 'self' => 'For themselves', 'serve' => 'Would like to serve', 'other' => 'Something else']],
                'name' => $name, 'phone' => $phone, 'email' => $email,
                'message' => ['Message', 800, true, null],
                'consent' => ['Agreed to be contacted', 5, true, ['yes' => 'Yes']],
            ],
        ],
        'book' => [
            'title' => 'Book enquiry', 'group' => 'book',
            'thanks' => 'We have your enquiry. The church office will call to say whether the book is in.',
            'fields' => [
                'book' => ['Book', 40, true, ['discipleship-manual' => 'Discipleship Manual', 'bridge-evangelism-initiative' => 'Bridge Evangelism Initiative', 'laws-that-govern-success' => 'Laws That Govern Success', 'congregational-responsibility' => 'Congregational Responsibility', 'hard-pressed-but-not-crushed' => 'Hard-Pressed But Not Crushed', 'living-in-the-light-of-eternity' => 'Living in the Light of Eternity', 'spiritual-father-son-relationship' => 'The Dynamics of Spiritual Father-Son Relationship', 'understanding-salvation' => 'Understanding Salvation', 'other' => 'Another title']],
                'name' => $name, 'phone' => $phone, 'email' => $email, 'message' => ['Message', 800, false, null],
                'consent' => ['Agreed to be contacted', 5, true, ['yes' => 'Yes']],
            ],
        ],
        'support' => [
            'title' => 'Child of Destiny support', 'group' => 'support',
            'thanks' => 'We have your message. Someone from the church office will call you.',
            'fields' => [
                'support' => ['Would like to help with', 12, true, ['financial' => 'Financial support', 'education' => 'Education', 'health' => 'Health', 'materials' => 'Learning materials', 'talent' => 'Coaching or talent', 'partner' => 'Partnership', 'other' => 'Something else']],
                'name' => $name, 'phone' => $phone, 'email' => $email, 'message' => ['Message', 800, true, null],
                'consent' => ['Agreed to be contacted', 5, true, ['yes' => 'Yes']],
            ],
        ],
        'recovery' => [
            'title' => 'Rehabilitation programme', 'group' => 'interest',
            'thanks' => 'We have your message. Someone from the church will reach you to talk about what comes next. This is not yet a place on the programme.',
            'fields' => [
                'name' => $name, 'preferred' => ['Likes to be called', 60, false, null], 'phone' => $phone, 'email' => $email,
                'place' => ['Area or town', 80, true, null],
                'contact_by' => ['Best way to reach them', 10, true, ['call' => 'Phone call', 'sms' => 'Text message', 'whatsapp' => 'WhatsApp', 'email' => 'Email']],
                'interest' => ['Interested in', 10, true, ['rehab' => 'Rehabilitation support', 'business' => 'Business training', 'skills' => 'Skills development', 'general' => 'General programme enquiry', 'other' => 'Other']],
                'availability' => ['Good time to call', 100, false, null], 'message' => ['Message', 600, true, null],
                'consent' => ['Agreed to be contacted', 5, true, ['yes' => 'Yes']],
            ],
        ],
        'store' => [
            'title' => 'Gift for the Store', 'group' => 'kind',
            'thanks' => 'We have your message. Please keep your gift with you for now. Someone from the church will talk with you about bringing it in.',
            'fields' => [
                'name' => $name, 'phone' => $phone, 'email' => $email,
                'kind' => ['Type of gift', 20, true, ['clothing' => 'Clothing', 'food' => 'Food', 'essentials' => 'Essential items', 'other' => 'Something else']],
                'items' => ['What they would like to give', 600, true, null],
                'contact_by' => ['Best way to reach them', 10, true, ['call' => 'Phone call', 'sms' => 'Text message', 'email' => 'Email']],
                'message' => ['Message', 800, false, null],
            ],
        ],
    ];
}

/** Kenyan numbers are compared as 254 plus nine digits, so 0712..., +254712... and 712... are one person. */
function lcc_phone_key(string $phone): string {
    $d = preg_replace('/\D/', '', $phone) ?? '';
    if (strlen($d) === 10 && $d[0] === '0') { return '254' . substr($d, 1); }
    return strlen($d) === 9 ? '254' . $d : $d;
}

/** Changes to the forms made in the Management Centre: which are closed, which answers are needed, extra questions. */
function lcc_form_changes(string $id): array {
    static $j = null; if ($j === null) { $j = json_decode((string)@file_get_contents(LCC_PRIVATE . '/forms.json'), true) ?: []; }
    return ['closed' => in_array($id, $j['closed'] ?? [], true), 'set' => $j['fields'][$id]['set'] ?? [], 'extra' => $j['fields'][$id]['extra'] ?? []];
}
/** The form a visitor used: its type, and for questions also the page. */
function lcc_form_id(string $kind): string { $f = (string)(is_string($_POST['form'] ?? null) ? $_POST['form'] : ''); return $kind === 'ask' && preg_match('~^ask:[a-z0-9-]{1,60}$~', $f) ? $f : $kind; }
/** Answers to extra questions, as label => answer, and what is missing. */
function lcc_form_extra(string $id, array $post): array {
    $out = []; $bad = [];
    foreach (lcc_form_changes($id)['extra'] as $e) {
        $v = isset($post[$e['name']]) && is_string($post[$e['name']]) ? lcc_clean($post[$e['name']], $e['type'] === 'long' ? 800 : 200) : '';
        if ($v === '') { if (!empty($e['req'])) { $bad[$e['name']] = 'Please fill this in.'; } continue; }
        if (($e['type'] === 'choice' && !in_array($v, $e['options'], true)) || ($e['type'] === 'date' && !lcc_is_date($v)) || ($e['type'] === 'number' && !is_numeric($v))) { $bad[$e['name']] = 'Please check this answer.'; continue; }
        $out[$e['label']] = $v;
    }
    return [$out, $bad];
}

/** Returns [clean values, errors by field]. Unknown fields are ignored; choices must be on the list. */
function lcc_form_read(string $kind, array $post): array {
    $data = []; $bad = []; $set = lcc_form_changes(lcc_form_id($kind))['set'];
    foreach (lcc_forms()[$kind]['fields'] as $k => $f) {
        if (isset($set[$k]['req'])) { $f[2] = $set[$k]['req']; }
        $v = isset($post[$k]) && is_string($post[$k]) ? lcc_clean($post[$k], $f[1]) : '';
        if ($v === '') { if ($f[2]) { $bad[$k] = 'Please fill this in.'; } $data[$k] = ''; continue; }
        if (is_array($f[3]) && !isset($f[3][$v])) { $bad[$k] = 'Please choose one from the list.'; }
        elseif ($f[3] === 'email' && !filter_var($v, FILTER_VALIDATE_EMAIL)) { $bad[$k] = 'Please check the email address.'; }
        elseif ($f[3] === 'phone' && !preg_match('/^\+?[0-9]{9,15}$/', preg_replace('/[\s().-]/', '', $v) ?? '')) { $bad[$k] = 'Please check the phone number.'; }
        $data[$k] = $v;
    }
    if (($data['contact_by'] ?? '') === 'email' && ($data['email'] ?? '') === '') { $bad['email'] = 'Please add your email, or choose another way.'; }
    return [$data, $bad];
}

/**
 * Saves one record outside public reach. The same phone number registering again for the same thing within 60 days
 * is added to the first record as a repeat (newest answers kept), so the office sees one person once. The visitor gets
 * the same reply either way: the form never reveals whether a number is already registered.
 */
function lcc_form_store(string $kind, array $data, array $extra = []): bool {
    $dir = LCC_PRIVATE . '/submissions';
    if (!is_dir($dir) && !mkdir($dir, 0700, true) && !is_dir($dir)) { return false; }
    $lock = fopen($dir . '/.lock', 'c');
    if (!$lock || !flock($lock, LOCK_EX)) { return false; }
    $ok = false; $now = time();
    $key = hash('sha256', $kind . '|' . lcc_phone_key($data['phone']) . '|' . $data[lcc_forms()[$kind]['group']]);
    foreach (array_reverse(glob($dir . '/*.json') ?: []) as $file) {
        $made = DateTime::createFromFormat('Ymd-His', substr(basename($file), 0, 15));
        if ($made && $made->getTimestamp() < $now - 60 * 86400) { break; }
        $old = json_decode((string)file_get_contents($file), true);
        if (!is_array($old) || ($old['key'] ?? '') !== $key) { continue; }
        if ($extra) { $old['extra'] = $extra; }
        if (($old['data'] ?? []) != $data) {
            $old['earlier'] = array_slice(array_merge([['at' => $old['updated'] ?? $old['received'], 'data' => $old['data'] ?? []]], $old['earlier'] ?? []), 0, 3);
            $old['data'] = $data; $old['read'] = false;
        }
        $old['repeat'] = (int)($old['repeat'] ?? 0) + 1; $old['updated'] = date('c');
        $ok = lcc_put_json($file, $old);
        flock($lock, LOCK_UN); fclose($lock);
        return $ok;
    }
    $id = bin2hex(random_bytes(8));
    $ok = lcc_put_json($dir . '/' . date('Ymd-His') . '-' . $id . '.json', ['id' => $id, 'type' => $kind, 'received' => date('c'), 'key' => $key, 'form' => lcc_form_id($kind), 'data' => $data, 'read' => false] + ($extra ? ['extra' => $extra] : []));
    flock($lock, LOCK_UN); fclose($lock);
    return $ok;
}

/** Whole file or nothing: written beside, then moved into place. */
function lcc_put_json(string $file, array $rec): bool {
    $json = json_encode($rec, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
    if ($json === false) { return false; }
    $tmp = $file . '.tmp';
    if (file_put_contents($tmp, $json, LOCK_EX) !== strlen($json)) { @unlink($tmp); return false; }
    @chmod($tmp, 0600);
    return rename($tmp, $file);
}

// ---------- prayer: the timetable and the announced nights (data/content.json "prayer")
function lcc_is_date(string $d): bool { return (bool)preg_match('/^(\d{4})-(\d\d)-(\d\d)$/', $d, $m) && checkdate((int)$m[2], (int)$m[3], (int)$m[1]); }
function lcc_is_time(string $t): bool { return (bool)preg_match('/^([01]\d|2[0-3]):[0-5]\d$/', $t); }
function lcc_new_id(string $name, array $taken): string {
    $base = trim(substr((string)preg_replace('/[^a-z0-9]+/', '-', strtolower($name)), 0, 50), '-') ?: 'prayer'; $id = $base;
    for ($n = 2; in_array($id, $taken, true); $n++) { $id = $base . '-' . $n; }
    return $id;
}
/** Published events live in content.json, which anyone can read; drafts stay in private/. */
function lcc_prayer_events(array $c): array {
    $f = LCC_PRIVATE . '/prayer-drafts.json'; $d = is_file($f) ? json_decode((string)file_get_contents($f), true) : [];
    return array_merge($c['prayer']['events'] ?? [], is_array($d) ? $d : []);
}
function lcc_prayer_store(array &$c, array $all): bool {
    $c['prayer']['events'] = array_values(array_filter($all, function ($x) { return !empty($x['published']); }));
    return lcc_put_json(LCC_PRIVATE . '/prayer-drafts.json', array_values(array_filter($all, function ($x) { return empty($x['published']); })));
}
/** When an event leaves the list. Same rule as ends() in tools/prayer_page.py and assets/js/serve.js. */
function lcc_prayer_ends(array $x): DateTime {
    $z = new DateTimeZone('Africa/Nairobi');
    if (($x['date'] ?? '') === '') { return new DateTime((($x['until'] ?? '') ?: '9999-12-30') . ' 23:59', $z); }
    $st = $x['start'] ?? ''; $en = ($x['end'] ?? '') ?: ($st >= '18:00' ? '06:00' : '23:59'); $u = $x['until'] ?? '';
    $t = new DateTime(($u ?: $x['date']) . ' ' . $en, $z);
    return ($st !== '' && $en <= $st && $u === '') ? $t->modify('+1 day') : $t;
}
