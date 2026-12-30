<?php
declare(strict_types=1);
// Daily Devotion: one store, one renderer. devotion.php serves the public pages with it, tools/build.py makes the resting copy with it,
// and the Management Centre writes to the store. First records: data/devotions.json. PHP 7.4 – 8.4 compatible.
require_once __DIR__ . '/stores.php';

const DV_CATS = ['Faith & Trust', 'Spiritual Growth', 'Prayer', 'Christian Living', 'Character & Integrity', 'Wisdom for Life', 'Purpose & Calling', 'Hope & Perseverance'];
const DV_KINDS = ['new' => 'A new reflection written for LCC', 'adapted' => 'Adapted from a teaching already published', 'lcc' => 'Written by a named LCC pastor'];
const DV_HOME = 'daily-devotion.html';

function dv_link(array $d): string { return 'devotion-' . $d['id'] . '.html'; }
/** draft, scheduled (its day has not come, Kenyan time) or published */
function dv_state(array $d, ?DateTime $now = null): string { if (($d['status'] ?? '') !== 'published') { return 'draft'; } return ($d['date'] ?? '') > ($now ?? lcc_now())->format('Y-m-d') ? 'scheduled' : 'published'; }
function dv_sort(array $a): array { usort($a, function ($x, $y) { return [$y['date'] ?? '', $y['created'] ?? '', $y['id']] <=> [$x['date'] ?? '', $x['created'] ?? '', $x['id']]; }); return $a; }
/** What visitors may read, newest first. */
function dv_live(?DateTime $now = null): array { $now = $now ?? lcc_now(); return dv_sort(array_filter(lcc_store('devotions')['items'], function ($d) use ($now) { return dv_state($d, $now) === 'published'; })); }

function dv_day(string $d, string $f = 'j F Y'): string { $t = lcc_when($d); return $t ? $t->format($f) : ''; }
function dv_minutes(array $d): int { return max(1, (int)round(count(preg_split('~\s+~u', trim($d['verse'] . ' ' . $d['body'] . ' ' . $d['life'] . ' ' . implode(' ', $d['questions'] ?? []) . ' ' . ($d['practice'] ?? '') . ' ' . $d['prayer'])) ?: []) / 200)); }
function dv_low(string $s): string { return function_exists('mb_strtolower') ? mb_strtolower($s, 'UTF-8') : strtolower($s); }
/** Plain writing to paragraphs. A line that starts with "> " stands out; *words* lean. */
function dv_text(string $t): string {
    $o = ''; foreach (preg_split('~\n\s*\n~', trim(str_replace("\r", '', $t))) ?: [] as $p) { $p = trim($p); if ($p === '') { continue; } $q = strpos($p, '> ') === 0; $h = (string)preg_replace('~\*([^*\n]+)\*~u', '<em>$1</em>', nl2br(lcc_e($q ? substr($p, 2) : $p), false)); $o .= $q ? '<p class="dv-pull">' . $h . '</p>' : "<p>$h</p>"; } return $o;
}
/** A picture with every width that exists beside it. */
function dv_pic(string $p, string $alt, string $sizes, string $pos = '', bool $first = false): string {
    if (!preg_match('~^assets/[\w./-]+\.(webp|jpe?g|png)$~i', $p) || strpos($p, '..') !== false || !is_file(LCC_ROOT . '/' . $p)) { return ''; }
    $i = @getimagesize(LCC_ROOT . '/' . $p) ?: [0, 0]; $set = [];
    if (preg_match('~^(.*)-\d{3,4}\.webp$~', $p, $m)) { foreach (glob(LCC_ROOT . '/' . $m[1] . '-*.webp') ?: [] as $f) { if (preg_match('~-(\d{3,4})\.webp$~', $f, $w) && strlen(basename($f)) === strlen(basename($m[1]) . '-' . $w[1] . '.webp') && ($j = @getimagesize($f))) { $set[$j[0]] = $m[1] . '-' . $w[1] . '.webp ' . $j[0] . 'w'; } } }
    else { $s = (string)preg_replace('~\.webp$~', '-s.webp', $p); if ($s !== $p && is_file(LCC_ROOT . '/' . $s) && ($j = @getimagesize(LCC_ROOT . '/' . $s))) { $set = [$j[0] => "$s {$j[0]}w", $i[0] => "$p {$i[0]}w"]; } }
    ksort($set); return '<img src="' . lcc_e($p) . '"' . (count($set) > 1 ? ' srcset="' . lcc_e(implode(', ', $set)) . '" sizes="' . $sizes . '"' : '') . ' width="' . $i[0] . '" height="' . $i[1] . '" alt="' . lcc_e($alt) . '"' . ($pos !== '' && preg_match('~^\d{1,3}% \d{1,3}%$~', $pos) ? ' style="object-position:' . $pos . '"' : '') . ($first ? ' fetchpriority="high"' : ' loading="lazy"') . ' decoding="async">';
}

// ---------------------------------------------------------------- the parts of the page
const DV_ARROW = '<svg class="dv-ar" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>';
const DV_TAB = '<span class="sr-only"> (opens in a new tab)</span>';

/** The opening: morning light through a window falls across the page, and today's devotion is already in view at its foot. */
function dv_intro(array $d, DateTime $now): string {
    $today = $d['date'] === $now->format('Y-m-d');
    return '<section class="dv-in" aria-labelledby="dv-h"><div class="dv-win" aria-hidden="true"><i></i><i></i><i></i></div><div class="dv-in-t"><p class="dv-lab">Daily Devotion</p><h1 id="dv-h">Begin <span>Your Day</span> <em>With God</em></h1><p class="dv-lines">A moment in His Word. <span>A fresh perspective for your day.</span> <span>An opportunity to grow in faith.</span></p></div>'
        . '<figure>' . dv_pic('assets/img/serve/d-still-1200.webp', 'A woman in yellow stands with her eyes closed and her hands together in prayer at LCC', '(max-width:760px) 70vw, 40vw', '50% 16%', true) . '</figure>'
        . '<div class="dv-now"><time datetime="' . lcc_e($d['date']) . '">' . ($today ? 'Today' : dv_day($d['date'], 'j F')) . '</time><p><b>' . lcc_e($d['title']) . '</b><span>' . lcc_e($d['ref']) . '</span></p><a class="btn" href="#message">' . ($today ? 'Read Today’s Devotion' : 'Read the Latest Devotion') . '</a></div></section>';
}

function dv_message(array $d, DateTime $now, bool $solo): string {
    $h = $solo ? 'h1' : 'h2'; $s = $solo ? 'h2' : 'h3'; $today = $d['date'] === $now->format('Y-m-d'); $src = lcc_e($d['source'] ?? ''); $n = strlen($d['verse']);
    if (($d['source_url'] ?? '') !== '') { $src .= ' <a href="' . lcc_e($d['source_url']) . '" target="_blank" rel="noopener">' . (strpos($d['source_url'], 'youtu') !== false ? 'Watch the message' : 'Read the original post') . DV_TAB . '</a>'; }
    return '<article class="dv-m" id="message" aria-labelledby="dv-t">' . ($solo ? '<p class="dv-back"><a href="' . DV_HOME . '">Daily Devotion</a></p>' : '')
        . '<header><p class="dv-num"><time datetime="' . lcc_e($d['date']) . '"><b>' . dv_day($d['date'], 'j') . '</b> <span>' . dv_day($d['date'], 'l') . '<br> ' . dv_day($d['date'], 'F Y') . '</span></time></p><div><p class="dv-meta">' . ($today ? '<b>Today’s devotion</b>' : ($solo ? '' : '<b>Our latest devotion</b>')) . '<span>' . lcc_e($d['category']) . '</span><span>' . dv_minutes($d) . ' minute read</span></p><' . $h . ' id="dv-t">' . lcc_e($d['title']) . '</' . $h . '></div></header>'
        . '<div class="dv-word"><figure>' . dv_pic($d['photo'], $d['alt'], '100vw', $d['pos'] ?? '', $solo) . '</figure><blockquote class="' . ($n < 95 ? 'is-short' : ($n > 150 ? 'is-long' : '')) . '"><p>' . lcc_e($d['verse']) . '</p><footer><cite>' . lcc_e($d['ref']) . '</cite><button type="button" class="dv-copy" data-dv-copy="' . lcc_e('“' . $d['verse'] . '” ' . $d['ref']) . '" hidden>Copy Scripture</button></footer></blockquote></div>'
        . '<div class="dv-body"><nav class="dv-rail" aria-label="In this devotion"><i aria-hidden="true"></i><ul><li><a href="#read" aria-current="true">The message</a></li><li><a href="#life">In everyday life</a></li><li><a href="#pray">Reflect and pray</a></li><li><a href="#pass">Share this devotion</a></li></ul></nav><div class="dv-read" id="read">' . dv_text($d['body']) . ($src !== '' ? '<p class="dv-src">' . $src . ' Scripture is from the King James Version.</p>' : '') . '</div></div>'
        . '<div class="dv-life" id="life"><figure>' . dv_pic('assets/img/serve/o-cups-1000.webp', 'Two mugs on a shared table, a hand resting around one of them', '(max-width:760px) 100vw, 50vw', '60% 50%') . '</figure><div><' . $s . '>In everyday life</' . $s . '>' . dv_text($d['life']) . '</div></div></article>';
}

function dv_pray(array $d): string {
    $q = ''; foreach ($d['questions'] ?? [] as $x) { $q .= '<li>' . lcc_e($x) . '</li>'; }
    return '<section class="dv-r" id="pray" aria-labelledby="dv-r"><div class="dv-win" aria-hidden="true"><i></i><i></i><i></i></div><h2 id="dv-r">Reflect and Pray</h2><div class="dv-r-a"><h3>Reflect</h3><ul>' . $q . '</ul></div><div class="dv-r-b"><h3>Put It Into Practice</h3><p>' . lcc_e($d['practice'] ?? '') . '</p></div>'
        . '<div class="dv-r-p"><figure>' . dv_pic('assets/img/serve/d-hands-1200.webp', 'A woman bows her head over her clasped hands in prayer at LCC', '(max-width:760px) 100vw, 46vw', '50% 22%') . '</figure><div><h3>Let’s Pray</h3><p>' . nl2br(lcc_e($d['prayer']), false) . '</p><button type="button" class="dv-copy" data-dv-copy="' . lcc_e($d['prayer']) . '" hidden>Copy this prayer</button></div></div></section>';
}

/** The devotion of the day before and, on an older page, the one of the day after. */
function dv_near(array $L, array $d): string {
    $L = array_values($L); $i = array_search($d['id'], array_column($L, 'id'), true); if ($i === false) { return ''; } $o = '';
    foreach ([['Before this', $L[$i + 1] ?? null, 'is-old'], ['After this', $i > 0 ? $L[$i - 1] : null, 'is-new']] as $x) { if ($x[1]) { $o .= '<a class="' . $x[2] . '" href="' . lcc_e(dv_link($x[1])) . '"><span>' . $x[0] . ', ' . dv_day($x[1]['date'], 'j F') . '</span><b>' . lcc_e($x[1]['title']) . '</b></a>'; } }
    return $o === '' ? '' : '<nav class="dv-nx" aria-label="Previous and next devotion">' . $o . '</nav>';
}

/** The archive: search, category and "View all" are ordinary links and a form, so they work with or without JavaScript. */
function dv_more(array $L, string $skip, array $q): string {
    $find = $q['q']; $cat = $q['cat']; $on = $find !== '' || $cat !== ''; $all = $on || $q['all']; $have = []; foreach ($L as $d) { $have[$d['category']] = true; }
    if ($cat !== '') { $L = array_filter($L, function ($d) use ($cat) { return $d['category'] === $cat; }); }
    if ($find !== '') { $w = preg_split('~\s+~u', dv_low($find)) ?: []; $L = array_filter($L, function ($d) use ($w) { $t = dv_low(implode(' ', [$d['title'], $d['ref'], $d['verse'], $d['intro'], $d['body'], $d['life'], $d['category'], $d['prayer'], dv_day($d['date'])])); $t = str_replace('’', "'", $t); foreach ($w as $x) { if (strpos($t, str_replace('’', "'", $x)) === false) { return false; } } return true; }); }
    if (!$all) { $L = array_filter($L, function ($d) use ($skip) { return $d['id'] !== $skip; }); }
    $L = array_values($L); $n = count($L); $per = 24; $page = max(1, min($q['n'], max(1, (int)ceil($n / $per)))); $S = $all ? array_slice($L, ($page - 1) * $per, $per) : array_slice($L, 0, 6); $li = '';
    foreach ($S as $k => $d) {
        $kind = $all ? 'row' : ($k === 0 ? 'lead' : ($k < 3 ? 'mid' : 'row'));
        $li .= '<li class="dv-' . $kind . '"><a href="' . lcc_e(dv_link($d)) . '"><figure>' . dv_pic($d['photo'], '', ['lead' => '(max-width:760px) 100vw, 60vw', 'mid' => '(max-width:760px) 45vw, 36vw', 'row' => '(max-width:760px) 26vw, 130px'][$kind], $d['pos'] ?? '') . '</figure><div><p class="dv-when"><time datetime="' . lcc_e($d['date']) . '">' . dv_day($d['date'], 'j F') . '</time><span>' . lcc_e($d['ref']) . '</span></p><h3>' . lcc_e($d['title']) . '</h3><p>' . lcc_e($d['intro']) . '</p><span class="dv-rm">Read More' . DV_ARROW . '</span></div></a></li>';
    }
    $link = function (array $x) use ($find): string { return DV_HOME . '?' . http_build_query($x) . '#more'; }; $c = '<li><a href="' . DV_HOME . '?all=1' . ($find !== '' ? '&amp;q=' . rawurlencode($find) : '') . '#more"' . ($cat === '' ? ' aria-current="true"' : '') . '>All</a></li>';
    foreach (DV_CATS as $x) { if (isset($have[$x])) { $c .= '<li><a href="' . lcc_e($link(['cat' => $x] + ($find !== '' ? ['q' => $find] : []))) . '"' . ($x === $cat ? ' aria-current="true"' : '') . '>' . lcc_e($x) . '</a></li>'; } }
    $say = $on ? ($n === 0 ? 'No devotion matches that yet. Try another word, or see them all.' : ($n === 1 ? 'One devotion' : $n . ' devotions') . ($find !== '' ? ' with “' . lcc_e($find) . '”' : '') . ($cat !== '' ? ' in ' . lcc_e($cat) : '')) : ($all ? $n . ' devotions, newest first' : '');
    $pg = ''; if ($all && $n > $per) { $k = array_filter(['q' => $find, 'cat' => $cat, 'all' => 1]); $pg = '<p class="dv-pg">' . ($page > 1 ? '<a href="' . lcc_e($link($k + ['n' => $page - 1])) . '">Newer</a>' : '') . '<span>' . $page . ' of ' . (int)ceil($n / $per) . '</span>' . ($page * $per < $n ? '<a href="' . lcc_e($link($k + ['n' => $page + 1])) . '">Older</a>' : '') . '</p>'; }
    return '<section class="dv-a" id="more" aria-labelledby="dv-a" data-dv-more><header><h2 id="dv-a">More Daily <em>Devotions</em></h2><form action="' . DV_HOME . '#more" method="get" role="search"><label for="dv-q">Search devotions</label><span><input id="dv-q" type="search" name="q" maxlength="60" value="' . lcc_e($find) . '" autocomplete="off">' . ($cat !== '' ? '<input type="hidden" name="cat" value="' . lcc_e($cat) . '">' : '') . '<button type="submit" aria-label="Search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/></svg></button></span></form></header>'
        . '<ul class="dv-cats" aria-label="Categories">' . $c . '</ul><p class="dv-say" role="status">' . $say . '</p>' . ($li !== '' ? '<ol class="dv-list' . ($all ? ' is-all' : '') . '">' . $li . '</ol>' : '') . $pg . ($all ? '<p class="dv-all"><a href="' . DV_HOME . '#more">' . ($li === '' ? 'See all devotions' : 'Show fewer') . '</a></p>' : ($n > 6 ? '<p class="dv-all"><a class="btn" href="' . DV_HOME . '?all=1#more">View All Devotions</a></p>' : '')) . '</section>';
}

function dv_teach(array $d): string {
    $o = ''; foreach (array_slice($d['videos'] ?? [], 0, 3) as $v) {
        if (!preg_match('~^[\w-]{11}$~', (string)($v['id'] ?? ''))) { continue; }
        $o .= '<li><div class="frame"><img src="https://i.ytimg.com/vi/' . $v['id'] . '/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><button class="play" type="button" data-yt="' . $v['id'] . '" aria-label="Play here: ' . lcc_e($v['title']) . '"></button></div><div><h3>' . lcc_e($v['title']) . '</h3><p class="dv-by">' . lcc_e($v['speaker'] ?? '') . '</p>' . (($v['line'] ?? '') !== '' ? '<p>' . lcc_e($v['line']) . '</p>' : '') . '<a href="https://www.youtube.com/watch?v=' . $v['id'] . '" target="_blank" rel="noopener">Watch Message<span class="sr-only">: ' . lcc_e($v['title']) . ' (opens in a new tab)</span></a></div></li>';
    }
    return $o === '' ? '' : '<section class="dv-v" aria-labelledby="dv-v"><header><h2 id="dv-v">From the LCC Teaching Ministry</h2><p>Messages close to the theme of this devotion. <a href="sermons.html">All sermons</a></p></header><ul>' . $o . '</ul></section>';
}

function dv_close(array $d, string $site): string {
    $u = $site . dv_link($d); $t = $d['title'] . ' (' . $d['ref'] . '). A Daily Devotion from Life Celebration Centre, Nakuru: ';
    $i = function (string $p, string $x = ''): string { return '<svg viewBox="0 0 24 24" aria-hidden="true"' . $x . '><path d="' . $p . '"/></svg>'; };
    return '<section class="dv-c" aria-labelledby="dv-c"><h2 id="dv-c"><span>Keep Growing.</span> <span>Keep Believing.</span> <em>Keep Walking With God.</em></h2><div class="dv-sun"><figure>' . dv_pic('assets/img/loop-journey/arms-tall-900.webp', 'A woman lifts both arms in joyful praise during a service at LCC', '(max-width:760px) 80vw, 460px', '50% 10%') . '</figure></div><p class="dv-c-p">May God’s Word continue to guide your steps, strengthen your faith and shape the way you live each day.</p>'
        . '<div class="dv-pass" id="pass"><h3>Pass this devotion on</h3><p class="dv-share"><a href="https://wa.me/?text=' . rawurlencode($t . $u) . '" target="_blank" rel="noopener">' . $i('M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.91-2.2-.24-.59-.49-.51-.67-.52h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.06 2.87 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.69.62.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.42-.07-.12-.27-.2-.57-.34M12.05 21.8a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88a9.86 9.86 0 0 1 9.88 9.89c0 5.45-4.44 9.88-9.89 9.88M20.46 3.49A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.33.16 11.9c0 2.09.54 4.14 1.59 5.94L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.69 1.45c6.55 0 11.89-5.34 11.89-11.9a11.82 11.82 0 0 0-3.48-8.41Z') . 'WhatsApp' . DV_TAB . '</a><a href="https://www.facebook.com/sharer/sharer.php?u=' . rawurlencode($u) . '" target="_blank" rel="noopener">' . $i('M24 12a12 12 0 1 0-13.88 11.85v-8.38H7.08V12h3.04V9.36c0-3.01 1.8-4.67 4.54-4.67 1.31 0 2.68.24 2.68.24v2.95h-1.51c-1.49 0-1.96.92-1.96 1.87V12h3.33l-.53 3.47h-2.8v8.38A12 12 0 0 0 24 12Z') . 'Facebook' . DV_TAB . '</a><button type="button" data-dv-copy="' . lcc_e($u) . '" hidden>' . $i('M10 14a4.5 4.500 0 0 0 6.400.4l3-3a4.500 4.500 0 0 0-6.400-6.400l-1.200 1.200M14 10a4.500 4.500 0 0 0-6.400-.4l-3 3a4.500 4.500 0 0 0 6.400 6.400l1.200-1.200', ' class="ln"') . '<span>Copy link</span></button></p><p class="dv-home"><a href="./">Back to Life Celebration Centre' . DV_ARROW . '</a></p></div></section>';
}

/** Everything inside <main>. $solo: the page of one devotion. */
function dv_main(array $L, ?array $d, bool $solo, array $q, DateTime $now, string $site): string {
    if (!$d) { return '<div class="dv"><section class="dv-in dv-none" aria-labelledby="dv-h"><div class="dv-in-t"><p class="dv-lab">Daily Devotion</p><h1 id="dv-h">Begin Your Day <em>With God</em></h1><p class="dv-lines">The first devotion is being written. Until then, watch a message from our Sunday services.</p><p class="dv-go"><a class="btn" href="sermons.html">Watch a message</a></p></div></section></div>'; }
    return '<div class="dv' . ($solo ? ' dv-solo' : '') . '">' . ($solo ? '' : dv_intro($d, $now)) . dv_message($d, $now, $solo) . dv_pray($d) . ($solo ? dv_near($L, $d) : '') . dv_more($L, $d['id'], $q) . dv_teach($d) . dv_close($d, $site) . '</div>';
}
function dv_ask(array $g): array { $s = function (string $k, int $m) use ($g): string { return is_string($g[$k] ?? null) ? lcc_clean($g[$k], $m) : ''; }; $c = $s('cat', 40); return ['q' => $s('q', 60), 'cat' => in_array($c, DV_CATS, true) ? $c : '', 'all' => isset($g['all']), 'n' => max(1, (int)$s('n', 4))]; }

/** The page's own head for one devotion, so that a shared link shows its title, Scripture and photograph. */
function dv_head(string $h, array $d, string $site): string {
    $t = $d['title'] . ' | Daily Devotion | Life Celebration Centre (LCC) Nakuru'; $x = $d['ref'] . '. ' . $d['intro']; $u = $site . dv_link($d);
    $h = (string)preg_replace_callback('~<title>.*?</title>~s', function () use ($t) { return '<title>' . lcc_e($t) . '</title>'; }, $h, 1);
    foreach (['name="description"' => $x, 'property="og:title"' => $d['title'], 'property="og:description"' => $x, 'property="og:url"' => $u, 'property="og:image"' => $site . $d['photo'], 'property="og:type"' => 'article'] as $k => $v) { $h = (string)preg_replace_callback('~(<meta ' . preg_quote($k, '~') . ' content=")[^"]*(")~', function ($m) use ($v) { return $m[1] . lcc_e($v) . $m[2]; }, $h, 1); }
    $h = (string)preg_replace_callback('~(<link rel="canonical" href=")[^"]*(")~', function ($m) use ($u) { return $m[1] . lcc_e($u) . $m[2]; }, $h, 1);
    $ld = json_encode(['@context' => 'https://schema.org', '@type' => 'Article', 'headline' => $d['title'], 'datePublished' => $d['date'], 'image' => $site . $d['photo'], 'description' => $x, 'mainEntityOfPage' => $u, 'publisher' => ['@type' => 'Organization', 'name' => 'Life Celebration Centre, Nakuru']], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG);
    return str_replace('</head>', '<script type="application/ld+json">' . $ld . "</script>\n</head>", $h);
}
