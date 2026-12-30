<?php
declare(strict_types=1);
// The Event Banner Manager and the Sermon Manager. Loaded by admin/index.php after sign-in; every POST has passed the csrf check there.
require_once __DIR__ . '/stores.php';

const SERMON_CATS = ['sermon' => 'Messages', 'service' => 'Sunday services', 'praise' => 'Praise Express', 'special' => 'Special services', 'worship' => 'Worship', 'conference' => 'Conference', 'story' => 'Stories'];
const BANNER_CATS = ['Conference', 'Sunday service', 'Prayer', 'Youth', 'Men', 'Women', 'Children', 'Outreach', 'Leadership', 'Celebration', 'Other'];
const BANNER_TONES = ['navy' => 'Deep navy', 'royal' => 'Royal blue', 'red' => 'Dark red', 'ember' => 'Dark ember', 'night' => 'Near black', 'ivory' => 'Ivory'];
const BANNER_MOVES = ['reveal' => 'Diagonal reveal', 'slide' => 'Slide across', 'rise' => 'Rise from below', 'zoom' => 'Slow zoom', 'fade' => 'Fade'];

function mg_tell(string $m, bool $ok = true): void { $_SESSION['flash'] = [$m, $ok]; if ($ok) { $t = mc_s('title', 90); if ($t === '') { foreach (lcc_store(mc_g('manage', 10) === 'sermons' ? 'sermons' : 'banners')['items'] as $x) { if ($x['id'] === mc_s('id', 80)) { $t = $x['title']; } } } mc_log(mc_g('manage', 10) === 'sermons' ? 'Sermons' : 'Events', strtok($m, '.') . ($t !== '' ? ': “' . $t . '”' : '')); } }
function mg_go(string $q): void { if ($_SERVER['REQUEST_METHOD'] === 'POST' && !empty($_SESSION['flash'][1])) { try { mc_publish(); } catch (Throwable $e) { error_log('LCC publish: ' . $e->getMessage()); } } header('Location: ./?' . $q, true, 303); exit; }
function mg_who(): string { return (string)(mc_me()['name'] ?? 'The website'); }
function mg_hid(string $a, string $id = ''): string { return '<input type="hidden" name="csrf" value="' . lcc_e(lcc_csrf_token()) . '"><input type="hidden" name="action" value="' . $a . '">' . ($id !== '' ? '<input type="hidden" name="id" value="' . lcc_e($id) . '">' : ''); }
function mg_find(array $items, string $id): ?array { foreach ($items as $x) { if ($x['id'] === $id) { return $x; } } return null; }
function mg_day(string $d): string { $t = lcc_when($d); return $t ? $t->format('j M Y') : ''; }
function mg_time(string $d): string { $t = lcc_when($d); return $t ? $t->setTimezone(new DateTimeZone(LCC_ZONE))->format('j M Y, H:i') : 'not yet'; }
function mg_small(string $p): string { return preg_match('~^assets/(uploads|img/stage)/~', $p) && is_file(LCC_ROOT . '/' . preg_replace('~\.webp$~', '-s.webp', $p)) ? preg_replace('~\.webp$~', '-s.webp', $p) : $p; }
/** Pictures uploaded here go when their record is deleted, unless another record still uses them. */
function mg_drop(array $gone, array $left, array $keys): void {
    $used = []; foreach ($left as $x) { foreach ($keys as $k) { $used[] = $x[$k] ?? ''; } }
    foreach ($keys as $k) { $p = $gone[$k] ?? ''; if (preg_match('~^assets/uploads/(banner|sermon)-[a-z0-9-]+\.(webp|jpg|png)$~', $p) && !in_array($p, $used, true)) { foreach ([$p, preg_replace('~\.webp$~', '-s.webp', $p)] as $f) { if (is_file(LCC_ROOT . '/' . $f)) { unlink(LCC_ROOT . '/' . $f); } } } }
}
function mg_opts(array $o, string $v): string { $h = ''; foreach ($o as $k => $l) { $k = (string)$k; $h .= '<option value="' . lcc_e($k) . '"' . ($k === $v ? ' selected' : '') . '>' . lcc_e($l) . '</option>'; } return $h; }
function mg_del(string $act, string $id, string $title): string { return '<details class="del"><summary>Delete</summary><form method="post">' . mg_hid($act, $id) . '<p>Delete “' . lcc_e($title) . '” for good? This cannot be undone.</p><button class="bad" name="do" value="delete">Yes, delete it</button></form></details>'; }

function manage(string $view, string $act): void {
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && !$_POST) { mg_tell('Not saved. The pictures together were too large for the server. Use smaller ones.', false); mg_go('manage=' . $view); }
    if ($view === 'banners') { banners_page($act); } else { sermons_page($act); }
}

// ---------------------------------------------------------------- Event Banner Manager
function banners_page(string $act): void {
    $s = function (string $k, int $max = 300): string { return lcc_clean((string)($_POST[$k] ?? ''), $max); };
    $items = lcc_store('banners')['items']; $id = $s('id', 80); $err = ''; $form = null;
    if ($act === 'banner_order') {
        $ids = array_map('strval', (array)($_POST['ids'] ?? []));
        $ok = lcc_store_change('banners', function ($a) use ($ids) { foreach ($a as $k => $b) { $p = array_search($b['id'], $ids, true); if ($p !== false) { $a[$k]['order'] = $p + 1; } } return $a; });
        if (!empty($_POST['js'])) { lcc_json($ok ? 200 : 500, ['ok' => $ok]); } mg_tell($ok ? 'New order saved.' : 'Could not save.', $ok); mg_go('manage=banners');
    }
    if ($act === 'banner_do') {
        $do = $s('do', 12); $x = mg_find($items, $id); if (!$x) { mg_go('manage=banners'); }
        if ($do === 'publish' && ($why = banner_wrong($x, true)) !== '') { mg_tell('Not published. ' . $why, false); mg_go('manage=banners&edit=' . rawurlencode($id)); }
        $new = '';
        $ok = lcc_store_change('banners', function ($a) use ($do, $id, &$new) {
            $out = []; foreach (array_values($a) as $b) {
                if ($b['id'] !== $id) { $out[] = $b; continue; }
                if ($do === 'delete') { mg_drop($b, array_filter($a, function ($z) use ($id) { return $z['id'] !== $id; }), ['desktop', 'mobile', 'poster']); continue; }
                if ($do === 'duplicate') { $c = $b; $new = $c['id'] = $c['slug'] = lcc_new_id($b['title'] . ' copy', array_column($a, 'id')); $c['title'] = $b['title'] . ' (copy)'; $c['status'] = 'draft'; $c['featured'] = false; $c['order'] = count($a) + 1; $c['created'] = $c['updated'] = lcc_now()->format('c'); $c['created_by'] = $c['updated_by'] = mg_who(); $out[] = $b; $out[] = $c; continue; }
                $to = ['publish' => 'published', 'unpublish' => 'draft', 'archive' => 'archived', 'restore' => 'draft'][$do] ?? ''; if ($to !== '') { $b['status'] = $to; $b['updated'] = lcc_now()->format('c'); $b['updated_by'] = mg_who(); } $out[] = $b;
            } return $out; });
        $say = ['publish' => 'Published.', 'unpublish' => 'Taken off the homepage and kept as a draft.', 'archive' => 'Archived. It is off the homepage; its record and pictures are kept.', 'restore' => 'Back in the drafts.', 'delete' => 'Deleted.', 'duplicate' => 'Copied. The copy is a draft: change what is different, then publish it.'][$do] ?? 'Saved.';
        mg_tell($ok ? $say : 'Could not save.', $ok); mg_go('manage=banners' . ($new !== '' ? '&edit=' . rawurlencode($new) : ''));
    }
    if ($act === 'banner_save') {
        $old = $id !== '' ? mg_find($items, $id) : null; $do = $s('do', 12); $b = $old ?? ['order' => count($items) + 1, 'status' => 'draft'];
        foreach (['title' => 90, 'category' => 40, 'theme' => 120, 'description' => 220, 'venue' => 120, 'start' => 10, 'end' => 10, 'start_time' => 5, 'end_time' => 5, 'show_from' => 16, 'show_until' => 16, 'alt' => 250, 'register_url' => 300, 'info_url' => 300, 'extra_url' => 300, 'cta_label' => 30, 'info_label' => 30, 'extra_label' => 30, 'artwork' => 10, 'details' => 3000, 'programme' => 3000, 'speakers' => 1500] as $k => $m) { $b[$k] = $s($k, $m); }
        $b['cta_label'] = $b['cta_label'] ?: 'Register now'; $b['info_label'] = $b['info_label'] ?: 'Learn more'; $b['extra_label'] = $b['extra_label'] ?: 'More'; $b['end'] = $b['end'] ?: $b['start'];
        $b['focal'] = max(0, min(100, (int)$s('fx', 3))) . '% ' . max(0, min(100, (int)$s('fy', 3))) . '%';
        $b['seconds'] = max(4, min(20, (int)$s('seconds', 3) ?: 8)); $b['off_home'] = empty($_POST['on_home']); $b['countdown'] = !empty($_POST['countdown']); $b['featured'] = !empty($_POST['featured']); $b['fit'] = ($_POST['fit'] ?? '') === 'fill' ? 'fill' : 'whole';
        $b['tone'] = isset(BANNER_TONES[$s('tone', 10)]) ? $s('tone', 10) : 'navy'; $b['transition'] = isset(BANNER_MOVES[$s('transition', 10)]) ? $s('transition', 10) : 'reveal';
        if ($do === 'publish') { $b['status'] = 'published'; } elseif ($do === 'draft') { $b['status'] = 'draft'; }
        $err = banner_wrong($b, false); $notes = []; $up = [];
        if ($err === '') { foreach (['desktop', 'mobile', 'poster'] as $k) {
            if (!empty($_POST['no_' . $k])) { $b[$k] = ''; } $b[$k] = $b[$k] ?? '';
            [$p, $w] = lcc_picture($_FILES[$k] ?? null, 'banner-' . $k); if ($w !== '') { $err = ucfirst($k) . ' picture: ' . $w; break; }
            if ($p !== '') { $b[$k] = $p; $up[$k] = $p; [$pw] = lcc_picture_size($p); if ($pw < ['desktop' => 1200, 'mobile' => 640, 'poster' => 600][$k]) { $notes[] = "The $k picture is only $pw pixels wide and may look soft."; } }
        } }
        if ($err === '' && $b['status'] === 'published') { $err = banner_wrong($b, true); }
        if ($err === '') {
            $now = lcc_now()->format('c'); if (!$old) { $b['id'] = $b['slug'] = lcc_new_id($b['title'], array_column($items, 'id')); $b['created'] = $now; $b['created_by'] = mg_who(); }
            $b['updated'] = $now; $b['updated_by'] = mg_who(); $pos = max(1, min(count($items) + 1, (int)$s('order', 3) ?: (int)$b['order']));
            $ok = lcc_store_change('banners', function ($a) use ($b, $pos) {
                $a = array_values(array_filter($a, function ($x) use ($b) { return $x['id'] !== $b['id']; })); usort($a, function ($x, $y) { return ($x['order'] ?? 99) <=> ($y['order'] ?? 99); });
                if ($b['featured']) { foreach ($a as $k => $x) { $a[$k]['featured'] = false; } } array_splice($a, $pos - 1, 0, [$b]); foreach ($a as $k => $x) { $a[$k]['order'] = $k + 1; } return $a; });
            $st = lcc_banner_state($b); $say = ['draft' => 'Saved as a draft. It is not on the website.', 'published' => empty($b['off_home']) ? 'Published. It is on the Events page and in the homepage slideshow now.' : 'Published. It is on the Events page now.', 'scheduled' => 'Scheduled. It joins the homepage by itself on ' . mg_time($b['show_from']) . '.', 'expired' => 'Saved, but the event or its display period is already over, so it is not shown.', 'archived' => 'Saved in the archive.'][$st];
            mg_tell($ok ? trim($say . ' ' . implode(' ', $notes)) : 'Could not save. Check that the private folder can be written to.', $ok); mg_go('manage=banners' . ($do === 'preview' ? '&preview=' : '&saved=') . rawurlencode($b['id']));
        }
        $b['status'] = $old['status'] ?? 'draft'; $b['order'] = (int)$s('order', 3) ?: $b['order']; $form = $b; // refused: it is still what it was
    }
    if (isset($_GET['preview'])) { $x = mg_find($items, (string)$_GET['preview']); if ($x) { mg_page('Preview: ' . $x['title'], 'banners', preview_frames('../index.html?stage-preview=' . rawurlencode($x['id']), 'manage=banners&edit=' . rawurlencode($x['id']), mg_hid('banner_do', $x['id']), $x['status'] === 'published')); } }
    if ($form === null && isset($_GET['edit'])) { $form = mg_find($items, (string)$_GET['edit']); }
    if ($form === null && isset($_GET['new'])) { $form = []; }
    if ($form !== null) { mg_page(empty($form['id']) ? 'New event' : 'Edit: ' . $form['title'], 'banners', banner_form($form, $err, count($items))); }

    $n = ['published' => 0, 'scheduled' => 0, 'draft' => 0, 'expired' => 0, 'archived' => 0]; foreach ($items as $b) { $n[lcc_banner_state($b)]++; }
    $pick = (string)($_GET['show'] ?? ''); ob_start(); ?>
<div class="top"><p class="lead">Published events join the Events page and the homepage slideshow, in this order. Past events leave by themselves.</p><a class="btn" href="?manage=banners&amp;new=1">Add an event</a></div>
<?= mg_tiles('banners', ['' => ['Total', count($items)], 'published' => ['Published', $n['published']], 'scheduled' => ['Scheduled', $n['scheduled']], 'draft' => ['Drafts', $n['draft']], 'expired' => ['Expired', $n['expired']], 'archived' => ['Archived', $n['archived']]], $pick) ?>
<table class="list" data-order><caption class="sr">Event banners in slideshow order</caption><thead><tr><th>Order</th><th>Picture</th><th>Event</th><th>Date</th><th>Status</th><th>On the homepage</th><th>Last updated</th><th>Actions</th></tr></thead><tbody>
<?php $L = lcc_banner_sort($items); $ids = array_column($L, 'id'); foreach ($L as $i => $b): $st = lcc_banner_state($b); if ($pick !== '' ? $pick !== $st : $st === 'archived') { continue; } $e = rawurlencode($b['id']); ?>
<tr data-id="<?= lcc_e($b['id']) ?>"><td data-l="Order"><span class="ord"><span class="grip" draggable="true" title="Drag to change the order" aria-hidden="true">⠿</span><b><?= $i + 1 ?></b><?php foreach ([-1 => ['↑', 'up'], 1 => ['↓', 'down']] as $d => $w): if (!isset($ids[$i + $d])) { continue; } $o = $ids; [$o[$i], $o[$i + $d]] = [$o[$i + $d], $o[$i]]; ?><form method="post"><?= mg_hid('banner_order') ?><?php foreach ($o as $z): ?><input type="hidden" name="ids[]" value="<?= lcc_e($z) ?>"><?php endforeach; ?><button class="mini" aria-label="Move <?= lcc_e($b['title']) ?> <?= $w[1] ?>"><?= $w[0] ?></button></form><?php endforeach; ?></span></td>
<td data-l="Picture"><?php $p = $b['poster'] ?: $b['desktop']; ?><?= $p ? '<img src="../' . lcc_e(mg_small($p)) . '" alt="" width="112" height="70" loading="lazy">' : '<span class="none">No picture yet</span>' ?></td>
<td data-l="Event"><a href="?manage=banners&amp;edit=<?= $e ?>"><b><?= lcc_e($b['title']) ?></b></a><small><?= lcc_e($b['category']) ?><?= !empty($b['featured']) ? ', always first' : '' ?>. <?= ($b['artwork'] ?? '') === 'official' ? 'Official artwork' : 'Designed for the website' ?></small></td>
<td data-l="Date"><?= lcc_e(mg_day($b['start'])) ?><?= $b['end'] && $b['end'] !== $b['start'] ? '<br>to ' . lcc_e(mg_day($b['end'])) : '' ?></td><td data-l="Status"><span class="st s-<?= $st ?>"><?= ucfirst($st) ?></span></td>
<td data-l="On the homepage"><small>From <?= $b['show_from'] ? lcc_e(mg_time($b['show_from'])) : 'publishing' ?><br>until <?= $b['show_until'] ? lcc_e(mg_time($b['show_until'])) : 'the event ends' ?></small></td><td data-l="Last updated"><small><?= lcc_e(mg_time($b['updated'])) ?><br>by <?= lcc_e($b['updated_by']) ?></small></td>
<td data-l="Actions"><div class="acts"><a href="?manage=banners&amp;edit=<?= $e ?>">Edit</a><a href="?manage=banners&amp;preview=<?= $e ?>">Preview</a><form method="post"><?= mg_hid('banner_do', $b['id']) ?><?php foreach (($b['status'] === 'archived' ? ['restore' => 'Restore'] : ($b['status'] === 'published' ? ['unpublish' => 'Unpublish'] : ['publish' => 'Publish']) + ['duplicate' => 'Duplicate', 'archive' => 'Archive']) as $k => $w): ?><button class="link" name="do" value="<?= $k ?>"><?= $w ?></button><?php endforeach; ?></form><?= mg_del('banner_do', $b['id'], $b['title']) ?></div></td></tr>
<?php endforeach; ?></tbody></table><p class="none" data-empty hidden>Nothing here.</p>
<?php mg_page('Event Banner Manager', 'banners', (string)ob_get_clean());
}

function banner_wrong(array $b, bool $live): string {
    if (($b['title'] ?? '') === '') { return 'Give the event a title.'; }
    if (!lcc_is_date($b['start'] ?? '')) { return 'Give the first day of the event.'; }
    if (!lcc_is_date($b['end'] ?: $b['start']) || ($b['end'] ?: $b['start']) < $b['start']) { return 'The last day comes before the first day.'; }
    foreach (['start_time', 'end_time'] as $k) { if (($b[$k] ?? '') !== '' && !lcc_is_time($b[$k])) { return 'Times look like 21:30.'; } }
    foreach (['show_from', 'show_until'] as $k) { if (($b[$k] ?? '') !== '' && (!preg_match('/^\d{4}-\d\d-\d\dT\d\d:\d\d$/', $b[$k]) || !lcc_when($b[$k]))) { return 'The display period is not a real date and time.'; } }
    if (!empty($b['show_from']) && !empty($b['show_until']) && $b['show_until'] <= $b['show_from']) { return 'The display period ends before it starts.'; }
    foreach (['register_url', 'info_url', 'extra_url'] as $k) { if (!lcc_link($b[$k] ?? '')) { return 'Links start with https:// or name a page of this site, for example conference.html.'; } }
    if ($live && empty($b['off_home']) && ($b['desktop'] ?? '') === '' && ($b['poster'] ?? '') === '') { return 'Add a desktop picture or a poster before publishing.'; }
    if ($live && ($b['alt'] ?? '') === '' && (($b['desktop'] ?? '') !== '' || ($b['poster'] ?? '') !== '')) { return 'Describe the picture in a few words, for people who cannot see it.'; }
    return '';
}

function banner_form(array $b, string $err, int $count): string {
    $new = empty($b['id']); $v = function (string $k, string $d = '') use ($b): string { return lcc_e((string)($b[$k] ?? $d)); }; [$fx, $fy] = array_map('intval', explode(' ', ($b['focal'] ?? '') ?: '50% 40%')); $live = ($b['status'] ?? '') === 'published';
    $in = function (string $k, string $l, string $type = 'text', string $x = '', string $d = '') use ($v): string { return "<label>$l<input name=\"$k\" type=\"$type\" value=\"" . $v($k, $d) . "\" $x></label>"; };
    ob_start(); ?>
<?= $err !== '' ? '<p class="say bad" role="alert">Not saved. ' . lcc_e($err) . ' Choose any new pictures again.</p>' : '' ?>
<form method="post" enctype="multipart/form-data" class="edit" data-banner><?= mg_hid('banner_save', (string)($b['id'] ?? '')) ?><div class="cols"><div>
<fieldset><legend>The event</legend><?= $in('title', 'Title', 'text', 'maxlength="90" required') ?><div class="two"><label>Category<select name="category"><?= mg_opts(array_combine(BANNER_CATS, BANNER_CATS), (string)($b['category'] ?? 'Conference')) ?></select></label><?= $in('theme', 'Theme, if it has one', 'text', 'maxlength="120"') ?></div>
<label>One short sentence<textarea name="description" maxlength="220" rows="2"><?= $v('description') ?></textarea></label><?= $in('venue', 'Venue', 'text', 'maxlength="120"', 'LCC, General Kariba Street, Freehold, Nakuru') ?>
<div class="four"><?= $in('start', 'First day', 'date', 'required') ?><?= $in('end', 'Last day', 'date') ?><?= $in('start_time', 'Starts at', 'time') ?><?= $in('end_time', 'Ends at', 'time') ?></div></fieldset>
<fieldset><legend>Pictures</legend><p class="hint">JPG, PNG or WebP, up to 8 MB each. A poster is always shown whole. The desktop picture is used when both are given.</p><div class="pics">
<?php foreach (['desktop' => ['Desktop picture', 'About 1600 by 1000'], 'mobile' => ['Phone picture', 'About 1080 by 1100, optional'], 'poster' => ['Poster', 'Any shape']] as $k => $l): $p = (string)($b[$k] ?? ''); ?>
<div class="pic" data-pic="<?= $k ?>"><b><?= $l[0] ?></b><small><?= $l[1] ?></small><div class="shot"><?= $p ? '<img src="../' . lcc_e(mg_small($p)) . '" alt="Current ' . strtolower($l[0]) . '">' : '<span>No picture</span>' ?></div><label class="file"><?= $p ? 'Replace' : 'Choose' ?> <?= strtolower($l[0]) ?><input type="file" name="<?= $k ?>" accept="image/jpeg,image/png,image/webp"></label><?= $p ? '<label class="tick"><input type="checkbox" name="no_' . $k . '" value="1"> Remove it</label>' : '' ?><p class="msg" role="status"></p></div>
<?php endforeach; ?></div><?= $in('alt', 'Describe the picture for people who cannot see it', 'text', 'maxlength="250"') ?>
<div class="two"><label>How the picture sits<select name="fit"><?= mg_opts(['whole' => 'Show all of it', 'fill' => 'Fill the space (edges may be cut)'], (string)($b['fit'] ?? 'whole')) ?></select></label><label>Where the artwork came from<select name="artwork"><?= mg_opts(['official' => 'Official LCC artwork', 'designed' => 'Designed for the website'], (string)($b['artwork'] ?? 'official')) ?></select></label></div>
<div class="two"><label>Keep in view, left to right<input type="range" name="fx" min="0" max="100" value="<?= $fx ?>"></label><label>Keep in view, top to bottom<input type="range" name="fy" min="0" max="100" value="<?= $fy ?>"></label></div><p class="hint">You can also click the most important spot on the desktop picture.</p></fieldset>
<fieldset><legend>For people who want to know more</legend><p class="hint">Fill in any of these and the event gets a page of its own.</p><?php foreach (['details' => 'About this event', 'programme' => 'Programme', 'speakers' => 'Speakers'] as $k => $l): ?><label><?= $l ?><textarea name="<?= $k ?>" rows="4" maxlength="<?= $k === 'speakers' ? 1500 : 3000 ?>"><?= $v($k) ?></textarea></label><?php endforeach; ?><p class="hint">Start a line with “- ” to make a list.</p></fieldset>
<fieldset><legend>Buttons</legend><?php foreach (['register_url' => ['Registration link', 'cta_label', 'Register now'], 'info_url' => ['Information link', 'info_label', 'Learn more'], 'extra_url' => ['Another link, optional', 'extra_label', 'More']] as $k => $l): ?><div class="two"><?= $in($k, $l[0], 'text', 'maxlength="300" placeholder="https://… or conference.html" inputmode="url"') ?><?= $in($l[1], 'Words on the button', 'text', 'maxlength="30"', $l[2]) ?></div><?php endforeach; ?></fieldset>
</div><div class="side"><fieldset><legend>Publishing</legend><?php if (!$new): ?><p>Now: <span class="st s-<?= lcc_banner_state($b) ?>"><?= ucfirst(lcc_banner_state($b)) ?></span></p><?php endif; ?>
<?= $in('show_from', 'Show from (empty: at once)', 'datetime-local') ?><?= $in('show_until', 'Take down (empty: when the event ends)', 'datetime-local') ?><p class="hint">Nairobi time. A later “show from” schedules it.</p>
<?php if ($live): ?><button name="do" value="save">Save changes</button><button class="alt" name="do" value="preview">Save and preview</button><button class="alt" name="do" value="draft">Take off the homepage</button><?php else: ?><button name="do" value="publish" data-pub>Publish</button><button class="alt" name="do" value="draft">Save as draft</button><button class="alt" name="do" value="preview">Save draft and preview</button><?php endif; ?></fieldset>
<fieldset><legend>On the homepage</legend><label class="tick"><input type="checkbox" name="on_home" value="1"<?= empty($b['off_home']) ? ' checked' : '' ?>> Show it in the homepage slideshow</label><label>Position<input name="order" type="number" min="1" max="<?= $count + 1 ?>" value="<?= (int)($b['order'] ?? $count + 1) ?>"></label><label class="tick"><input type="checkbox" name="featured" value="1"<?= !empty($b['featured']) ? ' checked' : '' ?>> Always first</label><label class="tick"><input type="checkbox" name="countdown" value="1"<?= !empty($b['countdown']) ? ' checked' : '' ?>> Show a countdown</label>
<label>Seconds on screen<input name="seconds" type="number" min="4" max="20" value="<?= (int)($b['seconds'] ?? 8) ?>"></label><label>How it comes in<select name="transition"><?= mg_opts(BANNER_MOVES, (string)($b['transition'] ?? 'reveal')) ?></select></label><label>Background colour<select name="tone"><?= mg_opts(BANNER_TONES, (string)($b['tone'] ?? 'navy')) ?></select></label></fieldset>
<?php if (!$new): ?><p class="hint">Made <?= lcc_e(mg_time($b['created'])) ?> by <?= $v('created_by') ?>.<br>Changed <?= lcc_e(mg_time($b['updated'])) ?> by <?= $v('updated_by') ?>.</p><?php endif; ?></div></div></form>
<?php return (string)ob_get_clean();
}

function preview_frames(string $src, string $back, string $hid, bool $live): string {
    return '<div class="top"><p class="lead">The real page with this record in it. Only signed-in administrators can see a draft here.</p><span class="acts"><a href="?' . lcc_e($back) . '">Back to editing</a>' . ($live ? '' : '<form method="post">' . $hid . '<button name="do" value="publish">Publish</button></form>') . '</span></div>
<div class="frames"><figure><figcaption>Desktop</figcaption><div class="fr" data-w="1440" data-h="960"><iframe src="' . lcc_e($src) . '" title="Desktop preview" width="1440" height="960"></iframe></div></figure><figure><figcaption>Phone</figcaption><div class="fr" data-w="390" data-h="960"><iframe src="' . lcc_e($src) . '" title="Phone preview" width="390" height="960"></iframe></div></figure></div>';
}

// ---------------------------------------------------------------- Sermon Manager
function sermons_page(string $act): void {
    $s = function (string $k, int $max = 300): string { return lcc_clean((string)($_POST[$k] ?? ''), $max); };
    if (isset($_GET['about'])) { $i = lcc_youtube_id((string)$_GET['about']); lcc_json(200, ($i === '' ? null : lcc_youtube_about($i)) ?? ['title' => '', 'channel' => '']); }
    $items = lcc_store('sermons')['items']; $id = $s('id', 11); $err = ''; $form = null;
    if ($act === 'sermon_do') {
        $do = $s('do', 12);
        $ok = lcc_store_change('sermons', function ($a) use ($do, $id) { $out = []; foreach ($a as $v) {
            if ($v['id'] !== $id) { $out[] = $v; continue; }
            if ($do === 'delete') { mg_drop($v, array_filter($a, function ($z) use ($id) { return $z['id'] !== $id; }), ['thumb']); continue; }
            $v['status'] = $do === 'publish' ? 'published' : 'draft'; $v['updated'] = lcc_now()->format('c'); $v['updated_by'] = mg_who(); $out[] = $v; } return $out; });
        mg_tell($ok ? ['publish' => 'Published. It is on the website now.', 'unpublish' => 'Taken off the website and kept as a draft.', 'delete' => 'Deleted from the website. The video itself is still on YouTube.'][$do] ?? 'Saved.' : 'Could not save.', $ok); mg_go('manage=sermons');
    }
    if ($act === 'sermon_save') {
        $was = $s('was', 11); $old = $was !== '' ? mg_find($items, $was) : null; $do = $s('do', 12); $yt = lcc_youtube_id($s('yt', 300)); $v = $old ?? ['thumb' => ''];
        $v['id'] = $yt; foreach (['title' => 160, 'speaker' => 80, 'date' => 10, 'description' => 400, 'series' => 80] as $k => $m) { $v[$k] = $s($k, $m); }
        $v['full_title'] = $v['title']; $v['category'] = $s('category', 12); $v['minutes'] = max(0, min(900, (int)$s('minutes', 3))); $v['order'] = max(0, min(99, (int)$s('order', 2))); $v['moment'] = max(0, min(3, (int)$s('moment', 1))); $v['featured'] = !empty($_POST['featured']);
        $v['status'] = $do === 'publish' ? 'published' : ($do === 'draft' || !$old ? 'draft' : $old['status']);
        if ($yt === '') { $err = 'That is not a YouTube video link.'; $v['yt'] = $s('yt', 300); } elseif ($v['title'] === '') { $err = 'Give it a title.'; } elseif (!isset(SERMON_CATS[$v['category']])) { $err = 'Choose a category.'; }
        elseif (!lcc_is_date($v['date'])) { $err = 'Give the date it was preached or streamed.'; } elseif ($yt !== $was && ($dup = mg_find($items, $yt))) { $err = 'This video is already in the library as “' . $dup['title'] . '”.'; }
        if ($err === '') { if (!empty($_POST['no_thumb'])) { $v['thumb'] = ''; } [$p, $w] = lcc_picture($_FILES['thumb'] ?? null, 'sermon'); if ($w !== '') { $err = $w; } elseif ($p !== '') { $v['thumb'] = $p; } }
        if ($err === '') {
            $now = lcc_now()->format('c'); $v['published'] = mg_day($v['date']); $v['updated'] = $now; $v['updated_by'] = mg_who(); if (!$old) { $v['created'] = $now; $v['created_by'] = mg_who(); }
            $ok = lcc_store_change('sermons', function ($a) use ($v, $was) { $a = array_values(array_filter($a, function ($x) use ($v, $was) { return $x['id'] !== $v['id'] && $x['id'] !== $was; })); if ($v['featured'] && $v['status'] === 'published') { foreach ($a as $k => $x) { $a[$k]['featured'] = false; } } $a[] = $v; return lcc_sermon_sort($a); });
            mg_tell(!$ok ? 'Could not save. Check that the private folder can be written to.' : ($v['status'] === 'published' ? 'Published. It is in the library under ' . SERMON_CATS[$v['category']] . ' now.' : 'Saved as a draft. It is not on the website.'), $ok); mg_go('manage=sermons' . ($do === 'preview' ? '&preview=' : '&saved=') . rawurlencode($yt));
        }
        $v['status'] = $old['status'] ?? 'draft'; $v['was'] = $was; $form = $v;
    }
    if (isset($_GET['preview'])) { $x = mg_find($items, (string)$_GET['preview']); if ($x) { mg_page('Preview: ' . $x['title'], 'sermons', preview_frames('../sermons.html?sermon-preview=' . rawurlencode($x['id']), 'manage=sermons&edit=' . rawurlencode($x['id']), mg_hid('sermon_do', $x['id']), $x['status'] === 'published')); } }
    if ($form === null && isset($_GET['edit'])) { $form = mg_find($items, (string)$_GET['edit']); if ($form) { $form['was'] = $form['id']; } }
    if ($form === null && isset($_GET['new'])) { $form = ['date' => lcc_now()->format('Y-m-d'), 'category' => 'service', 'was' => '']; }
    if ($form !== null) { mg_page($form['was'] === '' ? 'Add a sermon' : 'Edit: ' . $form['title'], 'sermons', sermon_form($form, $err, array_values(array_unique(array_filter(array_column($items, 'speaker')))))); }

    $L = lcc_sermon_sort($items); $pub = count(array_filter($L, function ($v) { return $v['status'] === 'published'; })); $ago = lcc_now()->modify('-30 days')->format('c');
    $new = count(array_filter($L, function ($v) use ($ago) { return ($v['created'] ?? '') >= $ago; })); $pick = (string)($_GET['show'] ?? ''); ob_start(); ?>
<div class="top"><p class="lead">Every message on the Sermons page. Paste a YouTube link, check the title, publish.</p><a class="btn" href="?manage=sermons&amp;new=1">Add a sermon</a></div>
<?= mg_tiles('sermons', ['' => ['Total', count($L)], 'published' => ['Published', $pub], 'draft' => ['Drafts', count($L) - $pub], 'new' => ['Added in 30 days', $new]], $pick) ?>
<label class="find">Find a sermon<input type="search" data-find autocomplete="off"></label>
<table class="list"><caption class="sr">Sermons, newest first</caption><thead><tr><th>Picture</th><th>Title</th><th>Category</th><th>Date</th><th>Status</th><th>Actions</th></tr></thead><tbody>
<?php foreach ($L as $v): if (($pick === 'new' && ($v['created'] ?? '') < $ago) || (in_array($pick, ['published', 'draft'], true) && $v['status'] !== $pick)) { continue; } $e = rawurlencode($v['id']); ?>
<tr data-find-in="<?= lcc_e(function_exists('mb_strtolower') ? mb_strtolower($v['title'] . ' ' . $v['speaker']) : strtolower($v['title'] . ' ' . $v['speaker'])) ?>"><td data-l="Picture"><img src="<?= !empty($v['thumb']) ? '../' . lcc_e(mg_small($v['thumb'])) : 'https://i.ytimg.com/vi/' . lcc_e($v['id']) . '/mqdefault.jpg' ?>" alt="" width="112" height="63" loading="lazy"></td>
<td data-l="Title"><a href="?manage=sermons&amp;edit=<?= $e ?>"><b><?= lcc_e($v['title']) ?></b></a><small><?= lcc_e($v['speaker']) ?><?= !empty($v['featured']) ? ($v['speaker'] ? '. ' : '') . '<strong>Featured</strong>' : '' ?></small></td><td data-l="Category"><?= lcc_e(SERMON_CATS[$v['category']] ?? '') ?></td><td data-l="Date"><?= lcc_e(mg_day($v['date'])) ?></td><td data-l="Status"><span class="st s-<?= lcc_e($v['status']) ?>"><?= ucfirst(lcc_e($v['status'])) ?></span></td>
<td data-l="Actions"><div class="acts"><a href="?manage=sermons&amp;edit=<?= $e ?>">Edit</a><a href="?manage=sermons&amp;preview=<?= $e ?>">Preview</a><form method="post"><?= mg_hid('sermon_do', $v['id']) ?><button class="link" name="do" value="<?= $v['status'] === 'published' ? 'unpublish">Unpublish' : 'publish">Publish' ?></button></form><?= mg_del('sermon_do', $v['id'], $v['title']) ?></div></td></tr>
<?php endforeach; ?></tbody></table><p class="none" data-empty hidden>Nothing here.</p>
<?php mg_page('Sermon Manager', 'sermons', (string)ob_get_clean());
}

function sermon_form(array $v, string $err, array $speakers): string {
    $e = function (string $k) use ($v): string { return lcc_e((string)($v[$k] ?? '')); }; $id = lcc_youtube_id((string)($v['id'] ?? '')); $live = ($v['status'] ?? '') === 'published' && $v['was'] !== '';
    ob_start(); ?>
<?= $err !== '' ? '<p class="say bad" role="alert">Not saved. ' . lcc_e($err) . '</p>' : '' ?>
<form method="post" enctype="multipart/form-data" class="edit" data-sermon><?= mg_hid('sermon_save') ?><input type="hidden" name="was" value="<?= $e('was') ?>"><div class="cols"><div>
<fieldset><legend>The sermon</legend><label>YouTube link<input name="yt" required inputmode="url" autocomplete="off" placeholder="https://www.youtube.com/watch?v=…" value="<?= $id !== '' ? 'https://www.youtube.com/watch?v=' . $id : $e('yt') ?>"></label><p class="msg" role="status" data-yt-say></p>
<label>Title<input name="title" maxlength="160" required value="<?= $e('title') ?>"></label><label>Speaker<input name="speaker" maxlength="80" list="speakers" value="<?= $e('speaker') ?>"></label><datalist id="speakers"><?php foreach ($speakers as $p): ?><option value="<?= lcc_e($p) ?>"><?php endforeach; ?></datalist>
<div class="two"><label>Category<select name="category"><?= mg_opts(SERMON_CATS, (string)($v['category'] ?? 'service')) ?></select></label><label>Date<input name="date" type="date" required value="<?= $e('date') ?>"></label></div>
<label class="tick"><input type="checkbox" name="featured" value="1"<?= !empty($v['featured']) ? ' checked' : '' ?>> Make this the featured message at the top of the Sermons page</label></fieldset>
<details class="more"<?= $e('description') . $e('series') . $e('thumb') !== '' ? ' open' : '' ?>><summary>More details, all optional</summary><fieldset><legend>More details</legend><label>One or two sentences<textarea name="description" maxlength="400" rows="3"><?= $e('description') ?></textarea></label><div class="two"><label>Series<input name="series" maxlength="80" value="<?= $e('series') ?>"></label><label>Length in minutes<input name="minutes" type="number" min="0" max="900" value="<?= (int)($v['minutes'] ?? 0) ?>"></label></div>
<label>Order within the same day (higher comes first)<input name="order" type="number" min="0" max="99" value="<?= (int)($v['order'] ?? 0) ?>"></label><label>Picture at the top of the page and in the Sundays row<select name="moment"><?= mg_opts(['0' => 'The YouTube picture', '1' => 'A moment early in the video', '2' => 'A moment in the middle', '3' => 'A moment near the end'], (string)($v['moment'] ?? 0)) ?></select></label><div class="pic" data-pic="thumb"><b>Your own picture</b><small>Replaces the YouTube one. About 1280 by 720.</small><div class="shot"><?= $e('thumb') !== '' ? '<img src="../' . lcc_e(mg_small($v['thumb'])) . '" alt="Current picture">' : '<span>Using the YouTube picture</span>' ?></div><label class="file">Choose a picture<input type="file" name="thumb" accept="image/jpeg,image/png,image/webp"></label><?= $e('thumb') !== '' ? '<label class="tick"><input type="checkbox" name="no_thumb" value="1"> Remove it</label>' : '' ?><p class="msg" role="status"></p></div></fieldset></details>
</div><div class="side"><fieldset><legend>Video</legend><div class="shot wide" data-yt-shot data-id="<?= lcc_e($id) ?>"><?= $id !== '' ? '<img src="https://i.ytimg.com/vi/' . $id . '/mqdefault.jpg" alt="YouTube picture">' : '<span>Paste a link to see the video</span>' ?></div><button type="button" class="alt" data-yt-play<?= $id === '' ? ' hidden' : '' ?>>Play it here to check</button></fieldset>
<fieldset><legend>Publishing</legend><?php if ($live): ?><button name="do" value="save">Save changes</button><button class="alt" name="do" value="preview">Save and preview</button><button class="alt" name="do" value="draft">Take off the website</button><?php else: ?><button name="do" value="publish">Publish sermon</button><button class="alt" name="do" value="draft">Save as draft</button><button class="alt" name="do" value="preview">Save draft and preview</button><?php endif; ?></fieldset>
<?php if ($v['was'] !== '' && !empty($v['updated'])): ?><p class="hint">Changed <?= lcc_e(mg_time((string)$v['updated'])) ?><?= !empty($v['updated_by']) ? ' by ' . $e('updated_by') : '' ?>.</p><?php endif; ?></div></div></form>
<?php return (string)ob_get_clean();
}

// ---------------------------------------------------------------- shared page
function mg_tiles(string $view, array $t, string $pick): string { $h = '<nav class="tiles" aria-label="Show">'; foreach ($t as $k => $x) { $h .= '<a href="?manage=' . $view . ($k !== '' ? '&amp;show=' . $k : '') . '"' . ((string)$k === $pick ? ' aria-current="true"' : '') . '><b>' . (int)$x[1] . '</b>' . $x[0] . '</a>'; } return $h . '</nav>'; }

function mg_page(string $title, string $view, string $body): void {
    $list = $title === 'Event Banner Manager' || $title === 'Sermon Manager'; if ($list) { $title = $view === 'banners' ? 'Events & Announcements' : 'Sermons & Videos'; }
    mc_page($title, $view === 'banners' ? 'events' : 'sermons', ($view === 'banners' && $list ? mc_events_tabs('events') : '') . '<div class="mg">' . $body . '</div>', ['js' => ['assets/js/manage.js']] + ($list ? [] : ['up' => ['manage=' . $view, $view === 'banners' ? 'All events' : 'All sermons']]));
}
