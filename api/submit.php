<?php
declare(strict_types=1);
// Receives contact, prayer, visit, department, outreach and Store forms. Submissions are stored in private/submissions (never public).
require dirname(__DIR__) . '/private/bootstrap.php';
lcc_headers();
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { lcc_json(405, ['error' => 'Method not allowed.']); }
if (!lcc_csrf_ok($_POST['csrf'] ?? null)) { lcc_json(403, ['error' => 'Your session expired. Please refresh the page and try again.']); }
if (!empty($_POST['website'])) { lcc_json(200, ['ok' => true]); } // honeypot: silently accept bots
$cfg = lcc_config();
// Structured forms: a department registration, an offer to help with outreach, or a gift for the Store.
$kind = is_string($_POST['type'] ?? null) ? $_POST['type'] : '';
$phone = (string)(lcc_read_content()['contact']['phone'] ?? '') ?: '0722 864 864';
$fid = lcc_form_id($kind); if (lcc_form_changes($fid)['closed']) { lcc_json(403, ['error' => 'This form is closed for now. Please call ' . $phone . '.']); }
[$extra, $miss] = lcc_form_extra($fid, $_POST);
if (isset(lcc_forms()[$kind])) {
    [$data, $bad] = lcc_form_read($kind, $_POST); $bad += $miss;
    if ($bad) { lcc_json(422, ['error' => 'Please check the highlighted answers.', 'fields' => $bad]); }
    if (!lcc_rate_ok('serve', (int)($cfg['max_per_hour'] ?? 5))) { lcc_json(429, ['error' => 'Too many forms from this connection. Please try again later or call ' . $phone . '.']); }
    if (!lcc_form_store($kind, $data, $extra)) { lcc_json(500, ['error' => 'We could not save this, so nothing was sent. Please call ' . $phone . '.']); }
    lcc_notify($cfg, $kind);
    lcc_json(200, ['ok' => true, 'saved' => true, 'message' => lcc_forms()[$kind]['thanks']]);
}

if (!lcc_rate_ok('submit', (int)($cfg['max_per_hour'] ?? 5))) { lcc_json(429, ['error' => 'Too many messages from this connection. Please try again later or call ' . $phone . '.']); }

$type = in_array($kind, ['prayer', 'visit', 'testimony'], true) ? $kind : 'contact';
$name = lcc_clean((string)($_POST['name'] ?? ''), 100);
$reply = lcc_clean((string)($_POST['reply'] ?? ''), 120);
$msg = lcc_clean((string)($_POST['message'] ?? ''), $type === 'testimony' ? 6000 : 3000);
if ($msg === '') { lcc_json(422, ['error' => 'Please write a message.']); }
if ($miss) { lcc_json(422, ['error' => 'Please check your answers.', 'fields' => $miss]); }
if ($type === 'testimony') { // read by the office first; nothing is published from here
    if (empty($_POST['consent'])) { lcc_json(422, ['error' => 'Please tick the box that lets the church read this.']); }
    if ($reply === '') { lcc_json(422, ['error' => 'Please leave a phone number or email, so that we can talk with you before anything is published.']); }
}
if (!in_array($type, ['prayer', 'testimony'], true) && ($name === '' || $reply === '')) { lcc_json(422, ['error' => 'Please give your name and an email or phone number.']); }
if ($type === 'prayer' && empty($_POST['consent'])) { lcc_json(422, ['error' => 'Please tick the consent box.']); }

$rec = ['id' => bin2hex(random_bytes(8)), 'type' => $type, 'received' => date('c'), 'name' => $name, 'reply' => $reply, 'message' => $msg, 'read' => false] + ($extra ? ['extra' => $extra] : []);
if ($type === 'prayer') { $rec['share'] = ($_POST['share'] ?? '') === 'team' ? 'team' : 'pastors'; }
if ($type === 'testimony') { $rec += ['title' => lcc_clean((string)($_POST['title'] ?? ''), 120), 'category' => lcc_clean((string)($_POST['category'] ?? 'other'), 14), 'anonymous' => !empty($_POST['anonymous']), 'consent' => true]; }
$dir = LCC_PRIVATE . '/submissions';
if (!is_dir($dir)) { mkdir($dir, 0700, true); }
if (file_put_contents($dir . '/' . date('Ymd-His') . '-' . $rec['id'] . '.json', json_encode($rec, JSON_UNESCAPED_UNICODE), LOCK_EX) === false) {
    lcc_json(500, ['error' => 'We could not save your message. Please call ' . $phone . '.']);
}
lcc_notify($cfg, $type);
lcc_json(200, ['ok' => true]);
