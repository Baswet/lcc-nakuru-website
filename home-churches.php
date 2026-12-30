<?php
declare(strict_types=1);
// The Home Churches page. .htaccess sends home-churches.html here: the words come from the published page, the zones from the store as they are now.
require __DIR__ . '/private/bootstrap.php';
require LCC_PRIVATE . '/homes.php';
$h = (string)@file_get_contents(LCC_ROOT . '/home-churches.html');
if (strpos($h, '<main') === false) { http_response_code(404); header('Content-Type: text/html; charset=utf-8'); readfile(LCC_ROOT . '/404.html'); exit; }
$h = hm_fill($h, hm_live());
$tag = '"' . md5($h) . '"'; header('Content-Type: text/html; charset=utf-8'); header('Cache-Control: no-cache'); header('ETag: ' . $tag);
if (str_replace(['W/', '-gzip', '-br'], '', (string)($_SERVER['HTTP_IF_NONE_MATCH'] ?? '')) === $tag) { http_response_code(304); exit; }
echo $h;
