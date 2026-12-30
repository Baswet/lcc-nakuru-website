<?php
// Run by the server every few minutes (tools/deploy-pull.sh) and by hand after a restore: php tools/mc-tick.php
// Keeps the public pages in line with the Management Centre, puts announcements up and takes them down, and makes one backup a day.
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require dirname(__DIR__) . '/private/bootstrap.php';
foreach (['core', 'site', 'media', 'inbox', 'screens'] as $f) { require LCC_PRIVATE . "/mc/$f.php"; }
require LCC_PRIVATE . '/manage.php';
// Releases never overwrite the server's own .htaccess, because the host writes in it too. The two pages made by PHP need their addresses there: added once, at the end, after a copy is kept.
(function (): void {
    $f = LCC_ROOT . '/.htaccess'; $t = is_file($f) ? (string)file_get_contents($f) : ''; $r = '';
    foreach (['daily-devotion\\.html$ devotion.php', 'home-churches\\.html$ home-churches.php', 'devotion-([a-z0-9-]+)\\.html$ devotion.php?d=$1'] as $x) { if (strpos($t, "RewriteRule ^$x") === false) { $r .= "RewriteRule ^$x [QSA,L]\n"; } }
    if ($t === '' || $r === '' || !is_file(LCC_ROOT . '/devotion.php') || !is_file(LCC_ROOT . '/home-churches.php')) { return; }
    $d = LCC_PRIVATE . '/backups'; if (!is_dir($d)) { @mkdir($d, 0700, true); } if (!@copy($f, "$d/htaccess-" . date('Ymd-His') . '.txt')) { return; }
    $n = rtrim($t) . "\n\n# LCC: pages made by PHP\n<IfModule mod_rewrite.c>\nRewriteEngine On\n$r</IfModule>\n";
    if (@file_put_contents("$f.new", $n) === strlen($n)) { @chmod("$f.new", 0644); rename("$f.new", $f); echo date('Y-m-d H:i:s') . " addresses added to .htaccess\n"; }
})();
try {
    if (!is_file(MC_DB) && !is_file(LCC_PRIVATE . '/config.php')) { exit(0); } // nobody has used it yet
    mc_guard_uploads(); $done = mc_publish(); $lost = [];
    foreach (mc_all('SELECT slug FROM pages WHERE live<>"[]" AND own=0') as $r) { if ($r['slug'] === MC_FOOT) { continue; } $o = []; mc_build($r['slug'], 'live', $o); if (!empty($o['lost'])) { $lost[$r['slug']] = $o['lost']; } }
    if ($lost !== (array)mc_kv('lost', [])) { mc_kv_set('lost', $lost); }
    mc_kv_set('tick', mc_now()); mc_q('DELETE FROM resets WHERE expires<?', [time()]); mc_q('DELETE FROM tries WHERE at<?', [time() - 3600]);
    if (!glob(LCC_PRIVATE . '/backups/mc-' . lcc_now()->format('Ymd') . '-*-daily.sqlite')) { mc_backup('daily'); }
    if ($done) { echo date('Y-m-d H:i:s') . ' updated: ' . implode(', ', $done) . "\n"; }
} catch (Throwable $e) { fwrite(STDERR, date('Y-m-d H:i:s') . ' FAILED: ' . $e->getMessage() . "\n"); exit(1); }
