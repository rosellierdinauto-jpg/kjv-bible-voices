<?php
// Collects new Bible films from our own public project. Only pictures, films and their list, each checked against the list. Nobody can send it anything.
set_time_limit(150); header('Content-Type: text/plain'); header('Cache-Control: no-store'); header('X-Robots-Tag: noindex');
const FROM = 'https://raw.githubusercontent.com/rosellierdinauto-jpg/kjv-bible-voices/main/movies/';
$lock = fopen(__DIR__ . '/.lock', 'c'); if (!flock($lock, LOCK_EX | LOCK_NB)) exit('already working');
if (time() - (int) @filemtime(__DIR__ . '/.last') < 60) exit('looked a moment ago'); touch(__DIR__ . '/.last');
function fetch(string $name, int $max): ?string {
    $part = __DIR__ . '/.part'; $f = fopen($part, 'wb'); $n = 0; $c = curl_init(FROM . $name);
    curl_setopt_array($c, [CURLOPT_PROTOCOLS => CURLPROTO_HTTPS, CURLOPT_FAILONERROR => true, CURLOPT_CONNECTTIMEOUT => 15, CURLOPT_TIMEOUT => 100,
        CURLOPT_WRITEFUNCTION => function ($c, $d) use ($f, &$n, $max) { $n += strlen($d); return $n > $max ? 0 : fwrite($f, $d); }]);
    $ok = curl_exec($c); curl_close($c); fclose($f); return $ok === true ? $part : null;
}
if (!($p = fetch('list.json', 2000000))) exit('the list could not be had');
$text = file_get_contents($p); $all = json_decode($text, true); if (!is_array($all) || !array_is_list($all)) exit('the list is not right');
$start = time(); $new = 0;
foreach ($all as $m) {
    if (!preg_match('/^[a-z0-9-]{1,60}$/D', $m['id'] ?? '') || !is_int($m['v'] ?? null) || $m['v'] < 1) exit('odd name');
    foreach (['jpg' => [$m['p'] ?? '', 1000000], 'mp4' => [$m['m'] ?? '', 90000000]] as $e => [$sha, $max]) {
        $to = __DIR__ . "/{$m['id']}-{$m['v']}.$e"; if (is_file($to)) continue;
        if (time() - $start > 45) exit("$new new, more to come");
        $q = fetch(basename($to), $max); if (!$q || hash_file('sha256', $q) !== $sha) { @unlink(__DIR__ . '/.part'); exit("$new new, wrong: " . basename($to)); }
        rename($q, $to); $new++;
    }
}
file_put_contents(__DIR__ . '/list.new', $text); rename(__DIR__ . '/list.new', __DIR__ . '/list.json'); @unlink(__DIR__ . '/.part');
echo "$new new, ", count($all), ' films, ALL HERE';
