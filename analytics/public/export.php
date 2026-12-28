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
            if ($kind==='channels' && ($n<5 || count($groups[$kind])>=10)) {
                $other+=$n;
                continue;
            }
            $groups[$kind][]=[$kind==='channels'?($channels[$label]??'Other sources'):(preg_match('/^[a-z]{2}$/D',(string)$label)?strtoupper($label):'Unknown'),$n];
        }
        if ($other>0) $groups[$kind][]=['Other or grouped', $other];
    }
    $pages = $db->prepare(
        'SELECT a.name, COUNT(*) AS views FROM matomo_log_link_visit_action l
         JOIN matomo_log_action a ON a.idaction=l.idaction_url AND a.type=1
         WHERE l.idsite=1 AND l.server_time>=? AND l.server_time<?
         GROUP BY a.name ORDER BY views DESC, a.name LIMIT 10'
    );
    $dates = [$boundary($start), $boundary($today)];
    $pages->execute($dates);
    $groups['pages'] = [];
    foreach ($pages as $page) {
        $path = parse_url('https://' . preg_replace('~^https?://~i', '', $page['name']), PHP_URL_PATH);
        if (is_string($path) && str_starts_with($path, '/new/')) {
            $groups['pages'][] = [$path, (int)$page['views']];
        }
    }
    $towns = $db->prepare(
        'SELECT location_city, location_country, COUNT(*) AS visits FROM matomo_log_visit
         WHERE idsite=1 AND visit_first_action_time>=? AND visit_first_action_time<?
         GROUP BY location_city, location_country ORDER BY visits DESC'
    );
    $towns->execute($dates);
    $groups['towns'] = [];
    $other = 0;
    foreach ($towns as $town) {
        $count = (int)$town['visits'];
        if (!$town['location_city']) {
            $other += $count;
            continue;
        }
        $groups['towns'][] = [$town['location_city'], $count, strtoupper($town['location_country'] ?? '')];
    }
    if ($other>0) $groups['towns'][] = ['Other or unknown', $other];
    $searches = $db->prepare(
        'SELECT COUNT(*) AS searches, COALESCE(SUM(l.search_count=0),0) AS empty_searches
         FROM matomo_log_link_visit_action l
         JOIN matomo_log_action a ON a.idaction=l.idaction_name AND a.type=8
         WHERE l.idsite=1 AND l.server_time>=? AND l.server_time<?'
    );
    $searches->execute($dates);
    $search = $searches->fetch(PDO::FETCH_ASSOC);
    $groups['searches'] = (int)$search['searches'];
    $groups['emptySearches'] = (int)$search['empty_searches'];
    // An explicit list keeps names, addresses and other free text out of the public file.
    $topics = [
        'Clapdale','Tresviso','Borrowdale','Patterdale','Lancaster','Yorkshire','Derbyshire',
        'Spain','France','Austria','Chartreuse','Picos','Caving','Speleology','Songbook',
        'The Sun','Newsletters','Photos','Expeditions','Club history','Reports','Events',
        'Gaping Gill','Ease Gill','Leck Fell','Ingleborough','White Scar Cave','Mulu',
        'Caving maps','Cave surveying','Rawhead Christmas','Lancaster University',
    ];
    for ($year=1960; $year<=(int)$today->format('Y'); $year++) $topics[]=(string)$year;
    $labels = array_combine(array_map('strtolower',$topics),$topics);
    $keywords = $db->prepare(
        'SELECT LOWER(TRIM(a.name)) AS term, COUNT(*) AS searches
         FROM matomo_log_link_visit_action l
         JOIN matomo_log_action a ON a.idaction=l.idaction_name AND a.type=8
         WHERE l.idsite=1 AND l.server_time>=? AND l.server_time<?
         GROUP BY LOWER(TRIM(a.name)) HAVING COUNT(*)>=3
         ORDER BY searches DESC, term'
    );
    $keywords->execute($dates);
    $groups['popularSearches'] = [];
    foreach ($keywords as $row) {
        if (!isset($labels[$row['term']])) continue;
        $groups['popularSearches'][] = [$labels[$row['term']],(int)$row['searches']];
        if (count($groups['popularSearches'])===10) break;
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
    if (in_array('--once', $argv, true) || !is_file($target) || filemtime($target)<$cutoff->getTimestamp()) {
        try {
            exportTraffic($cutoff->setTime(0,0),$utc,$target);
        } catch (Throwable $error) {
            if (in_array('--once', $argv, true)) exit(1);
            fwrite(STDERR,'Traffic export failed: '.get_class($error).PHP_EOL);
        }
    }
    if (in_array('--once', $argv, true)) break;
    sleep(60);
}
