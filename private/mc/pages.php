<?php
declare(strict_types=1);
// The page engine. A page on the website = the page as it was built (private/base) + the changes made in the Management Centre.
// Nothing here rewrites HTML it was not asked to change: untouched parts are copied byte for byte.

const MC_VOID = ['area'=>1,'base'=>1,'br'=>1,'col'=>1,'embed'=>1,'hr'=>1,'img'=>1,'input'=>1,'link'=>1,'meta'=>1,'param'=>1,'source'=>1,'track'=>1,'wbr'=>1];
const MC_INLINE = ['a'=>1,'b'=>1,'strong'=>1,'i'=>1,'em'=>1,'span'=>1,'small'=>1,'br'=>1,'sup'=>1,'sub'=>1,'svg'=>1,'time'=>1,'cite'=>1,'abbr'=>1,'q'=>1,'mark'=>1,'u'=>1,'wbr'=>1];
const MC_PLAIN = ['b'=>1,'strong'=>1,'i'=>1,'em'=>1,'br'=>1];
const MC_SKIP = ['svg'=>1,'script'=>1,'style'=>1,'noscript'=>1,'template'=>1,'input'=>1,'select'=>1,'textarea'=>1,'iframe'=>1,'form'=>1,'canvas'=>1,'object'=>1,'video'=>1];

final class McNode {
    public $tag; public $s; public $o; public $c; public $e; public $kids = []; public $up; public $id;
    public function __construct(string $tag, int $s, int $o, ?McNode $up) { static $n = 0; $this->tag = $tag; $this->s = $s; $this->o = $o; $this->c = $o; $this->e = $o; $this->up = $up; $this->id = ++$n; }
}

/** A light tree of tags with their places in the text. $bad counts tags that do not match. */
function mc_parse(string $h, int &$bad = 0): McNode {
    $root = new McNode('#', 0, 0, null); $root->c = $root->e = strlen($h); $cur = $root; $p = 0; $bad = 0;
    $re = '~<!--.*?-->|<!doctype[^>]*>|<(/?)([a-zA-Z][\w:-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>~si';
    while (preg_match($re, $h, $m, PREG_OFFSET_CAPTURE, $p)) {
        $at = $m[0][1]; $end = $at + strlen($m[0][0]); $p = $end; if (!isset($m[2])) { continue; }
        $tag = strtolower($m[2][0]);
        if ($m[1][0] === '/') {
            $x = $cur; while ($x !== null && $x->tag !== $tag) { $x = $x->up; }
            if ($x === null || $x === $root) { $bad++; continue; }
            while ($cur !== $x) { $cur->c = $cur->e = $at; $bad++; $cur = $cur->up; }
            $x->c = $at; $x->e = $end; $cur = $x->up; continue;
        }
        $n = new McNode($tag, $at, $end, $cur); $cur->kids[] = $n;
        if (isset(MC_VOID[$tag]) || substr($m[3][0], -1) === '/') { continue; }
        if ($tag === 'script' || $tag === 'style') { $q = stripos($h, '</' . $tag, $end); if ($q === false) { $q = strlen($h); } $n->c = $q; $g = strpos($h, '>', $q); $n->e = $p = $g === false ? strlen($h) : $g + 1; continue; }
        $cur = $n;
    }
    while ($cur !== $root) { $cur->c = $cur->e = strlen($h); $bad++; $cur = $cur->up; }
    return $root;
}
function mc_open(string $h, McNode $n): string { return substr($h, $n->s, $n->o - $n->s); }
function mc_inner(string $h, McNode $n): string { return substr($h, $n->o, $n->c - $n->o); }
function mc_attr(string $open, string $k): ?string { return preg_match('~\s' . preg_quote($k, '~') . '(?:\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'>]+)))?(?=[\s/>])~i', $open, $m) ? html_entity_decode(($m[1] ?? '') . ($m[2] ?? '') . ($m[3] ?? ''), ENT_QUOTES | ENT_HTML5, 'UTF-8') : null; }
function mc_set_attr(string $open, string $k, ?string $v): string {
    $re = '~\s' . preg_quote($k, '~') . '(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s"\'>]+))?(?=[\s/>])~i'; $new = $v === null ? '' : ' ' . $k . '="' . lcc_e($v) . '"';
    if (preg_match($re, $open)) { return preg_replace_callback($re, function () use ($new) { return $new; }, $open, 1); }
    return $new === '' ? $open : preg_replace_callback('~\s*/?>$~', function () use ($new) { return $new . '>'; }, $open, 1);
}
function mc_find(McNode $n, string $tag): ?McNode { foreach ($n->kids as $k) { if ($k->tag === $tag) { return $k; } $r = mc_find($k, $tag); if ($r) { return $r; } } return null; }
function mc_words(string $html): string { return trim((string)preg_replace('/\s+/u', ' ', html_entity_decode(strip_tags((string)preg_replace(['~<(svg|script|style)\b.*?</\1>~si', '~<(br|/p|/li|/h\d|/b|/small|/span|/a|/div|/dt|/dd|/i|/time)\b[^>]*>~i'], ['', ' '], $html)), ENT_QUOTES | ENT_HTML5, 'UTF-8'))); }
function mc_short(string $s, int $n): string { return mb_strlen($s) <= $n ? $s : rtrim((string)preg_replace('/\s+\S*$/u', '', mb_substr($s, 0, $n)), ' ,.;:') . '…'; }

/** The real sections of a page, in order. "g" is the box they sit in: a section can move only inside its own box. */
function mc_sections(string $h, McNode $main): array {
    $out = []; $seen = [];
    $walk = function (McNode $box) use (&$walk, &$out, &$seen, $h) {
        foreach ($box->kids as $k) {
            if (in_array($k->tag, ['script', 'style', 'dialog', 'template', 'link', 'noscript', 'svg'], true)) { continue; }
            if (in_array($k->tag, ['div', 'article'], true) && count(array_filter($k->kids, function ($x) { return $x->tag === 'section'; })) >= 2) { $walk($k); continue; }
            $open = mc_open($h, $k); $in = mc_inner($h, $k); $id = (string)mc_attr($open, 'id');
            $label = ''; if (preg_match('~<h([1-3])\b[^>]*>(.*?)</h\1>~si', $in, $m)) { $label = mc_words($m[2]); }
            if ($label === '') { $label = (string)mc_attr($open, 'aria-label'); } if ($label === '') { $label = mc_words($in); } if ($label === '') { $label = 'Picture or decoration'; }
            $cls = strtok((string)mc_attr($open, 'class'), ' ') ?: $k->tag; $key = $id !== '' ? $id : $cls; $seen[$key] = ($seen[$key] ?? 0) + 1; if ($seen[$key] > 1) { $key .= '-' . $seen[$key]; }
            $out[] = ['key' => $key, 'label' => mc_short($label, 64), 'node' => $k, 'g' => $box->id];
        }
    };
    $walk($main); return $out;
}

/** Finds what can be edited inside one section. Returns [node id => ['k' => key, 't' => [types]]] and the lists. */
function mc_items(string $h, McNode $sec): array {
    $it = []; $li = []; $n = []; $key = function (string $type, string $body) use (&$n) { $k = substr(md5($type . '|' . $body), 0, 8); $n[$k] = ($n[$k] ?? 0) + 1; return $n[$k] > 1 ? $k . '-' . $n[$k] : $k; };
    $blocky = function (McNode $x) use (&$blocky) { foreach ($x->kids as $k) { if (!isset(MC_INLINE[$k->tag])) { return true; } if ($k->tag !== 'svg' && $blocky($k)) { return true; } } return false; };
    $walk = function (McNode $x) use (&$walk, &$it, &$li, $key, $blocky, $h) {
        if (isset(MC_SKIP[$x->tag])) { return; }
        $open = mc_open($h, $x); if (mc_attr($open, 'aria-hidden') === 'true' && !preg_match('~<img~i', mc_inner($h, $x)) && $x->tag !== 'img') { return; }
        $add = function (string $t, string $body) use (&$it, $x, $key) { $it[$x->id][$t] = $key($t, $body); };
        if ($x->tag === 'img') { if (mc_attr($open, 'src')) { $add('img', $open); } return; }
        if (preg_match('~^[\w-]{11}$~', (string)mc_attr($open, 'data-yt'))) { $add('video', $open); }
        if (preg_match('~url\(~', (string)mc_attr($open, 'style'))) { $add('bg', $open); }
        if ($x->tag === 'a' && mc_attr($open, 'href') !== null) { $add('link', $open . mc_inner($h, $x)); }
        $p = $x->o; $words = ''; foreach ($x->kids as $k) { $words .= substr($h, $p, $k->s - $p); $p = $k->e; } $words .= substr($h, $p, $x->c - $p);
        if (trim(html_entity_decode($words), " \t\r\n\xc2\xa0") !== '' && !$blocky($x)) { $add('text', mc_inner($h, $x)); return; }
        $el = $x->kids; if (count($el) >= 2) {
            $sig = []; $ok = true; foreach ($el as $k) { $o = mc_open($h, $k); $sig[$k->tag . '.' . strtok((string)mc_attr($o, 'class'), ' ')] = 1; if (isset(MC_SKIP[$k->tag]) || in_array($k->tag, ['br', 'h1', 'h2', 'h3', 'p', 'button', 'section', 'dt', 'dd', 'b', 'span', 'small', 'i', 'img', 'source', 'col', 'th', 'td', 'tbody', 'thead'], true) || preg_match('~\srole="?tab~', $o) || (string)mc_attr($o, 'id') !== '') { $ok = false; break; } }
            if ($ok && count($sig) === 1 && !preg_match('~\sdata-(tq|pray|cms|ex)|role="?(tablist|group)~', $open)) { $li[$x->id] = $key('list', mc_inner($h, $x)); }
        }
        foreach ($x->kids as $k) { $walk($k); }
    };
    $walk($sec); return [$it, $li];
}

/** Text for the editing box: tags that carry design are numbered, so they come back exactly as they were. */
function mc_chip(string $inner): array {
    $orig = []; $svg = [];
    $x = preg_replace_callback('~<svg\b.*?</svg>~si', function ($m) use (&$svg) { $svg[] = $m[0]; return "\x01" . (count($svg) - 1) . "\x02"; }, (string)preg_replace('~<!--.*?-->~s', '', $inner));
    $x = preg_replace_callback('~<([a-zA-Z][\w-]*)((?:\s[^>]*)?)>~', function ($m) use (&$orig) {
        if (trim($m[2], " /") === '') { return '<' . strtolower($m[1]) . '>'; }
        $orig[] = $m[0]; $k = count($orig) - 1; $href = strtolower($m[1]) === 'a' ? ' href="' . lcc_e((string)mc_attr($m[0], 'href')) . '"' : ''; return '<' . strtolower($m[1]) . ' data-k="' . $k . '"' . $href . '>';
    }, (string)$x);
    $x = preg_replace_callback("~\x01(\d+)\x02~", function ($m) use (&$orig, $svg) { $orig[] = $svg[(int)$m[1]]; return '<span data-k="' . (count($orig) - 1) . '" data-s="1" contenteditable="false">◆</span>'; }, (string)$x);
    return [trim((string)preg_replace('/[ \t\r\n]+/', ' ', $x)), $orig];
}
function mc_href_ok(string $u): bool { return (bool)preg_match('~^(https?://[^\s"<>]+|mailto:[^\s"<>]+|tel:\+?[0-9]+|#[\w-]*|\./|[a-z0-9-]+\.html(\?[\w=&%.-]+)?(#[\w-]+)?|assets/[\w./-]+)$~i', $u); }
/** What came back from the editing box, made safe. Only numbered tags from the original, plus bold, italic, line breaks and links, survive. */
function mc_unchip(string $html, array $orig): string {
    $out = ''; $stack = []; $p = 0; $html = str_replace(["\0", "\x01", "\x02"], '', $html);
    $txt = function (string $t) { $t = str_replace(["\r", "\n", "\t"], ' ', html_entity_decode($t, ENT_QUOTES | ENT_HTML5, 'UTF-8')); return str_replace(["\u{a0}"], '&nbsp;', htmlspecialchars($t, ENT_NOQUOTES | ENT_SUBSTITUTE, 'UTF-8')); };
    while (preg_match('~<!--.*?-->|<(/?)([a-zA-Z][\w-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>~s', $html, $m, PREG_OFFSET_CAPTURE, $p)) {
        $out .= $txt(substr($html, $p, $m[0][1] - $p)); $p = $m[0][1] + strlen($m[0][0]); if (!isset($m[2])) { continue; } $tag = strtolower($m[2][0]);
        if ($m[1][0] === '/') { for ($i = count($stack) - 1; $i >= 0; $i--) { if ($stack[$i][0] === $tag) { while (count($stack) > $i) { $c = array_pop($stack); $out .= $c[1]; } break; } } continue; }
        if (in_array($tag, ['script', 'style', 'svg', 'iframe', 'object', 'textarea', 'template'], true)) { $q = stripos($html, '</' . $tag, $p); if ($q === false) { $p = strlen($html); break; } $g = strpos($html, '>', $q); $p = $g === false ? strlen($html) : $g + 1; continue; }
        if ($tag === 'br') { $out .= '<br>'; continue; }
        $k = mc_attr($m[0][0], 'data-k'); $o = $k !== null && ctype_digit($k) ? ($orig[(int)$k] ?? null) : null; $href = mc_attr($m[0][0], 'href');
        if ($o !== null && stripos($o, '<svg') === 0) { $out .= $o; $q = stripos($html, '</' . $tag, $p); if ($q !== false) { $g = strpos($html, '>', $q); $p = $g === false ? strlen($html) : $g + 1; } continue; }
        if ($o !== null && preg_match('~^<' . $tag . '\b~i', $o)) { if ($tag === 'a' && $href !== null && $href !== mc_attr($o, 'href') && mc_href_ok($href)) { $o = mc_set_attr($o, 'href', $href); } $out .= $o; $stack[] = [$tag, "</$tag>"]; continue; }
        if ($tag === 'a' && $href !== null && mc_href_ok($href)) { $out .= '<a href="' . lcc_e($href) . '"' . (preg_match('~^https?://~', $href) ? ' rel="noopener" target="_blank"' : '') . '>'; $stack[] = ['a', '</a>']; continue; }
        if (isset(MC_PLAIN[$tag]) || in_array($tag, ['span', 'small'], true)) { $t = ['strong' => 'b', 'em' => 'i'][$tag] ?? $tag; if (in_array($t, ['span'], true)) { $stack[] = [$tag, '']; continue; } $out .= "<$t>"; $stack[] = [$tag, "</$t>"]; continue; }
        if (in_array($tag, ['div', 'p'], true) && trim($out) !== '') { $out .= '<br>'; } $stack[] = [$tag, ''];
    }
    $out .= $txt(substr($html, $p)); while ($stack) { $c = array_pop($stack); $out .= $c[1]; }
    return trim((string)preg_replace('~(<br>\s*)+$~', '', $out));
}

/** src, srcset, width, height and description for a chosen picture. $im is a media record or a path. */
function mc_img_open(string $open, array $ed): string {
    $p = (string)($ed['src'] ?? '');
    if ($p !== '' && $p !== mc_attr($open, 'src') && ($i = mc_image_info($p))) {
        $open = mc_set_attr($open, 'src', $p); $open = mc_set_attr($open, 'srcset', $i['srcset'] ?: null); if (!$i['srcset']) { $open = mc_set_attr($open, 'sizes', null); }
        if (mc_attr($open, 'width') !== null || $i['w']) { $open = mc_set_attr(mc_set_attr($open, 'width', (string)$i['w']), 'height', (string)$i['h']); }
    }
    return isset($ed['alt']) ? mc_set_attr($open, 'alt', (string)$ed['alt']) : $open;
}
function mc_image_info(string $p): ?array {
    if (!preg_match('~^assets/[\w./-]+\.(webp|jpe?g|png|svg|gif)$~i', $p) || strpos($p, '..') !== false || !is_file(LCC_ROOT . '/' . $p)) { return null; }
    static $c = []; if (isset($c[$p])) { return $c[$p]; } $i = @getimagesize(LCC_ROOT . '/' . $p); $s = preg_replace('~\.webp$~', '-s.webp', $p); $set = '';
    if ($s !== $p && is_file(LCC_ROOT . '/' . $s) && ($j = @getimagesize(LCC_ROOT . '/' . $s)) && $i && $j[0] < $i[0]) { $set = "$s {$j[0]}w, $p {$i[0]}w"; }
    return $c[$p] = ['w' => $i ? $i[0] : 0, 'h' => $i ? $i[1] : 0, 'srcset' => $set];
}

/** The order of one box: the saved order, with sections the saved order does not know placed after the one they followed. */
function mc_order(array $base, array $saved, array $blocks): array {
    $keep = array_values(array_filter($saved, function ($k) use ($base, $blocks) { return in_array($k, $base, true) || isset($blocks[$k]); }));
    if (!$keep) { return $base; } foreach ($base as $i => $k) { if (in_array($k, $keep, true)) { continue; } $q = $i ? array_search($base[$i - 1], $keep, true) : false; array_splice($keep, $q === false ? 0 : $q + 1, 0, [$k]); }
    return $keep;
}

/**
 * Builds a page. $doc: meta{title,desc}, sec{key:{hide,items{key:{html|src,alt|href|id}},lists{key:{order[],copies n}}}}, order[], blocks{key:{type,...}}
 * $o: mark (adds the marks the editor uses), lost (filled with edits whose original has changed).
 */
function mc_render(string $h, array $doc, array &$o = []): string {
    $mark = !empty($o['mark']); $o['lost'] = []; $root = mc_parse($h); $main = mc_find($root, 'main'); if (!$main) { return $h; }
    if ($doc || $mark) {
        $S = mc_sections($h, $main); $boxes = []; foreach ($S as $x) { $boxes[$x['g']][$x['key']] = $x; } if (!$boxes) { $boxes[$main->id] = []; }
        $B = $doc['blocks'] ?? []; $flat = $doc['order'] ?? []; $first = array_key_first($boxes); $where = []; $g = $first;
        foreach ($flat as $k) { foreach ($boxes as $gi => $b) { if (isset($b[$k])) { $g = $gi; } } $where[$g][] = $k; }
        $emit = function (McNode $n) use (&$emit, $h, $boxes, $where, $B, $doc, $mark, &$o): string {
            if (!isset($boxes[$n->id])) { $r = ''; $p = $n->s; foreach ($n->kids as $k) { if (mc_has($k, $boxes)) { $r .= substr($h, $p, $k->s - $p) . $emit($k); $p = $k->e; } } return $r . substr($h, $p, $n->e - $p); }
            $box = $boxes[$n->id]; $r = substr($h, $n->s, $n->o - $n->s); $p = $n->o; $slot = []; $tail = '';
            foreach ($n->kids as $k) { $is = null; foreach ($box as $key => $x) { if ($x['node'] === $k) { $is = $key; } } $gap = substr($h, $p, $k->s - $p); $p = $k->e; if ($is !== null) { $slot[$is] = $gap; } elseif (mc_has($k, $boxes)) { $slot['~' . $k->id] = $gap; $box['~' . $k->id] = ['node' => $k, 'key' => '']; } else { $slot['~' . $k->id] = $gap; $box['~' . $k->id] = ['node' => $k, 'raw' => 1]; } }
            $tail = substr($h, $p, $n->e - $p);
            foreach (mc_order(array_keys($slot), $where[$n->id] ?? [], $B) as $k) {
                if (isset($B[$k])) { if (empty($B[$k]['hide']) || $mark) { $r .= "\n" . mc_block($k, $B[$k], $mark); } continue; }
                $x = $box[$k]; $r .= $slot[$k]; if (!empty($x['raw'])) { $r .= substr($h, $x['node']->s, $x['node']->e - $x['node']->s); continue; } if ($x['key'] === '') { $r .= $emit($x['node']); continue; }
                $ed = $doc['sec'][$k] ?? []; if (!empty($ed['hide']) && !$mark) { continue; } $r .= mc_section_html($h, $x['node'], $k, $ed, $mark, $o);
            }
            return $r . $tail;
        };
        $h = substr($h, 0, $main->s) . $emit($main) . substr($h, $main->e);
        foreach ($doc['sec'] ?? [] as $k => $ed) { $hit = false; foreach ($S as $x) { $hit = $hit || $x['key'] === $k; } if (!$hit && (!empty($ed['items']) || !empty($ed['lists']))) { $o['lost'][] = $k; } }
    }
    foreach (['title' => ['~(<title>)(.*?)(</title>)~s', '~(<meta property="og:title" content=")([^"]*)(")~'], 'desc' => ['~(<meta name="description" content=")([^"]*)(")~', '~(<meta property="og:description" content=")([^"]*)(")~']] as $k => $re) {
        if (($doc['meta'][$k] ?? '') !== '') { foreach ($re as $r) { $h = (string)preg_replace_callback($r, function ($m) use ($doc, $k) { return $m[1] . lcc_e($doc['meta'][$k]) . $m[3]; }, $h, 1); } }
    }
    return $h;
}
function mc_has(McNode $n, array $boxes): bool { if (isset($boxes[$n->id])) { return true; } foreach ($n->kids as $k) { if (mc_has($k, $boxes)) { return true; } } return false; }

function mc_section_html(string $h, McNode $sec, string $key, array $ed, bool $mark, array &$o): string {
    $I = $ed['items'] ?? []; $L = $ed['lists'] ?? []; if (!$I && !$L && !$mark) { return substr($h, $sec->s, $sec->e - $sec->s); }
    [$it, $li] = mc_items($h, $sec); $used = [];
    $go = function (McNode $n, string $pre) use (&$go, $h, $it, $li, $I, $L, $mark, $sec, $key, $ed, &$used): string {
        $open = substr($h, $n->s, $n->o - $n->s); $mine = $it[$n->id] ?? []; $val = [];
        foreach ($mine as $t => $k) { if (isset($I[$pre . $k])) { $val[$t] = $I[$pre . $k]; $used[$pre . $k] = 1; } }
        if (isset($val['img'])) { $open = mc_img_open($open, $val['img']); }
        if (isset($val['link']['href']) && mc_href_ok((string)$val['link']['href'])) { $open = mc_set_attr($open, 'href', (string)$val['link']['href']); if (preg_match('~^https?://~', $val['link']['href'])) { $open = mc_set_attr(mc_set_attr($open, 'rel', 'noopener'), 'target', '_blank'); } }
        if (isset($val['video']['id'])) { $open = mc_set_attr($open, 'data-yt', (string)$val['video']['id']); }
        if (isset($val['bg']['src']) && mc_image_info((string)$val['bg']['src'])) { $open = mc_set_attr($open, 'style', (string)preg_replace('~url\([^)]*\)~', 'url(' . $val['bg']['src'] . ')', (string)mc_attr($open, 'style'), 1)); }
        if ($mark && $mine) { $open = mc_set_attr($open, 'data-mci', $pre . implode(' ' . $pre, $mine)); }
        if ($n === $sec) { if ($mark) { $open = mc_set_attr($open, 'data-mcs', $key); if (!empty($ed['hide'])) { $open = mc_set_attr($open, 'data-mch', '1'); } } }
        if ($n->c === $n->o && $n->e === $n->o) { return $open; }
        $close = substr($h, $n->c, $n->e - $n->c);
        if (isset($val['text']['html'])) { return $open . mc_unchip((string)$val['text']['html'], mc_chip(mc_inner($h, $n))[1]) . $close; }
        if (!$n->kids) { return $open . substr($h, $n->o, $n->c - $n->o) . $close; }
        if (isset($li[$n->id], $L[$pre . $li[$n->id]])) {
            $lk = $pre . $li[$n->id]; $used[$lk] = 1; $kids = array_values($n->kids); $r = $open . substr($h, $n->o, $kids[0]->s - $n->o); $gap = substr($h, $kids[0]->e, $kids[1]->s - $kids[0]->e);
            foreach ($L[$lk]['order'] ?? [] as $ref) { if (!preg_match('~^(\d+)(?:\+(\d+))?$~', (string)$ref, $m) || !isset($kids[(int)$m[1]])) { continue; } $r .= $go($kids[(int)$m[1]], isset($m[2]) ? $pre . $li[$n->id] . '+' . $m[2] . '.' : $pre) . $gap; }
            return $r . substr($h, $kids[count($kids) - 1]->e, $n->c - $kids[count($kids) - 1]->e) . $close;
        }
        $r = $open; $p = $n->o; foreach ($n->kids as $k) { $r .= substr($h, $p, $k->s - $p) . $go($k, $pre); $p = $k->e; }
        return $r . substr($h, $p, $n->c - $p) . $close;
    };
    $out = $go($sec, ''); foreach ($I + $L as $k => $_) { if (!isset($used[$k])) { $o['lost'][] = $key; break; } } return $out;
}

/** What the editor shows for one section: fields in reading order, with repeated items grouped. */
function mc_model(string $h, McNode $sec, array $ed): array {
    [$it, $li] = mc_items($h, $sec); $I = $ed['items'] ?? []; $L = $ed['lists'] ?? [];
    $name = function (McNode $n) use ($h): string {
        $open = mc_open($h, $n); if (in_array($n->tag, ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'], true)) { return $n->tag === 'h1' ? 'Main heading' : ($n->tag === 'h2' ? 'Heading' : 'Small heading'); }
        if ($n->tag === 'a' || $n->tag === 'button') { return preg_match('~class="[^"]*\bbtn~', $open) || $n->tag === 'button' ? 'Button' : 'Link'; }
        return ['p' => 'Paragraph', 'figcaption' => 'Caption', 'blockquote' => 'Quotation', 'li' => 'Line', 'small' => 'Small text', 'time' => 'Date', 'cite' => 'Source', 'label' => 'Label', 'summary' => 'Question', 'dt' => 'Name', 'dd' => 'Detail'][$n->tag] ?? 'Words';
    };
    $go = function (McNode $n, string $pre) use (&$go, $h, $it, $li, $I, $L, $name): array {
        $f = []; $open = mc_open($h, $n);
        foreach ($it[$n->id] ?? [] as $t => $k) {
            $v = $I[$pre . $k] ?? null; $x = ['k' => $pre . $k, 't' => $t, 'label' => $name($n), 'set' => $v !== null];
            if ($t === 'text') { $x['was'] = mc_chip(mc_inner($h, $n))[0]; $x['v'] = $v['html'] ?? $x['was']; }
            if ($t === 'img') { $x['label'] = 'Photograph'; $x['was'] = ['src' => (string)mc_attr($open, 'src'), 'alt' => (string)mc_attr($open, 'alt')]; $x['v'] = ($v ?? []) + $x['was']; }
            if ($t === 'bg') { preg_match('~url\(["\']?([^)"\']+)~', (string)mc_attr($open, 'style'), $m); $x['label'] = 'Background photograph'; $x['was'] = ['src' => $m[1] ?? '']; $x['v'] = ($v ?? []) + $x['was']; }
            if ($t === 'link') { $x['label'] = 'Goes to'; $x['was'] = (string)mc_attr($open, 'href'); $x['v'] = $v['href'] ?? $x['was']; $x['of'] = mc_short(mc_words(mc_inner($h, $n)) ?: (string)mc_attr($open, 'aria-label'), 40); }
            if ($t === 'video') { $x['label'] = 'YouTube video'; $x['was'] = (string)mc_attr($open, 'data-yt'); $x['v'] = $v['id'] ?? $x['was']; }
            $f[] = $x;
        }
        if (isset($it[$n->id]['text'])) { return $f; }
        if (isset($li[$n->id])) {
            $lk = $pre . $li[$n->id]; $kids = array_values($n->kids); $order = $L[$lk]['order'] ?? array_map('strval', array_keys($kids)); $rows = [];
            foreach (array_keys($kids) as $i) { $rows[(string)$i] = $go($kids[$i], $pre); }
            foreach ($order as $r) { if (preg_match('~^(\d+)\+(\d+)$~', (string)$r, $m) && isset($kids[(int)$m[1]])) { $rows[$r] = $go($kids[(int)$m[1]], $lk . '+' . $m[2] . '.'); } }
            if (array_filter($rows)) { $f[] = ['k' => $lk, 't' => 'list', 'order' => array_map('strval', $order), 'n' => count($kids), 'rows' => $rows]; return $f; }
        }
        foreach ($n->kids as $k) { $f = array_merge($f, $go($k, $pre)); } return $f;
    };
    return $go($sec, '');
}
