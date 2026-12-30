<?php
declare(strict_types=1);
// Public feed of the Event Stage: published banners whose time has come and which are not over, in the admin's order.
require dirname(__DIR__) . '/private/bootstrap.php';
require LCC_PRIVATE . '/stores.php';
$all = lcc_store('banners')['items'];
if (isset($_GET['preview'])) { // a draft, for a signed-in administrator only
    lcc_session(); header('Cache-Control: no-store');
    if (empty($_SESSION['admin'])) { lcc_json(403, ['error' => 'Sign in first.']); }
    foreach ($all as $b) { if ($b['id'] === (string)$_GET['preview']) { lcc_json(200, ['items' => [lcc_banner_public($b)], 'preview' => lcc_banner_state($b)]); } }
    lcc_json(404, ['error' => 'No such banner.']);
}
lcc_feed(['items' => array_values(array_map('lcc_banner_public', lcc_banner_sort(array_filter($all, function ($b) { return lcc_banner_state($b) === 'published' && empty($b['off_home']); }))))]);
