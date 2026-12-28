<?php
declare(strict_types=1);

$zone = new DateTimeZone('Europe/London');
$utc = new DateTimeZone('UTC');
$target = '/output/traffic.json';
function exportTraffic(DateTimeImmutable $today, DateTimeZone $utc, string $target): void
{
    $db = new PDO('mysql:host=db;dbname=matomo;charset=utf8mb4', 'matomo', getenv('SLUGS_DB_PASSWORD'), [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_EMULATE_PREPARES => false
    ]);
    $start = $today->modify('-30 days');
    $boundary = static fn(DateTimeImmutable $day): string => $day->setTimezone($utc)->format('Y-m-d H:i:s');
    $counts = $db->prepare('SELECT COUNT(*) FROM matomo_log_visit WHERE idsite=1 AND visit_first_action_time>=? AND visit_first_action_time<?');
    $daily = [];
    for ($day=$start; $day<$today; $day=$next) {
        $next=$day->modify('+1 day');
        $counts->execute([$boundary($day),$boundary($next)]);
        $daily[] = [$day->format('Y-m-d'),(int)$counts->fetchColumn()];
    }
    $groups = [];
    $channels = [1=>'Direct or unknown',2=>'Search engines',3=>'Referring websites',6=>'Campaigns',7=>'Social networks',8=>'AI assistants'];
    foreach (['channels'=>'referer_type','countries'=>'location_country'] as $kind=>$column) {
        $query=$db->prepare("SELECT $column AS label,COUNT(*) AS visits FROM matomo_log_visit WHERE idsite=1 AND visit_first_action_time>=? AND visit_first_action_time<? GROUP BY $column ORDER BY visits DESC");
        $query->execute([$boundary($start),$boundary($today)]);
        $groups[$kind]=[];
        $other=0;
        foreach ($query as $row) {
            $n=(int)$row['visits'];
            $label=$row['label'];
            if ($n<5 || count($groups[$kind])>=10) {
                $other+=$n;
                continue;
            }
            $groups[$kind][]=[$kind==='channels'?($channels[$label]??'Other sources'):(preg_match('/^[a-z]{2}$/D',(string)$label)?strtoupper($label):'Unknown'),$n];
        }
        if ($other>0) $groups[$kind][]=['Other or grouped', $other];
    }
    $data=['through'=>$today->modify('-1 day')->format('Y-m-d'),'daily'=>$daily]+$groups;
    $tmp=tempnam(dirname($target), '.traffic-');
    if (!$tmp) throw new RuntimeException('Cannot create output file');
    try {
        if (file_put_contents($tmp,json_encode($data,JSON_THROW_ON_ERROR))===false ||
            !chmod($tmp,0644) || !rename($tmp,$target)) {
            throw new RuntimeException('Cannot publish report');
        }
    } finally {
        if (is_file($tmp)) unlink($tmp);
    }
    echo 'Published through '.$data['through'].PHP_EOL;
}

while (true) {
    $now=new DateTimeImmutable('now',$zone);
    $cutoff=$now->setTime(2,0);
    if ($now<$cutoff) $cutoff=$cutoff->modify('-1 day');
    clearstatcache(true,$target);
    if (!is_file($target) || filemtime($target)<$cutoff->getTimestamp()) {
        try {
            exportTraffic($cutoff->setTime(0,0),$utc,$target);
        } catch (Throwable $error) {
            fwrite(STDERR,'Traffic export failed: '.get_class($error).PHP_EOL);
        }
    }
    sleep(60);
}
