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

// ---------------------------------------------------------------- the six parts
const DV_ARROW = '<svg class="dv-ar" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>';
const DV_TAB = '<span class="sr-only"> (opens in a new tab)</span>';

function dv_intro(array $d, DateTime $now): string {
    $today = $d['date'] === $now->format('Y-m-d');
    return '<section class="dv-in" aria-labelledby="dv-h"><div class="dv-in-t"><p class="dv-lab">Daily Devotion</p><h1 id="dv-h">Begin Your Day <em>With God</em></h1><p class="dv-lines">A moment in His Word. <span>A fresh perspective for your day.</span> <span>An opportunity to grow in faith.</span></p><p class="dv-go"><a class="btn" href="#message">' . ($today ? 'Read Today’s Devotion' : 'Read the Latest Devotion') . '</a></p></div>'
        . '<p class="dv-date"><time datetime="' . $now->format('Y-m-d') . '"><b>' . $now->format('j') . '</b> <span>' . $now->format('l') . '<br> ' . $now->format('F Y') . '</span></time></p>'
        . '<figure>' . dv_pic('assets/img/serve/d-still-1200.webp', 'A woman in yellow stands with her eyes closed and her hands together in prayer at LCC', '(max-width:760px) 62vw, 430px', '50% 22%', true) . '</figure></section>';
}

function dv_message(array $d, DateTime $now, bool $solo): string {
    $h = $solo ? 'h1' : 'h2'; $s = $solo ? 'h2' : 'h3'; $today = $d['date'] === $now->format('Y-m-d'); $src = lcc_e($d['source'] ?? '');
    if (($d['source_url'] ?? '') !== '') { $src .= ' <a href="' . lcc_e($d['source_url']) . '" target="_blank" rel="noopener">' . (strpos($d['source_url'], 'youtu') !== false ? 'Watch the message' : 'Read the original post') . DV_TAB . '</a>'; }
    return '<article class="dv-m" id="message" aria-labelledby="dv-t">' . ($solo ? '<p class="dv-back"><a href="' . DV_HOME . '">Daily Devotion</a></p>' : '')
        . '<header><p class="dv-meta">' . ($today ? '<b>Today’s devotion</b>' : ($solo ? '' : '<b>Our latest devotion</b>')) . '<time datetime="' . lcc_e($d['date']) . '">' . dv_day($d['date'], 'l j F Y') . '</time><span>' . lcc_e($d['category']) . '</span><span>' . dv_minutes($d) . ' minute read</span></p><' . $h . ' id="dv-t">' . lcc_e($d['title']) . '</' . $h . '></header>'
        . '<div class="dv-side"><figure>' . dv_pic($d['photo'], $d['alt'], '(max-width:760px) 100vw, 40vw', $d['pos'] ?? '', $solo) . '</figure></div>'
        . '<div class="dv-word"><blockquote><p>' . lcc_e($d['verse']) . '</p><footer><cite>' . lcc_e($d['ref']) . '</cite><button type="button" class="dv-copy" data-dv-copy="' . lcc_e('“' . $d['verse'] . '” ' . $d['ref']) . '" hidden>Copy Scripture</button></footer></blockquote></div>'
        . '<div class="dv-read">' . dv_text($d['body']) . '<div class="dv-life"><' . $s . '>In everyday life</' . $s . '>' . dv_text($d['life']) . '</div>' . ($src !== '' ? '<p class="dv-src">' . $src . ' Scripture is from the King James Version.</p>' : '') . '</div></article>';
}

function dv_pray(array $d): string {
    $q = ''; foreach ($d['questions'] ?? [] as $x) { $q .= '<li>' . lcc_e($x) . '</li>'; }
    return '<section class="dv-r" aria-labelledby="dv-r"><svg class="dv-arc" viewBox="0 0 800 800" aria-hidden="true"><path d="M20 800C20 330 170 40 390 8M780 800C780 330 630 40 410 8M90 800C90 390 210 130 390 96M710 800C710 390 590 130 410 96"/></svg><div class="dv-r-a"><h2 id="dv-r">Reflect and Pray</h2><h3>Reflect</h3><ul>' . $q . '</ul><h3>Put It Into Practice</h3><p>' . lcc_e($d['practice'] ?? '') . '</p></div>'
        . '<div class="dv-r-p"><h3>Let’s Pray</h3><p>' . nl2br(lcc_e($d['prayer']), false) . '</p><button type="button" class="dv-copy" data-dv-copy="' . lcc_e($d['prayer']) . '" hidden>Copy this prayer</button></div></section>';
}

/** The archive: search, category and "View all" are ordinary links and a form, so they work with or without JavaScript. */
function dv_more(array $L, string $skip, array $q): string {
    $find = $q['q']; $cat = $q['cat']; $on = $find !== '' || $cat !== ''; $all = $on || $q['all']; $have = []; foreach ($L as $d) { $have[$d['category']] = true; }
    if ($cat !== '') { $L = array_filter($L, function ($d) use ($cat) { return $d['category'] === $cat; }); }
    if ($find !== '') { $w = preg_split('~\s+~u', dv_low($find)) ?: []; $L = array_filter($L, function ($d) use ($w) { $t = dv_low(implode(' ', [$d['title'], $d['ref'], $d['verse'], $d['intro'], $d['body'], $d['life'], $d['category'], $d['prayer'], dv_day($d['date'])])); $t = str_replace('’', "'", $t); foreach ($w as $x) { if (strpos($t, str_replace('’', "'", $x)) === false) { return false; } } return true; }); }
    if (!$all) { $L = array_filter($L, function ($d) use ($skip) { return $d['id'] !== $skip; }); }
    $L = array_values($L); $n = count($L); $per = 24; $page = max(1, min($q['n'], max(1, (int)ceil($n / $per)))); $S = $all ? array_slice($L, ($page - 1) * $per, $per) : array_slice($L, 0, 5); $li = '';
    foreach ($S as $k => $d) {
        $lead = !$all && $k === 0;
        $li .= '<li' . ($lead ? ' class="dv-lead"' : '') . '><a href="' . lcc_e(dv_link($d)) . '"><figure>' . dv_pic($d['photo'], '', $lead ? '(max-width:760px) 100vw, 48vw' : '(max-width:760px) 30vw, 180px', $d['pos'] ?? '') . '</figure><div><p class="dv-when"><time datetime="' . lcc_e($d['date']) . '">' . dv_day($d['date'], 'j F') . '</time><span>' . lcc_e($d['ref']) . '</span></p><h3>' . lcc_e($d['title']) . '</h3><p>' . lcc_e($d['intro']) . '</p><span class="dv-rm">Read More' . DV_ARROW . '</span></div></a></li>';
    }
    $link = function (array $x) use ($find): string { return DV_HOME . '?' . http_build_query($x) . '#more'; }; $c = '<li><a href="' . DV_HOME . '?all=1' . ($find !== '' ? '&amp;q=' . rawurlencode($find) : '') . '#more"' . ($cat === '' ? ' aria-current="true"' : '') . '>All</a></li>';
    foreach (DV_CATS as $x) { if (isset($have[$x])) { $c .= '<li><a href="' . lcc_e($link(['cat' => $x] + ($find !== '' ? ['q' => $find] : []))) . '"' . ($x === $cat ? ' aria-current="true"' : '') . '>' . lcc_e($x) . '</a></li>'; } }
    $say = $on ? ($n === 0 ? 'No devotion matches that yet. Try another word, or see them all.' : ($n === 1 ? 'One devotion' : $n . ' devotions') . ($find !== '' ? ' with “' . lcc_e($find) . '”' : '') . ($cat !== '' ? ' in ' . lcc_e($cat) : '')) : ($all ? $n . ' devotions, newest first' : '');
    $pg = ''; if ($all && $n > $per) { $k = array_filter(['q' => $find, 'cat' => $cat, 'all' => 1]); $pg = '<p class="dv-pg">' . ($page > 1 ? '<a href="' . lcc_e($link($k + ['n' => $page - 1])) . '">Newer</a>' : '') . '<span>' . $page . ' of ' . (int)ceil($n / $per) . '</span>' . ($page * $per < $n ? '<a href="' . lcc_e($link($k + ['n' => $page + 1])) . '">Older</a>' : '') . '</p>'; }
    return '<section class="dv-a" id="more" aria-labelledby="dv-a" data-dv-more><header><h2 id="dv-a">More Daily <em>Devotions</em></h2><form action="' . DV_HOME . '#more" method="get" role="search"><label for="dv-q">Search devotions</label><span><input id="dv-q" type="search" name="q" maxlength="60" value="' . lcc_e($find) . '" autocomplete="off">' . ($cat !== '' ? '<input type="hidden" name="cat" value="' . lcc_e($cat) . '">' : '') . '<button type="submit" aria-label="Search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/></svg></button></span></form></header>'
        . '<ul class="dv-cats" aria-label="Categories">' . $c . '</ul><p class="dv-say" role="status">' . $say . '</p>' . ($li !== '' ? '<ol class="dv-list' . ($all ? ' is-all' : '') . '">' . $li . '</ol>' : '') . $pg . ($all ? '<p class="dv-all"><a href="' . DV_HOME . '#more">' . ($li === '' ? 'See all devotions' : 'Show fewer') . '</a></p>' : ($n > 5 ? '<p class="dv-all"><a class="btn" href="' . DV_HOME . '?all=1#more">View All Devotions</a></p>' : '')) . '</section>';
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
    return '<section class="dv-c" aria-labelledby="dv-c"><figure>' . dv_pic('assets/img/loop-journey/arms-2048.webp', 'A woman lifts both arms in joyful praise during a service at LCC', '(max-width:760px) 100vw, 75vw', '50% 30%') . '</figure><div><h2 id="dv-c">Keep Growing. <span>Keep Believing.</span> <em>Keep Walking With God.</em></h2><p>May God’s Word continue to guide your steps, strengthen your faith and shape the way you live each day.</p>'
        . '<p class="dv-pass">Pass this devotion on</p><p class="dv-share"><a href="https://wa.me/?text=' . rawurlencode($t . $u) . '" target="_blank" rel="noopener">WhatsApp' . DV_TAB . '</a><a href="https://www.facebook.com/sharer/sharer.php?u=' . rawurlencode($u) . '" target="_blank" rel="noopener">Facebook' . DV_TAB . '</a><button type="button" data-dv-copy="' . lcc_e($t . $u) . '" hidden>Copy link</button></p><p class="dv-home"><a href="./">Back to Life Celebration Centre' . DV_ARROW . '</a></p></div></section>';
}

/** Everything inside <main>. $solo: the page of one devotion. */
function dv_main(array $L, ?array $d, bool $solo, array $q, DateTime $now, string $site): string {
    if (!$d) { return '<div class="dv"><section class="dv-in dv-none" aria-labelledby="dv-h"><div class="dv-in-t"><p class="dv-lab">Daily Devotion</p><h1 id="dv-h">Begin Your Day <em>With God</em></h1><p class="dv-lines">The first devotion is being written. Until then, watch a message from our Sunday services.</p><p class="dv-go"><a class="btn" href="sermons.html">Watch a message</a></p></div></section></div>'; }
    return '<div class="dv' . ($solo ? ' dv-solo' : '') . '">' . ($solo ? '' : dv_intro($d, $now)) . dv_message($d, $now, $solo) . dv_pray($d) . dv_more($L, $d['id'], $q) . dv_teach($d) . dv_close($d, $site) . '</div>';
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
