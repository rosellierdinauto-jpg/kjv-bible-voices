<?php
// Puts 1.26.0 on the pages, changing only these words, so that nothing else on them is lost. Removes itself.
header('Content-Type: text/plain'); header('Cache-Control: no-store');
if (hash_file('sha256', __DIR__ . '/download/KJV-Holy-Bible.apk') !== 'b931f293de8a59c9e9f06da55d72f4cc05c38934295493b859ff97044d64e3ed') exit('the app is not here yet');
$old = '<li>The KJV beside other Bible versions: ask the helper what they leave out or change, verse by verse</li>';
$new = $old . "\n        <li>Bible films: David and Goliath, and Ruth and Naomi, with more to come</li>";
foreach (['/../index.html', '/../bible-app/index.html', '/index.html', '/count.php'] as $f) {
    $s = file_get_contents(__DIR__ . $f); $t = str_replace(['1.25.0', 'v=1250'], ['1.26.0', 'v=1260'], $s);
    if (!str_contains($t, 'Bible films: David')) $t = str_replace($old, $new, $t);
    if ($t !== $s) { file_put_contents(__DIR__ . "$f.new", $t); rename(__DIR__ . "$f.new", __DIR__ . $f); }
    echo $f, ' ', $t !== $s ? 'changed' : 'same', ' ', substr_count($t, '1260') + substr_count($t, '1.26.0'), "\n";
}
file_put_contents(__DIR__ . '/version.json', base64_decode('ewogICJ3ZWJzaXRlIjogewogICAgImJ1aWxkIjogNzUsCiAgICAidmVyc2lvbiI6ICIxLjI2LjAiLAogICAgIm5vdGUiOiAiQmlibGUgZmlsbXM6IERhdmlkIGFuZCBHb2xpYXRoLCBhbmQgUnV0aCBhbmQgTmFvbWksIGFyZSBub3cgcmVhbCBhbmltYXRlZCBmaWxtcyB3aXRoIHNwZWFraW5nIHBlb3BsZS4gTmV3IGZpbG1zIHdpbGwgam9pbiB0aGVtIGJ5IHRoZW1zZWx2ZXMuIgogIH0sCiAgInBsYXkiOiB7CiAgICAiYnVpbGQiOiAwLAogICAgInZlcnNpb24iOiAiIiwKICAgICJub3RlIjogIiIKICB9Cn0K'));
@unlink(__FILE__); echo 'done';
