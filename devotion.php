<?php
declare(strict_types=1);
// The public Daily Devotion pages. .htaccess sends daily-devotion.html and devotion-<name>.html here.
// The header, menu and footer come from the published daily-devotion.html; the devotion itself comes from the store, at the time it is asked for.
require __DIR__ . '/private/bootstrap.php';
require LCC_PRIVATE . '/devotions.php';

$shell = (string)@file_get_contents(LCC_ROOT . '/' . DV_HOME); $id = is_string($_GET['d'] ?? null) ? $_GET['d'] : ''; $solo = $id !== ''; $now = lcc_now(); $see = '';
if (strpos($shell, '<main') === false) { http_response_code(404); readfile(LCC_ROOT . '/404.html'); exit; }
$site = (string)(lcc_read_content()['site']['url'] ?? ''); $L = dv_live($now); $d = $L[0] ?? null;
if ($solo) { $d = null; foreach ($L as $x) { if ($x['id'] === $id) { $d = $x; } } }
if (is_string($_GET['preview'] ?? null)) { // a draft, for a signed-in editor only
    lcc_session(); if (!empty($_SESSION['devotions'])) { foreach (lcc_store('devotions')['items'] as $x) { if ($x['id'] === $_GET['preview']) { $d = $x; $solo = true; $see = 'no-store'; } } }
}
if ($solo && !$d) { http_response_code(404); header('Content-Type: text/html; charset=utf-8'); readfile(LCC_ROOT . '/404.html'); exit; }
$main = dv_main($L, $d, $solo, dv_ask($_GET), $now, $site);
$h = (string)preg_replace_callback('~(<main\b[^>]*>).*(</main>)~s', function ($m) use ($main) { return $m[1] . "\n" . $main . "\n" . $m[2]; }, $shell, 1);
if ($solo && $d) { $h = dv_head($h, $d, $site); }
if ($see !== '') { $h = str_replace('</head>', "<meta name=\"robots\" content=\"noindex\">\n</head>", $h); }
$tag = '"' . md5($h) . '"'; header('Content-Type: text/html; charset=utf-8'); header('Cache-Control: ' . ($see ?: 'no-cache')); header('ETag: ' . $tag);
if ($see === '' && str_replace(['W/', '-gzip', '-br'], '', (string)($_SERVER['HTTP_IF_NONE_MATCH'] ?? '')) === $tag) { http_response_code(304); exit; }
echo $h;
