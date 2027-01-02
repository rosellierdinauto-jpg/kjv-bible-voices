<?php
// Puts the film player on the stories page. Changes only these words. Removes itself.
header('Content-Type: text/plain'); header('Cache-Control: no-store');
$js = __DIR__ . '/app-4.js'; if (hash_file('sha256', $js) !== 'c5eecec30c89077ec813fce2f4ca2c1c34b510da9a896af4cb78b7b35be77043') exit('player not here');
$p = __DIR__ . '/index.html'; $s = file_get_contents($p); $t = $s;
$cin = '<style>#cin{position:fixed;inset:0;background:#000;color:#fff;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}#cin div{display:flex;gap:8px;align-items:center;padding:8px 10px}#mt{flex:1;font-weight:800;font-size:18px;line-height:1.2;padding-left:6px}#mv{flex:1;min-height:0;width:100%;object-fit:contain;background:#000}</style>
<div id="cin" hidden><div><span id="mt"></span><button id="ms">Share</button><button id="mx" aria-label="Close film">✕</button></div><video id="mv" controls playsinline preload="auto"></video></div>
';
if (!str_contains($t, 'id="cin"')) $t = str_replace('<div id="play"', $cin . '<div id="play"', $t, $n);
$t = preg_replace('/src="(app\.js)(\?v=\d+)?"/', 'src="app.js?v=4"', $t, 1, $k);
if (substr_count($t, 'id="cin"') !== 1 || substr_count($t, 'app.js?v=4') !== 1) exit('the page is not as expected');
rename($js, __DIR__ . '/app.js'); file_put_contents("$p.new", $t); rename("$p.new", $p); @unlink(__FILE__); echo 'done';
