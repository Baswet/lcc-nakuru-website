<?php
declare(strict_types=1);
// Yes/no answers about what this server can do, for setting up the Management Centre. No versions, paths or settings. Removed after use.
header('Content-Type: application/json'); header('Cache-Control: no-store');
$off = array_map('trim', explode(',', (string)ini_get('disable_functions')));
echo json_encode(['sqlite' => extension_loaded('pdo_sqlite'), 'sqlite3' => class_exists('SQLite3'), 'gd_webp' => function_exists('imagewebp'), 'zip' => class_exists('ZipArchive'), 'mbstring' => extension_loaded('mbstring'), 'curl' => extension_loaded('curl'), 'mail' => function_exists('mail') && !in_array('mail', $off, true), 'new' => PHP_VERSION_ID >= 80400, 'up8' => (int)ini_get('upload_max_filesize') >= 8, 'up32' => (int)ini_get('upload_max_filesize') >= 32, 'private' => is_writable(dirname(__DIR__) . '/private'), 'pages' => is_writable(dirname(__DIR__) . '/index.html'), 'root' => is_writable(dirname(__DIR__)), 'wal' => (int)ini_get('memory_limit') >= 128]);
