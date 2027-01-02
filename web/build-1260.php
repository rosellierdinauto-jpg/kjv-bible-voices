<?php
// Builds KJV Holy Bible 1.26.0 from the 1.25.0 file already here, checks it, puts it in place and removes itself.
set_time_limit(600); ini_set('memory_limit','512M'); header('Content-Type: text/plain'); header('Cache-Control: no-store');
$apk=__DIR__.'/download/KJV-Holy-Bible.apk'; $tmp=__DIR__.'/download/new-1260.part';
$bits=array_map(fn($i)=>__DIR__."/kjv1260-$i.bin",range(0,8-1));
$done=function() use($bits,$tmp){ foreach($bits as $b) @unlink($b); @unlink($tmp); @unlink(__FILE__); };
$lock=fopen(__FILE__,'r'); if(!flock($lock,LOCK_EX|LOCK_NB)) exit('already working');
$now=hash_file('sha256',$apk);
if($now==='b931f293de8a59c9e9f06da55d72f4cc05c38934295493b859ff97044d64e3ed'){ $done(); exit('already 1.26.0'); }
if($now!=='1fbd696e6e55d727c4ad81860675a02a9eb2a9c2888e17b6bcdab295d0ff303f') exit('unexpected file, nothing changed');
$z=''; foreach($bits as $b){ $t=@file_get_contents($b); if($t===false) exit('a part is missing'); $z.=$t; }
if(hash('sha256',$z)!=='73ad36576a1b53f673038f28aa87442ec95402a7940d2adca186ffd9bc701837') exit('the parts are not right');
$h=unpack('V3',substr($z,0,12)); $o=gzinflate(substr($z,12,$h[1])); $x=gzinflate(substr($z,12+$h[1],$h[2])); $l=gzinflate(substr($z,12+$h[1]+$h[2],$h[3])); unset($z);
$in=fopen($apk,'rb'); $out=fopen($tmp,'wb'); $p=$q=0;
for($i=0,$e=strlen($o);$i<$e;$i+=9){ $r=unpack('Ct/Vo/Vn',$o,$i); $n=$r['n'];
 if($r['t']===1){ fwrite($out,substr($l,$q,$n)); $q+=$n; continue; }
 fseek($in,$r['o']);
 if($r['t']===0) stream_copy_to_stream($in,$out,$n);
 else { $d=stream_get_contents($in,$n); fwrite($out,$d ^ substr($x,$p,$n)); $p+=$n; } }
fclose($in); fclose($out);
if(hash_file('sha256',$tmp)!=='b931f293de8a59c9e9f06da55d72f4cc05c38934295493b859ff97044d64e3ed'){ @unlink($tmp); exit('the new file is not right, nothing changed'); }
rename($tmp,$apk); chmod($apk,0644); $done(); echo 'done ',filesize($apk);
