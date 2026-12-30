<?php
declare(strict_types=1);
// From the decisions kept in the database to the files visitors read: pages, data/content.json and the sitemap.

const MC_LOCKED = ['index', '404', 'privacy', 'contact']; // pages that must always exist
const MC_FOOT = '_footer';

function mc_base_html(string $slug): string { $f = MC_BASE . '/' . $slug . '.html'; return preg_match('~^[a-z0-9-]+$~', $slug) && is_file($f) ? (string)file_get_contents($f) : ''; }
function mc_base_content(): array { static $c = null; return $c ?? ($c = (array)json_decode((string)@file_get_contents(MC_BASE . '/content.json'), true)); }
function mc_base_slugs(): array { static $s = null; if ($s === null) { $s = []; foreach (glob(MC_BASE . '/*.html') ?: [] as $f) { if (filesize($f) > 2000) { $s[] = basename($f, '.html'); } } } return $s; }
function mc_page_row(string $slug): array { $r = mc_one('SELECT * FROM pages WHERE slug=?', [$slug]) ?? ['slug' => $slug, 'own' => 0, 'kind' => '', 'title' => '', 'status' => 'published', 'draft' => null, 'live' => null, 'updated' => null, 'by' => null, 'published' => null]; $r['draft'] = $r['draft'] === null ? null : (array)json_decode($r['draft'], true); $r['live'] = (array)json_decode($r['live'] ?? '[]', true); return $r; }
function mc_page_exists(string $slug): bool { return in_array($slug, mc_base_slugs(), true) || $slug === MC_FOOT || (bool)mc_one('SELECT 1 FROM pages WHERE slug=? AND own=1', [$slug]); }
/** Every page, with the name staff know it by. */
function mc_pages(): array {
    $rows = []; foreach (mc_all('SELECT slug,own,kind,title,status,draft IS NOT NULL d,updated,by,published FROM pages') as $r) { $rows[$r['slug']] = $r; } $out = [];
    foreach (array_unique(array_merge(array_diff(mc_base_slugs(), ['daily-devotion']), array_keys(array_filter($rows, function ($r) { return (int)$r['own'] === 1; })))) as $s) {
        $r = $rows[$s] ?? ['own' => 0, 'kind' => '', 'title' => '', 'status' => 'published', 'd' => 0, 'updated' => null, 'by' => null, 'published' => null];
        $out[$s] = ['slug' => $s, 'title' => $r['title'] !== '' ? $r['title'] : mc_page_name($s), 'own' => (int)$r['own'], 'kind' => $r['kind'] ?: mc_page_kind($s), 'status' => $r['status'], 'changed' => (int)$r['d'], 'updated' => $r['updated'], 'by' => $r['by']];
    }
    uasort($out, function ($a, $b) { $o = array_flip(['main', 'ministry', 'department', 'outreach', 'prayer', 'event', 'other']); return [$o[$a['kind']] ?? 9, $a['slug'] === 'index' ? '' : $a['title']] <=> [$o[$b['kind']] ?? 9, $b['slug'] === 'index' ? '' : $b['title']]; }); return $out;
}
const MC_KINDS = ['main' => 'Main pages', 'ministry' => 'Ministries', 'department' => 'Departments', 'outreach' => 'Community outreach', 'prayer' => 'Prayer', 'event' => 'Events', 'other' => 'Other pages'];
function mc_page_kind(string $s): string {
    if (strpos($s, 'department') === 0) { return 'department'; } if (strpos($s, 'prayer-') === 0) { return 'prayer'; } if (strpos($s, 'event-') === 0 || $s === 'conference') { return 'event'; }
    if (in_array($s, ['ministries', 'youth-ablaze', 'kingdom-kids', 'momentum', 'rites-of-passage', 'home-churches'], true)) { return 'ministry'; } if (in_array($s, ['community-outreach', 'care-ministry', 'child-of-destiny', 'tabitha-cornelius-store', 'rehabilitation-programme', 'we-care'], true)) { return 'outreach'; }
    return in_array($s, ['index', 'about', 'leadership', 'services', 'sermons', 'events', 'give', 'contact', 'visit', 'testimonies', 'news', 'loop'], true) ? 'main' : 'other';
}
function mc_page_name(string $s): string {
    $n = ['index' => 'Homepage', 'loop' => 'The Loop', 'visit' => 'Plan your visit', 'services' => 'Service times', 'testimonies' => 'Prayers & testimonies', 'news' => 'News & gallery', 'give' => 'Give', 'we-care' => 'We-Care', '404' => 'Page not found', 'truth-tv' => 'Truth TV', 'kings-crest-academy' => 'King’s Crest Academy', 'tabitha-cornelius-store' => 'Tabitha and Cornelius Store', 'child-of-destiny' => 'Child of Destiny', 'privacy' => 'Privacy notice', 'watch' => 'Watch', 'conference' => 'Cutting Edge Conference', 'rites-of-passage' => 'Rites of Passage', 'books-and-publications' => 'Books and publications', 'department-one-accord' => 'One Accord', 'department-protocols' => 'Protocol', 'departments' => 'All departments', 'ministries' => 'All ministries', 'prayer-fallow-ground' => 'Breaking the Fallow Ground', 'prayer-ruach-elohim' => 'Ruach Elohim', 'prayer-kesha' => 'All Night Prayer Kesha'];
    return $n[$s] ?? ucfirst(str_replace('-', ' ', (string)preg_replace('~^(department|event)-~', '', $s)));
}

// ---------------------------------------------------------------- facts: one value, every place it appears
/** key => [label, value on the built pages, only these pages (or all), kind of check, group] */
function mc_fact_list(): array {
    $c = mc_base_content(); $g = $c['giving'] ?? []; $d = $c['giving_child_of_destiny'] ?? []; $p = $c['giving_partner'] ?? []; $t = $c['contact'] ?? []; $s = $c['social'] ?? [];
    return [
        'phone' => ['Church phone number', $t['phone'] ?? '', [], 'phone', 'contact'], 'email' => ['Church email', $t['email'] ?? '', [], 'email', 'contact'], 'street' => ['Street and area', $t['street'] ?? '', [], 'text', 'contact'], 'postal' => ['Postal address', $t['postal'] ?? '', [], 'text', 'contact'],
        'youtube' => ['YouTube channel', $s['youtube'] ?? '', [], 'url', 'contact'], 'facebook' => ['Facebook page', $s['facebook'] ?? '', [], 'url', 'contact'], 'instagram' => ['Instagram page', $s['instagram'] ?? '', [], 'url', 'contact'],
        's1a' => ['First Service starts', '7:30 am', [], 'time', 'times'], 's1b' => ['First Service ends', '9:00 am', [], 'time', 'times'], 's2a' => ['Second Service starts', '10:00 am', [], 'time', 'times'], 's2b' => ['Second Service ends', '12:00 noon', [], 'time', 'times'], 's3a' => ['Youth Ablaze starts', '1:00 pm', [], 'time', 'times'], 's3b' => ['Youth Ablaze ends', '2:30 pm', [], 'time', 'times'],
        'g_paybill' => ['M-Pesa PayBill number', $g['mpesa_paybill'] ?? '', ['give'], 'number', 'giving'], 'g_account' => ['Account name', $g['mpesa_account'] ?? '', ['give'], 'text', 'giving'], 'g_paybill2' => ['Second PayBill number', $g['second_paybill'] ?? '', ['give'], 'number', 'giving'], 'g_account2' => ['Second account number', $g['second_account'] ?? '', ['give'], 'text', 'giving'], 'g_cheque' => ['Cheques are written to', $g['cheque'] ?? '', ['give'], 'text', 'giving'],
        'd_paybill' => ['M-Pesa PayBill number', $d['mpesa_paybill'] ?? '', ['child-of-destiny'], 'number', 'destiny'], 'd_account' => ['Account number', $d['mpesa_account'] ?? '', ['child-of-destiny'], 'number', 'destiny'], 'd_kcb' => ['KCB App code', $d['kcb_app'] ?? '', ['child-of-destiny'], 'ussd', 'destiny'], 'd_vooma' => ['VOOMA App code', $d['vooma_app'] ?? '', ['child-of-destiny'], 'ussd', 'destiny'],
        'p_paybill' => ['Paybill number', $p['mpesa_paybill'] ?? '', ['truth-tv'], 'number', 'partner'], 'p_account' => ['Account number', $p['mpesa_account'] ?? '', ['truth-tv'], 'text', 'partner'],
    ];
}
function mc_fact(string $k): string { $v = mc_kv('facts', []); return (string)($v[$k] ?? (mc_fact_list()[$k][1] ?? '')); }
function mc_intl(string $phone): string { return '254' . substr((string)preg_replace('/\D/', '', $phone), -9); }
function mc_facts_apply(string $h, string $slug, bool $json = false): string {
    $set = mc_kv('facts', []); if (!$set) { return $h; } $map = []; $times = [];
    foreach (mc_fact_list() as $k => $f) {
        if (!isset($set[$k]) || $set[$k] === $f[1] || $f[1] === '' || ($f[2] && !in_array($slug, $f[2], true))) { continue; } $v = $set[$k];
        if ($f[3] === 'phone') { $map[mc_intl($f[1])] = mc_intl($v); $map[$f[1]] = $v; $map[str_replace(' ', '', $f[1])] = str_replace(' ', '', $v); }
        elseif ($f[3] === 'time') { $times[$k] = [$f[1], $v]; }
        elseif ($json) { $map[$f[1]] = $v; } else { $map[$f[1]] = $f[3] === 'url' ? $v : $v; $map[htmlspecialchars($f[1], ENT_QUOTES)] = htmlspecialchars($v, ENT_QUOTES); }
    }
    // own words typed in the editor are kept between \x03 and \x04: times are never changed there
    $parts = preg_split('~(\x03.*?\x04)~s', $h, -1, PREG_SPLIT_DELIM_CAPTURE); $out = '';
    foreach ($parts as $p) {
        if ($times && ($p === '' || $p[0] !== "\x03")) {
            $re = []; foreach ($times as [$a, $b]) { [$x, $u] = explode(' ', $a, 2); [$y, $w] = explode(' ', $b, 2); $re[$x] = [$u, $y, $w]; }
            $p = (string)preg_replace_callback('~(?<![\d:.])(' . implode('|', array_map('preg_quote', array_keys($re))) . ')(?!\d)((?:</b>|</span>)?\s*(?:<span>|<i>|<small>)?\s*)(am|pm|noon)?~u', function ($m) use ($re) { [$u, $y, $w] = $re[$m[1]]; $has = $m[3] ?? ''; if ($has !== '' && $has !== $u) { return $m[0]; } return $y . $m[2] . ($has === '' ? '' : $w); }, $p);
        }
        $out .= $map ? strtr($p, $map) : $p;
    }
    return $out;
}

// ---------------------------------------------------------------- pictures replaced everywhere
function mc_family(string $p): string { return (string)preg_replace('~(-\d{3,4}|-s|-l)?\.(webp|jpe?g|png)$~i', '', $p); }
function mc_swaps(): array { static $s = null; if ($s === null) { $s = []; foreach (mc_all('SELECT old,new FROM swaps') as $r) { $s[$r['old']] = $r['new']; } } return $s; }
function mc_swaps_apply(string $h): string {
    $s = mc_swaps(); if (!$s) { return $h; } $q = implode('|', array_map(function ($k) { return preg_quote($k, '~'); }, array_keys($s))); if (!preg_match('~(' . $q . ')(-\d{3,4}|-s|-l)?\.(webp|jpe?g|png)~i', $h)) { return $h; }
    $h = (string)preg_replace_callback('~<img\b(?:[^>"\']|"[^"]*"|\'[^\']*\')*>~i', function ($m) use ($s) { $n = $s[mc_family((string)mc_attr($m[0], 'src'))] ?? ''; if ($n === '') { return $m[0]; } $a = mc_one('SELECT alt FROM media WHERE path=?', [$n])['alt'] ?? ''; return mc_img_open($m[0], ['src' => $n] + ($a !== '' && mc_attr($m[0], 'alt') !== '' ? ['alt' => $a] : [])); }, $h);
    return (string)preg_replace_callback('~(' . $q . ')(-\d{3,4}|-s|-l)?\.(webp|jpe?g|png)~i', function ($m) use ($s) { return $s[$m[1]] ?? $m[0]; }, $h);
}

// ---------------------------------------------------------------- added sections
/** type => [name, what it is for, fields: key => [label, kind, options]] */
function mc_block_types(): array {
    $look = ['look', ['light' => 'Light', 'blue' => 'Church blue', 'navy' => 'Deep navy', 'red' => 'Church red']]; $btn = ['btn' => ['Words on the button', 'line'], 'href' => ['The button goes to', 'link']];
    return [
        'opening' => ['Page opening', 'The first thing people see on a new page.', ['title' => ['Heading', 'line'], 'text' => ['Introduction', 'text'], 'src' => ['Photograph', 'photo'], 'alt' => ['What the photograph shows', 'line']] + $btn],
        'text-image' => ['Image and text', 'A photograph beside a few paragraphs.', ['title' => ['Heading', 'line'], 'text' => ['Words', 'text'], 'src' => ['Photograph', 'photo'], 'alt' => ['What the photograph shows', 'line'], 'side' => ['Photograph sits', 'choice', ['right' => 'On the right', 'left' => 'On the left']], 'look' => ['Background', 'choice', $look[1]]] + $btn],
        'gallery' => ['Image gallery', 'Three to twelve photographs with captions.', ['title' => ['Heading', 'line'], 'text' => ['A line of introduction', 'text'], 'photos' => ['Photographs', 'photos'], 'look' => ['Background', 'choice', $look[1]]]],
        'event' => ['Featured event', 'An event from Events, always up to date.', ['title' => ['Heading above it', 'line'], 'event' => ['Which event', 'event'], 'look' => ['Background', 'choice', $look[1]]]],
        'video' => ['Video or sermon', 'A YouTube video that plays on the page.', ['title' => ['Heading', 'line'], 'text' => ['Words', 'text'], 'video' => ['YouTube link', 'video'], 'look' => ['Background', 'choice', $look[1]]] + $btn],
        'ministry' => ['Ministry introduction', 'A ministry, who leads it and when it meets.', ['title' => ['Name of the ministry', 'line'], 'text' => ['What it is for', 'text'], 'leader' => ['Leader', 'line'], 'when' => ['When it meets', 'line'], 'who' => ['Who it is for', 'line'], 'src' => ['Photograph', 'photo'], 'alt' => ['What the photograph shows', 'line'], 'look' => ['Background', 'choice', $look[1]]] + $btn],
        'announcement' => ['Announcement', 'Something people need to know now.', ['title' => ['Heading', 'line'], 'text' => ['Message', 'text'], 'src' => ['Picture', 'photo'], 'alt' => ['What the picture shows', 'line'], 'look' => ['Background', 'choice', $look[1]]] + $btn],
        'action' => ['Call to action', 'One short sentence and one button.', ['title' => ['The sentence', 'line'], 'text' => ['A few more words', 'text'], 'look' => ['Background', 'choice', $look[1]]] + $btn],
        'testimony' => ['Testimony', 'A published testimony, in the person’s own words.', ['title' => ['Heading', 'line'], 'testimony' => ['Which testimony', 'testimony'], 'look' => ['Background', 'choice', $look[1]]]],
        'contact' => ['Contact information', 'How to reach a person or a team.', ['title' => ['Heading', 'line'], 'text' => ['Words', 'text'], 'leader' => ['Name', 'line'], 'phone' => ['Phone', 'line'], 'email' => ['Email', 'line'], 'when' => ['Good times to reach them', 'line'], 'look' => ['Background', 'choice', $look[1]]]],
        'custom' => ['Custom content', 'A heading, paragraphs and lists.', ['title' => ['Heading', 'line'], 'text' => ['Words', 'text'], 'look' => ['Background', 'choice', $look[1]]] + $btn],
    ];
}
/** Plain writing to paragraphs. A line that starts with "- " becomes a list line. */
function mc_prose(string $t): string {
    $o = ''; foreach (preg_split('~\n\s*\n~', trim(str_replace("\r", '', $t))) ?: [] as $p) { $p = trim($p); if ($p === '') { continue; } $L = explode("\n", $p); $li = array_filter($L, function ($x) { return preg_match('~^\s*[-•]\s+~u', $x); });
        if (count($li) === count($L)) { $o .= '<ul>' . implode('', array_map(function ($x) { return '<li>' . lcc_e(trim((string)preg_replace('~^\s*[-•]\s+~u', '', $x))) . '</li>'; }, $L)) . '</ul>'; } else { $o .= '<p>' . implode('<br>', array_map('lcc_e', $L)) . '</p>'; } }
    return $o;
}
function mc_pic(string $p, string $alt, string $sizes): string { $i = mc_image_info($p); return $i ? '<img src="' . lcc_e($p) . '"' . ($i['srcset'] ? ' srcset="' . lcc_e($i['srcset']) . '" sizes="' . $sizes . '"' : '') . ' alt="' . lcc_e($alt) . '" width="' . $i['w'] . '" height="' . $i['h'] . '" loading="lazy" decoding="async">' : ''; }
function mc_when_words(array $b): string { $a = lcc_when($b['start'] ?? ''); if (!$a) { return ''; } $z = lcc_when(($b['end'] ?? '') ?: $b['start']); $d = $z && $z != $a ? ($a->format('mY') === $z->format('mY') ? $a->format('j') : $a->format('j F')) . '–' . $z->format('j F Y') : $a->format('l j F Y'); $t = function (string $x) { $h = lcc_when('2026-01-01 ' . $x); return $h ? $h->format('g:i a') : ''; }; return $d . (($b['start_time'] ?? '') !== '' ? ', ' . $t($b['start_time']) . (($b['end_time'] ?? '') !== '' ? ' to ' . $t($b['end_time']) : '') : ''); }
function mc_block(string $k, array $b, bool $mark): string {
    $g = function (string $x) use ($b): string { return is_string($b[$x] ?? null) ? trim($b[$x]) : ''; }; $T = $g('type'); $h2 = $g('title') !== '' ? '<h2>' . lcc_e($g('title')) . '</h2>' : ''; $body = mc_prose($g('text')); $look = in_array($g('look'), ['light', 'blue', 'navy', 'red'], true) ? $g('look') : 'light';
    $btn = $g('btn') !== '' && mc_href_ok($g('href')) ? '<p class="mcb-a"><a class="btn ' . ($look === 'red' ? 'btn-ghost-light' : 'btn-clay') . '" href="' . lcc_e($g('href')) . '"' . (preg_match('~^https?://~', $g('href')) ? ' rel="noopener" target="_blank"' : '') . '>' . lcc_e($g('btn')) . '</a></p>' : '';
    $pic = $g('src') !== '' ? mc_pic($g('src'), $g('alt'), '(max-width:760px) 100vw, 50vw') : ''; $in = ''; $cls = '';
    $facts = function (array $f): string { $o = ''; foreach ($f as $l => $v) { if ($v !== '') { $o .= '<div><dt>' . $l . '</dt><dd>' . $v . '</dd></div>'; } } return $o !== '' ? '<dl class="mcb-f">' . $o . '</dl>' : ''; };
    if ($T === 'opening') { $in = '<div class="mcb-w"><h1>' . lcc_e($g('title')) . '</h1>' . $body . $btn . '</div>' . ($pic ? '<figure>' . str_replace(' loading="lazy"', '', $pic) . '</figure>' : ''); $cls = $pic ? ' has-pic' : ''; }
    elseif ($T === 'gallery') { $n = ''; foreach (array_slice((array)($b['photos'] ?? []), 0, 12) as $p) { $i = mc_pic((string)($p['src'] ?? ''), (string)($p['alt'] ?? ''), '(max-width:760px) 50vw, 33vw'); if ($i) { $n .= '<figure>' . $i . (trim((string)($p['cap'] ?? '')) !== '' ? '<figcaption>' . lcc_e($p['cap']) . '</figcaption>' : '') . '</figure>'; } } $in = '<div class="mcb-w">' . $h2 . $body . '</div><div class="mcb-g">' . $n . '</div>'; if ($n === '' && !$mark) { return ''; } }
    elseif ($T === 'event') { $e = null; foreach (lcc_store('banners')['items'] as $x) { if ($x['id'] === $g('event')) { $e = $x; } } if (!$e || lcc_banner_state($e) !== 'published') { if (!$mark) { return ''; } $in = '<div class="mcb-w">' . $h2 . '<p>Choose an event that is published. A past event leaves this section by itself.</p></div>'; } else { $p = ($e['poster'] ?? '') ?: ($e['desktop'] ?? ''); $to = mc_event_link($e); $in = '<div class="mcb-w">' . $h2 . '<h3>' . lcc_e($e['title']) . '</h3><p class="mcb-d">' . lcc_e(mc_when_words($e)) . '</p>' . (($e['theme'] ?? '') !== '' ? '<p>' . lcc_e($e['theme']) . '</p>' : '') . '<p>' . lcc_e($e['venue'] ?? '') . '</p><p class="mcb-a">' . (($e['register_url'] ?? '') !== '' ? '<a class="btn btn-clay" href="' . lcc_e($e['register_url']) . '" rel="noopener" target="_blank">' . lcc_e($e['cta_label'] ?: 'Register now') . '</a>' : '') . ($to !== '' ? '<a class="btn" href="' . lcc_e($to) . '">Learn more</a>' : '') . '</p></div>' . ($p !== '' ? '<figure>' . mc_pic($p, $e['alt'] ?? '', '(max-width:760px) 100vw, 50vw') . '</figure>' : ''); $cls = $p !== '' ? ' has-pic' : ''; } }
    elseif ($T === 'video') { $v = lcc_youtube_id($g('video')); $in = '<div class="mcb-w">' . $h2 . $body . $btn . '</div>' . ($v !== '' ? '<figure class="video"><div class="frame"><img src="https://i.ytimg.com/vi/' . $v . '/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><button class="play" type="button" data-yt="' . $v . '" aria-label="Play video: ' . lcc_e($g('title') ?: 'LCC video') . '"></button></div></figure>' : ''); $cls = ' has-pic'; }
    elseif ($T === 'testimony') { $t = mc_rec('testimony', $g('testimony')); if (!$t || $t['status'] !== 'published') { if (!$mark) { return ''; } $in = '<div class="mcb-w">' . $h2 . '<p>Choose a published testimony. A testimony that is taken down leaves this section by itself.</p></div>'; } else { $in = '<div class="mcb-w">' . $h2 . '<blockquote>' . mc_prose(mc_short((string)$t['story'], 420)) . '</blockquote><p class="mcb-by">' . lcc_e(!empty($t['anonymous']) || ($t['name'] ?? '') === '' ? 'Anonymous' : $t['name']) . '</p><p class="mcb-a"><a class="btn" href="testimonies.html#story-' . lcc_e($t['id']) . '">Read the whole story</a></p></div>'; } }
    elseif ($T === 'contact') { $ph = preg_replace('/[^\d+]/', '', $g('phone')); $in = '<div class="mcb-w">' . $h2 . $body . '</div>' . $facts(['Name' => lcc_e($g('leader')), 'Phone' => $ph ? '<a href="tel:' . lcc_e($ph) . '">' . lcc_e($g('phone')) . '</a>' : '', 'Email' => filter_var($g('email'), FILTER_VALIDATE_EMAIL) ? '<a href="mailto:' . lcc_e($g('email')) . '">' . lcc_e($g('email')) . '</a>' : '', 'Good times' => lcc_e($g('when'))]); $cls = ' has-pic'; }
    else { $more = $T === 'ministry' ? $facts(['Leader' => lcc_e($g('leader')), 'Meets' => lcc_e($g('when')), 'For' => lcc_e($g('who'))]) : ''; $in = '<div class="mcb-w">' . $h2 . $body . $more . $btn . '</div>' . ($pic ? '<figure>' . $pic . '</figure>' : ''); $cls = $pic ? ' has-pic' . ($g('side') === 'left' ? ' is-left' : '') : ''; }
    return "\x03" . '<section class="mcb mcb-' . preg_replace('~[^a-z-]~', '', $T) . ' is-' . $look . $cls . '" id="' . lcc_e($k) . '"' . ($mark ? ' data-mcs="' . lcc_e($k) . '"' . (!empty($b['hide']) ? ' data-mch="1"' : '') : '') . '>' . $in . '</section>' . "\x04";
}

// ---------------------------------------------------------------- forms
/** Every form on the website: id => [name, type, pages]. A question form has its own id on each page it serves. */
function mc_forms(): array {
    static $f = null; if ($f !== null) { return $f; } $f = []; $names = ['contact' => 'Write to us', 'prayer' => 'Prayer request', 'visit' => 'Plan your visit', 'testimony' => 'Share your testimony', 'department' => 'Department registration', 'outreach' => 'Offer to help', 'home' => 'Home churches', 'book' => 'Book enquiry', 'support' => 'Child of Destiny support', 'recovery' => 'Rehabilitation programme', 'store' => 'Gift for the Store'];
    foreach (mc_base_slugs() as $s) { $h = mc_base_html($s); if (!preg_match_all('~<form\b.*?</form>~s', $h, $m)) { continue; } foreach ($m[0] as $x) { if (!preg_match('~name="type" value="(\w+)"~', $x, $t)) { continue; } $id = $t[1] === 'ask' ? 'ask:' . $s : $t[1]; $f[$id]['name'] = $names[$t[1]] ?? 'Questions about ' . mc_page_name($s); $f[$id]['type'] = $t[1]; $f[$id]['pages'][] = $s; $f[$id]['html'] = $f[$id]['html'] ?? $x; } }
    return $f;
}
function mc_form_id(string $form, string $slug): string { return preg_match('~name="type" value="(\w+)"~', $form, $t) ? ($t[1] === 'ask' ? 'ask:' . $slug : $t[1]) : ''; }
/** The questions of a form as they stand on the page: [name, label, type, required, options, node]. */
function mc_form_fields(string $x): array {
    $out = []; $root = mc_parse($x); $go = function (McNode $n) use (&$go, &$out, $x) {
        foreach ($n->kids as $k) {
            $o = mc_open($x, $k); if (preg_match('~class="(?:sv-f|field|check)(?: [^"]*)?"~', $o)) {
                $in = mc_inner($x, $k); if (!preg_match('~<(input|select|textarea)\b(?:[^>"]|"[^"]*")*\bname=(?|"(\w+)"|(\w+))(?:[^>"]|"[^"]*")*>~', $in, $m)) { continue; } preg_match('~<label\b[^>]*>(.*?)</label>~s', $in, $l); $op = [];
                if ($m[1] === 'select') { preg_match_all('~<option value="([^"]+)"[^>]*>(.*?)</option>~', $in, $q, PREG_SET_ORDER); foreach ($q as $z) { $op[$z[1]] = mc_words($z[2]); } }
                $out[$m[2]] = ['name' => $m[2], 'label' => mc_words((string)preg_replace('~<(b class="rq"|small|span)[^>]*>.*?</(b|small|span)>~', '', $l[1] ?? '')), 'type' => $m[1] === 'input' ? (mc_attr($m[0], 'type') ?: 'text') : $m[1], 'req' => (bool)preg_match('~\srequired\b~', $m[0]), 'options' => $op, 'node' => $k]; continue;
            }
            $go($k);
        }
    }; $go($root); return $out;
}
const MC_FIXED_FIELDS = ['name', 'phone', 'reply', 'message', 'consent', 'department', 'area', 'wish', 'zone', 'contact_by', 'who', 'book', 'support', 'interest', 'kind', 'about', 'share']; // the office cannot work without these: they can be reworded, not removed
function mc_form_apply(string $x, string $id, array $set): string {
    $root = mc_parse($x); $F = mc_form_fields($x); $rq = strpos($x, 'class="sv-f') !== false; $form = $root->kids[0]; $edits = [];
    if (!empty($set['off'])) { return '<div class="mcf-off" role="note"><p><b>This form is closed for now.</b></p><p>Please call <a href="tel:+' . mc_intl(mc_fact_list()['phone'][1]) . '">' . lcc_e(mc_fact_list()['phone'][1]) . '</a>.</p></div>'; }
    $slots = array_values(array_filter($F, function ($f) { return $f['type'] !== 'checkbox'; })); $names = array_column($slots, 'name'); $ord = array_values(array_intersect($set['order'] ?? [], $names)); foreach ($names as $i => $n) { if (!in_array($n, $ord, true)) { array_splice($ord, $i, 0, [$n]); } }
    $html = function (array $f) use ($x, $set, $rq): string {
        $h = substr($x, $f['node']->s, $f['node']->e - $f['node']->s); $s = $set['fields'][$f['name']] ?? []; if (!$s) { return $h; }
        $req = isset($s['req']) ? (bool)$s['req'] : $f['req']; if (in_array($f['name'], MC_FIXED_FIELDS, true) && $f['req']) { $req = true; }
        $h = (string)preg_replace_callback('~(<label\b[^>]*>)(.*?)(</label>)~s', function ($m) use ($s, $f, $req, $rq) { $t = lcc_e(($s['label'] ?? '') !== '' ? $s['label'] : $f['label']); return $m[1] . $t . ($rq ? ($req ? ' <b class="rq">*</b>' : ' <small>optional</small>') : ($req ? '' : ' <span>(optional)</span>')) . $m[3]; }, $h, 1);
        $h = (string)preg_replace_callback('~<(input|select|textarea)\b(?:[^>"]|"[^"]*")*>~', function ($m) use ($req) { $o = (string)preg_replace('~\srequired(?=[\s>])~', '', $m[0]); return $req ? substr($o, 0, -1) . ' required>' : $o; }, $h, 1);
        if ($f['options'] && !empty($s['options'])) { $h = (string)preg_replace_callback('~(<select\b[^>]*>)(.*?)(</select>)~s', function ($m) use ($s, $f) { $o = preg_match('~<option value="">.*?</option>~', $m[2], $z) ? $z[0] : ''; foreach ($s['options'] as $k => $l) { if ($l !== '') { $o .= '<option value="' . lcc_e($k) . '">' . lcc_e($l) . '</option>'; } } return $m[1] . $o . $m[3]; }, $h, 1); }
        return $h;
    };
    $show = array_values(array_filter($ord, function ($n) use ($set) { return in_array($n, MC_FIXED_FIELDS, true) || empty($set['fields'][$n]['hide']); })); $extra = '';
    foreach ($set['extra'] ?? [] as $e) {
        $n = lcc_e($e['name']); $fid = 'mx-' . preg_replace('~\W~', '', $id) . '-' . $n; $r = !empty($e['req']); $lab = '<label for="' . $fid . '">' . lcc_e($e['label']) . ($rq ? ($r ? ' <b class="rq">*</b>' : ' <small>optional</small>') : ($r ? '' : ' <span>(optional)</span>')) . '</label>'; $a = ' id="' . $fid . '" name="' . $n . '"' . ($r ? ' required' : '') . ($rq ? ' aria-describedby="' . $fid . '-e"' : '');
        $c = $e['type'] === 'choice' ? "<select$a><option value=\"\">Choose one</option>" . implode('', array_map(function ($o) { return '<option value="' . lcc_e($o) . '">' . lcc_e($o) . '</option>'; }, $e['options'] ?? [])) . '</select>' : ($e['type'] === 'long' ? "<textarea$a maxlength=\"800\" rows=\"2\"></textarea>" : '<input type="' . (['date' => 'date', 'number' => 'number'][$e['type']] ?? 'text') . "\"$a maxlength=\"200\">");
        $extra .= '<div class="' . ($rq ? 'sv-f' : 'field') . '">' . $lab . $c . ($rq ? '<p class="sv-e" id="' . $fid . '-e"></p>' : '') . '</div>';
    }
    foreach ($slots as $i => $f) { $n = $show[$i] ?? null; $edits[] = [$f['node']->s, $f['node']->e, ($n === null ? '' : $html($F[$n])) . ($i === count($slots) - 1 ? $extra : '')]; }
    foreach ($F as $f) { if ($f['type'] === 'checkbox') { $edits[] = [$f['node']->s, $f['node']->e, $html($f)]; } }
    if (($set['button'] ?? '') !== '' && preg_match('~(<button\b[^>]*type="submit"[^>]*>(?:<span>)?)([^<]+)~', $x, $m, PREG_OFFSET_CAPTURE)) { $edits[] = [$m[2][1], $m[2][1] + strlen($m[2][0]), lcc_e($set['button'])]; }
    if (($set['intro'] ?? '') !== '' && preg_match('~<p class="(?:sv-note|cq-note)">(.*?)</p>~s', $x, $m, PREG_OFFSET_CAPTURE)) { $edits[] = [$m[1][1], $m[1][1] + strlen($m[1][0]), lcc_e($set['intro'])]; }
    usort($edits, function ($a, $b) { return $b[0] <=> $a[0]; }); foreach ($edits as [$s, $e, $t]) { $x = substr($x, 0, $s) . $t . substr($x, $e); }
    return substr($x, 0, $form->o) . '<input type="hidden" name="form" value="' . lcc_e($id) . '">' . substr($x, $form->o);
}
function mc_forms_apply(string $h, string $slug): string { $S = mc_kv('forms', []); if (!$S || strpos($h, '<form') === false) { return $h; } return (string)preg_replace_callback('~<form\b.*?</form>~s', function ($m) use ($S, $slug) { $id = mc_form_id($m[0], $slug); return $id !== '' && !empty($S[$id]) ? mc_form_apply($m[0], $id, $S[$id]) : $m[0]; }, $h); }

// ---------------------------------------------------------------- events, notices, new pages in the menus
function mc_event_page(array $e): bool { foreach (['programme', 'speakers', 'details'] as $k) { if (trim((string)($e[$k] ?? '')) !== '') { return true; } } return false; }
function mc_event_slug(array $e): string { return 'whats-on-' . $e['id']; }
function mc_event_link(array $e): string { return ($e['info_url'] ?? '') !== '' ? $e['info_url'] : (mc_event_page($e) ? mc_event_slug($e) . '.html' : ''); }
function mc_events_apply(string $h): string {
    if (!preg_match('~(<h3>Confirmed</h3><ul class="ex-rows">)(.*?)(</ul>)~s', $h, $m, PREG_OFFSET_CAPTURE)) { return $h; }
    $seed = []; foreach ((array)json_decode((string)@file_get_contents(LCC_ROOT . '/data/banners.json'), true) as $x) { $seed[$x['id']] = $x; } preg_match_all('~<li\b.*?</li>~s', $m[2][0], $li); $rows = []; $last = '0000';
    $arr = '<svg class="ex-arr" viewBox="0 0 60 24" aria-hidden="true"><path d="M0 12h57M45 1l12 11-12 11" fill="none" stroke="currentColor" stroke-width="3"/></svg>';
    $make = function (array $e) use ($arr): string { $to = mc_event_link($e) ?: ($e['register_url'] ?? ''); $in = '<b>' . lcc_e($e['title']) . '</b>'; $p = ($e['poster'] ?? '') ?: ($e['desktop'] ?? ''); if ($p !== '' && mc_image_info($p)) { $in .= '<img src="' . lcc_e(mg_small($p)) . '" alt="" width="110" height="70" loading="lazy" decoding="async">'; } $in .= $arr; $w = mc_when_words(['start_time' => '', 'end_time' => ''] + $e); $w = (string)preg_replace('~ (\d{4})$~', '<span class="ex-yr">, $1</span>', lcc_e((string)preg_replace('~^\w+day ~', '', $w))); return '<li data-until="' . lcc_banner_ends($e)->format('c') . '">' . ($to !== '' ? '<a href="' . lcc_e($to) . '"' . (preg_match('~^https?:~', $to) ? ' rel="noopener" target="_blank"' : '') . '>' : '<span>') . $in . '<small>' . $w . '</small>' . ($to !== '' ? '</a>' : '</span>') . '</li>'; };
    $S = lcc_store('banners')['items']; $by = array_column($S, null, 'id');
    foreach ($li[0] as $l) { $t = preg_match('~<b>(.*?)</b>~', $l, $b) ? html_entity_decode($b[1], ENT_QUOTES, 'UTF-8') : ''; $hit = null; foreach ($seed as $x) { if (strcasecmp($x['title'], $t) === 0 || (strpos($x['title'], 'Crossover') === 0 && strpos($t, 'Crossover') === 0)) { $hit = $x; } } if (!$hit) { $rows[] = [$last . '~', $l]; continue; } $now = $by[$hit['id']] ?? null; $last = $hit['start']; if (!$now || !in_array(lcc_banner_state($now), ['published', 'scheduled', 'expired'], true)) { continue; } $same = true; foreach (['title', 'start', 'end', 'info_url'] as $k) { $same = $same && ($now[$k] ?? '') === ($hit[$k] ?? ''); } $last = $now['start']; $rows[] = [$now['start'], $same ? $l : $make($now)]; }
    foreach ($S as $e) { if (!isset($seed[$e['id']]) && lcc_banner_state($e) === 'published') { $rows[] = [$e['start'], $make($e)]; } }
    usort($rows, function ($a, $b) { return $a[0] <=> $b[0]; }); return substr($h, 0, $m[2][1]) . implode('', array_column($rows, 1)) . substr($h, $m[3][1]);
}
function mc_notice_on(array $n): bool { $t = lcc_now(); $a = lcc_when($n['from'] ?? ''); $b = lcc_when($n['until'] ?? ''); return $n['status'] === 'published' && (!$a || $a <= $t) && (!$b || $b > $t); }
function mc_notice_state(array $n): string { if ($n['status'] !== 'published') { return 'draft'; } $t = lcc_now(); $b = lcc_when($n['until'] ?? ''); if ($b && $b <= $t) { return 'expired'; } $a = lcc_when($n['from'] ?? ''); return $a && $a > $t ? 'scheduled' : 'published'; }
const MC_PLACES = ['bar' => 'Line at the top of every page', 'index' => 'Homepage', 'events' => 'Events page', 'services' => 'Service times page', 'contact' => 'Contact page', 'ministries' => 'Ministries page', 'departments' => 'Departments page'];
function mc_bar(): ?array { foreach (mc_recs('notice') as $n) { if (($n['place'] ?? '') === 'bar' && mc_notice_on($n)) { return $n; } } return null; }
/** Announcements placed on a page become sections of it, after the opening. */
function mc_notice_doc(string $h, string $slug, array $doc): array {
    $new = []; foreach (mc_recs('notice') as $n) { if (($n['place'] ?? '') === $slug && mc_notice_on($n)) { $new['notice-' . $n['id']] = ['type' => 'announcement', 'title' => $n['title'], 'text' => ($n['text'] ?? '') !== '' ? $n['text'] : ($n['short'] ?? ''), 'src' => $n['src'] ?? '', 'alt' => $n['alt'] ?? '', 'btn' => ($n['link'] ?? '') !== '' ? (($n['btn'] ?? '') ?: 'Find out more') : '', 'href' => $n['link'] ?? '', 'look' => ($n['look'] ?? '') ?: 'blue']; } } if (!$new) { return $doc; }
    $main = mc_find(mc_parse($h), 'main'); if (!$main) { return $doc; } $keys = array_column(mc_sections($h, $main), 'key'); $o = mc_order($keys, $doc['order'] ?? [], $doc['blocks'] ?? []); array_splice($o, min(count($o), $slug === 'index' ? 2 : 1), 0, array_keys($new)); $doc['order'] = $o; $doc['blocks'] = ($doc['blocks'] ?? []) + $new; return $doc;
}
/** Pages made here: the published ones join the menu of their group and the page that lists it. */
function mc_new_pages(): array { return (array_map(function ($r) { $d = (array)json_decode($r['live'] ?? '[]', true); $o = []; foreach ($d['blocks'] ?? [] as $b) { if (($b['type'] ?? '') === 'opening') { $o = $b; break; } } return $r + ['line' => mc_short(trim((string)($o['text'] ?? '')), 90), 'src' => (string)($o['src'] ?? ''), 'alt' => (string)($o['alt'] ?? '')]; }, mc_all('SELECT slug,kind,title,live FROM pages WHERE own=1 AND status="published" ORDER BY title'))); }
function mc_menu_apply(string $h, string $slug): string {
    foreach (['ministry' => ['nv-ministries', 'ministries', 'More ministries'], 'department' => ['', 'departments', 'More departments'], 'outreach' => ['', 'community-outreach', 'More outreach']] as $kind => $x) {
        $mine = array_filter(mc_new_pages(), function ($p) use ($kind) { return $p['kind'] === $kind; }); if (!$mine) { continue; } $li = ''; $cards = '';
        foreach ($mine as $p) { $li .= '<li><a href="' . $p['slug'] . '.html"' . ($p['src'] !== '' ? ' data-pic="' . lcc_e($p['src']) . '" data-pos="50% 40%"' : '') . ($p['slug'] === $slug ? ' aria-current="page"' : '') . '>' . lcc_e($p['title']) . '<small>' . lcc_e($p['line']) . '</small></a></li>'; $cards .= '<li><a href="' . $p['slug'] . '.html">' . ($p['src'] !== '' ? mc_pic($p['src'], '', '(max-width:760px) 100vw, 33vw') : '') . '<b>' . lcc_e($p['title']) . '</b><span>' . lcc_e($p['line']) . '</span></a></li>'; }
        if ($kind === 'ministry') $h = (string)preg_replace_callback('~(<div class="nv-p" id="' . $x[0] . '".*?<ul class="nv-l[^"]*">.*?)(</ul>)~s', function ($m) use ($li) { return $m[1] . $li . $m[2]; }, $h, 1);
        if ($slug === $x[1]) { $h = str_replace('</main>', "\x03<section class=\"mcb mcb-more is-light\"><div class=\"mcb-w\"><h2>{$x[2]}</h2></div><ul class=\"mcb-c\">$cards</ul></section>\x04</main>", $h); }
    } return $h;
}
/** A page made here borrows the head, menu and footer of the privacy page. */
function mc_shell(string $slug, string $title, string $desc): string {
    $h = mc_base_html('privacy'); if ($h === '') { return ''; } $full = $title . ' | Life Celebration Centre (LCC) Nakuru'; $a = strpos($h, '<main'); $b = strpos($h, '</main>'); $h = substr($h, 0, $a) . '<main id="main" tabindex="-1">' . substr($h, $b); $h = str_replace('/privacy.html"', '/' . $slug . '.html"', $h);
    foreach (['~(<title>).*?(</title>)~s' => $full, '~(<meta property="og:title" content=")[^"]*(")~' => $full, '~(<meta name="description" content=")[^"]*(")~' => $desc, '~(<meta property="og:description" content=")[^"]*(")~' => $desc] as $re => $v) { $h = (string)preg_replace_callback($re, function ($m) use ($v) { return $m[1] . lcc_e($v) . $m[2]; }, $h, 1); } return $h;
}
function mc_closed(string $slug, string $title): string { $h = mc_shell($slug, $title, 'This page is not available at the moment.'); $h = str_replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"', $h); return str_replace('</main>', mc_block('closed', ['type' => 'opening', 'title' => 'This page is resting.', 'text' => 'It is not available at the moment. The church office can help you.', 'btn' => 'Contact the church', 'href' => 'contact.html'], false) . '</main>', $h); }

/** One finished page. $which: live or draft. */
function mc_build(string $slug, string $which = 'live', array &$o = [], ?array $doc = null): string {
    $r = mc_page_row($slug); $mark = !empty($o['mark']); if ($which === 'live' && $r['status'] === 'unpublished' && !$mark) { $h = mc_closed($slug, $r['title'] ?: mc_page_name($slug)); $doc = []; }
    else { $doc = $doc ?? ($which === 'draft' && $r['draft'] !== null ? $r['draft'] : $r['live']); $h = $r['own'] ? mc_shell($slug, $r['title'], ($doc['meta']['desc'] ?? '') ?: $r['title'] . ' at Life Celebration Centre, Nakuru.') : mc_base_html($slug); }
    if ($h === '') { return ''; } $h = mc_forms_apply($h, $slug); if ($slug === 'events') { $h = mc_events_apply($h); } if (!$mark) { $doc = mc_notice_doc($h, $slug, $doc); }
    $h = $doc || $mark ? mc_render($h, $doc, $o) : $h; return mc_finish($h, $slug, $o);
}
function mc_footer(string $h): ?McNode { foreach (mc_parse($h)->kids as $r) { $q = [$r]; while ($q) { $n = array_shift($q); if ($n->tag === 'footer' && strpos(mc_open($h, $n), 'site-footer') !== false) { return $n; } if ($n->tag !== 'main') { foreach ($n->kids as $k) { $q[] = $k; } } } } return null; }
function mc_finish(string $h, string $slug, array &$o = []): string {
    $f = mc_page_row(MC_FOOT); $fd = !empty($o['foot']) && $f['draft'] !== null ? $f['draft'] : $f['live'];
    if (($fd || !empty($o['foot'])) && ($n = mc_footer($h))) { $x = []; $h = substr($h, 0, $n->s) . mc_section_html($h, $n, 'footer', $fd['sec']['footer'] ?? [], !empty($o['foot']), $x) . substr($h, $n->e); }
    $h = mc_menu_apply($h, $slug); $b = mc_bar();
    $h = (string)preg_replace_callback('~<aside class="noticebar"[^>]*>.*?</aside>~s', function ($m) use ($b) { if (!$b) { return ''; } $t = lcc_e($b['title']); $u = ($b['until'] ?? '') !== '' ? ' data-until="' . lcc_e((string)optional_iso($b['until'])) . '"' : ''; return '<aside class="noticebar" aria-label="Announcement" data-cms="notice"' . $u . '>' . (($b['link'] ?? '') !== '' ? '<a href="' . lcc_e($b['link']) . '">' . $t . ' →</a>' : '<span>' . $t . '</span>') . '</aside>'; }, $h, 1);
    $h = mc_swaps_apply(mc_facts_apply($h, $slug));
    if (strpos($h, 'class="mcb ') !== false || strpos($h, 'mcf-off') !== false) { $h = str_replace('</head>', '<link rel="stylesheet" href="assets/css/blocks.css?v=' . substr((string)md5_file(LCC_ROOT . '/assets/css/blocks.css'), 0, 8) . "\">\n</head>", $h); }
    if ($slug === '404' && preg_match('~<link rel="stylesheet" href="(/[^"]*?)assets/~', $h, $m)) { $h = (string)preg_replace('~\b(href|src)="(?!https?:|/|#|mailto:|tel:|data:)([^"]+)"~', '$1="' . $m[1] . '$2"', $h); } // shown at any address
    return str_replace(["\x03", "\x04"], '', $h);
}
function optional_iso(string $d): string { $t = lcc_when($d); return $t ? $t->format('c') : ''; }
/** The page of an event that has a programme, speakers or longer details. */
function mc_event_html(array $e): string {
    $s = mc_event_slug($e); $h = mc_shell($s, $e['title'], mc_short(trim(($e['description'] ?? '') . ' ' . mc_when_words($e)), 150)); $p = ($e['poster'] ?? '') ?: ($e['desktop'] ?? ''); $x = [];
    $B = ['top' => ['type' => 'opening', 'title' => $e['title'], 'text' => trim(mc_when_words($e) . "\n" . ($e['venue'] ?? '') . "\n\n" . (($e['theme'] ?? '') !== '' ? 'Theme: ' . $e['theme'] . "\n\n" : '') . ($e['description'] ?? '')), 'src' => $p, 'alt' => $e['alt'] ?? '', 'btn' => ($e['register_url'] ?? '') !== '' ? (($e['cta_label'] ?? '') ?: 'Register now') : '', 'href' => $e['register_url'] ?? '']];
    foreach (['details' => 'About this event', 'programme' => 'Programme', 'speakers' => 'Speakers'] as $k => $l) { if (trim((string)($e[$k] ?? '')) !== '') { $B[$k] = ['type' => 'custom', 'title' => $l, 'text' => $e[$k], 'look' => $k === 'programme' ? 'blue' : 'light']; } }
    return mc_finish(mc_render($h, ['order' => array_keys($B), 'blocks' => $B], $x), $s);
}

// ---------------------------------------------------------------- publishing
function mc_content(): array {
    $c = mc_base_content(); foreach (['phone', 'email', 'street', 'postal'] as $k) { $c['contact'][$k] = mc_fact($k); } $c['contact']['phone_intl'] = '+' . mc_intl(mc_fact('phone')); foreach (['youtube', 'facebook', 'instagram'] as $k) { $c['social'][$k] = mc_fact($k); }
    foreach (['mpesa_paybill' => 'g_paybill', 'mpesa_account' => 'g_account', 'second_paybill' => 'g_paybill2', 'second_account' => 'g_account2', 'cheque' => 'g_cheque'] as $k => $f) { $c['giving'][$k] = mc_fact($f); } foreach (['mpesa_paybill' => 'd_paybill', 'mpesa_account' => 'd_account', 'kcb_app' => 'd_kcb', 'vooma_app' => 'd_vooma'] as $k => $f) { $c['giving_child_of_destiny'][$k] = mc_fact($f); } foreach (['mpesa_paybill' => 'p_paybill', 'mpesa_account' => 'p_account'] as $k => $f) { $c['giving_partner'][$k] = mc_fact($f); }
    foreach ($c['services']['items'] ?? [] as $i => $s) { $n = ['First Service' => 's1', 'Second Service' => 's2', 'Youth Ablaze' => 's3'][$s['name']] ?? ''; if ($n !== '') { $c['services']['items'][$i]['time'] = mc_fact($n . 'a') . ' – ' . mc_fact($n . 'b'); } }
    $b = mc_bar(); $c['notice'] = ['show' => (bool)$b, 'text' => $b['title'] ?? '', 'link' => $b['link'] ?? '']; $c['testimonies']['items'] = array_values(array_map('mc_testimony_public', array_filter(mc_recs('testimony'), function ($t) { return $t['status'] === 'published' && !empty($t['consent']); }))); $p = mc_kv('prayer'); if (is_array($p)) { $c['prayer'] = $p; } return $c;
}
function mc_testimony_public(array $t): array { return ['id' => $t['id'], 'title' => $t['title'], 'category' => $t['category'] ?? 'other', 'story' => $t['story'], 'quote' => $t['quote'] ?? '', 'name' => !empty($t['anonymous']) ? '' : ($t['name'] ?? ''), 'anonymous' => !empty($t['anonymous']), 'photo' => !empty($t['anonymous']) ? '' : ($t['src'] ?? ''), 'video' => $t['video'] ?? '', 'date' => $t['date'] ?? '', 'approved' => true, 'consent' => true]; }
function mc_write(string $file, string $body): bool { if (is_file($file) && md5_file($file) === md5($body)) { return false; } $t = $file . '.mc-tmp'; if (file_put_contents($t, $body, LOCK_EX) !== strlen($body)) { @unlink($t); throw new RuntimeException('The website folder could not be written to.'); } @chmod($t, 0644); if (!rename($t, $file)) { throw new RuntimeException('The page could not be put in place.'); } return true; }
/** Brings every public file in line with the decisions here. Safe to run at any time; it only writes what differs. Returns the names written. */
function mc_publish(): array {
    if (!is_file(MC_BASE . '/index.html')) { throw new RuntimeException('The page originals are missing on the server (private/base).'); }
    $lock = fopen(LCC_PRIVATE . '/publish.lock', 'c'); if (!$lock || !flock($lock, LOCK_EX)) { throw new RuntimeException('Another change is being published. Try again.'); }
    $done = []; $want = []; try {
        foreach (mc_base_slugs() as $s) { $h = mc_build($s); if ($h !== '' && mc_write(LCC_ROOT . "/$s.html", $h)) { $done[] = $s; } }
        foreach (mc_all('SELECT slug,status FROM pages WHERE own=1') as $r) { if ($r['status'] === 'published') { $want[$r['slug']] = mc_build($r['slug']); } elseif ($r['status'] === 'unpublished') { $want[$r['slug']] = mc_build($r['slug']); } }
        foreach (lcc_store('banners')['items'] as $e) { if (mc_event_page($e) && in_array(lcc_banner_state($e), ['published', 'expired', 'scheduled'], true) && ($e['info_url'] ?? '') === '') { $want[mc_event_slug($e)] = mc_event_html($e); } }
        foreach ($want as $s => $h) { if ($h !== '' && !in_array($s, mc_base_slugs(), true) && mc_write(LCC_ROOT . "/$s.html", $h)) { $done[] = $s; } }
        foreach (array_diff((array)mc_kv('made', []), array_keys($want)) as $s) { if (preg_match('~^[a-z0-9-]+$~', $s) && !in_array($s, mc_base_slugs(), true)) { @unlink(LCC_ROOT . "/$s.html"); $done[] = $s; } }
        if (mc_kv('made', []) !== array_keys($want)) { mc_kv_set('made', array_keys($want)); }
        if (mc_write(LCC_CONTENT, json_encode(mc_content(), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n")) { $done[] = 'content'; }
        $map = (string)@file_get_contents(MC_BASE . '/sitemap.xml'); if ($map !== '' && preg_match('~<loc>(https://[^<]*/)about\.html</loc>~', $map, $m)) { $add = ''; $off = array_column(mc_all('SELECT slug FROM pages WHERE status="unpublished"'), 'slug'); foreach (array_keys($want) as $s) { if (!in_array($s, $off, true)) { $add .= '<url><loc>' . $m[1] . $s . '.html</loc></url>'; } } foreach ($off as $s) { $map = (string)preg_replace('~<url><loc>[^<]*/' . preg_quote($s, '~') . '\.html</loc>.*?</url>~', '', $map); } mc_write(LCC_ROOT . '/sitemap.xml', str_replace('</urlset>', $add . '</urlset>', $map)); }
        lcc_put_json(LCC_PRIVATE . '/forms.json', mc_forms_public());
    } finally { flock($lock, LOCK_UN); fclose($lock); } return $done;
}
/** What api/submit.php needs to know about the forms, so that visitors never touch the database. */
function mc_forms_public(): array { $o = ['closed' => [], 'fields' => []]; foreach (mc_kv('forms', []) as $id => $s) { if (!empty($s['off'])) { $o['closed'][] = $id; } $f = []; $F = isset(mc_forms()[$id]) ? mc_form_fields(mc_forms()[$id]['html']) : []; foreach ($F as $n => $x) { $q = $s['fields'][$n] ?? []; $fixed = in_array($n, MC_FIXED_FIELDS, true) && $x['req']; $f['set'][$n] = ['req' => $fixed ? true : (!empty($q['hide']) ? false : (isset($q['req']) ? (bool)$q['req'] : $x['req'])), 'options' => array_filter($q['options'] ?? [], 'strlen')]; } $f['extra'] = $s['extra'] ?? []; $o['fields'][$id] = $f; } return $o; }
/** Publishes and says what happened, in one sentence. */
function mc_go_live(string $said): void { try { mc_publish(); mc_say($said); } catch (Throwable $e) { error_log('LCC publish: ' . $e->getMessage()); mc_say('Saved, but the website could not be updated: ' . $e->getMessage(), false); } }
