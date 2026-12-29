<?php
declare(strict_types=1);
// Public feed of the sermon library: published records only, newest first.
require dirname(__DIR__) . '/private/bootstrap.php';
require LCC_PRIVATE . '/stores.php';
$keep = array_flip(['id', 'title', 'speaker', 'category', 'published', 'date', 'minutes', 'description', 'thumb', 'featured', 'series', 'moment']);
$all = lcc_store('sermons')['items'];
$pub = array_values(array_map(function ($v) use ($keep) { return array_intersect_key($v, $keep); }, lcc_sermon_sort(array_filter($all, function ($v) { return ($v['status'] ?? '') === 'published'; }))));
if (isset($_GET['preview'])) { // a draft at the top of the page, for a signed-in administrator only
    lcc_session(); if (empty($_SESSION['admin'])) { lcc_json(403, ['error' => 'Sign in first.']); }
    foreach ($all as $v) { if ($v['id'] === (string)$_GET['preview']) { lcc_json(200, ['items' => $pub, 'preview' => array_intersect_key($v, $keep)]); } }
    lcc_json(404, ['error' => 'No such sermon.']);
}
lcc_feed(['items' => $pub]);
