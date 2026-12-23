<?php
namespace Piwik\Plugins\SlugsTraffic\Widgets;
use Piwik\API\Request;
use Piwik\Widget\WidgetConfig;
use Piwik\Piwik;

class Traffic extends \Piwik\Widget\Widget {
    public static function configure(WidgetConfig $config) {
        $config->setCategoryId('General_Visitors');
        $config->setName('SLUGS traffic · last 30 days');
        $config->setIsWide();
    }

    private function bars($title, $rows, $color) {
        $max = max(1, max($rows ?: [0]));
        $out = '<section style="padding:14px;min-width:0"><h3>'. $title .'</h3>';
        if (!$rows) $out .= '<p>No visits recorded for this report yet.</p>';
        foreach ($rows as $label => $value) {
            $label = htmlspecialchars((string)$label, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
            $width = round(100*$value/$max, 2);
            $out .= '<div style="display:grid;grid-template-columns:38% 1fr auto;gap:10px;align-items:center;padding:5px 0">
            <span style="overflow-wrap:anywhere">'.$label.'</span><div style="background:#899aab22;border-radius:3px">
            <div style="background:'.$color.';width:'.$width.'%;height:14px;border-radius:3px"></div></div>
            <strong>'.number_format($value).'</strong></div>';
        }
        return $out.'</section>';
    }

    public function render() {
        Piwik::checkUserHasViewAccess(1);
        $today = new \DateTimeImmutable('today', new \DateTimeZone('Europe/London'));
        $start = $today->modify('-29 days');
        $dates = $start->format('Y-m-d').','.$today->format('Y-m-d');
        $params = ['idSite'=>1, 'date'=>$dates, 'filter_limit'=>-1, 'segment'=>''];
        $series = Request::processRequest('VisitsSummary.get', $params+['period'=>'day','columns'=>'nb_visits'], []);
        $daily = [];
        foreach ($series->getDataTables() as $date=>$table) {
            $daily[$date] = (int)($table->getColumn('nb_visits')[0] ?? 0);
        }
        $max = max(1, max($daily ?: [0]));
        $html = '<div style="padding:16px;text-align:left;font-variant-numeric:tabular-nums">
        <p>Rolling 30 days · '.$start->format('j M Y').' – '.$today->format('j M Y').' · London time · All visits</p>
        <h2>'.number_format(array_sum($daily)).(array_sum($daily)===1?' visit':' visits').' &nbsp; · &nbsp; '.end($daily).' today</h2>
        <h3>Daily visits</h3><div style="display:flex;gap:4px;overflow-x:auto;padding-bottom:12px">';
        foreach ($daily as $date=>$value) {
            $d = new \DateTimeImmutable($date);
            $height = round(145*$value/$max,2);
            $html .= '<div title="'.$d->format('j M Y').' · '.$value.' visits" style="flex:1;min-width:25px;text-align:center">
            <div style="height:175px;display:flex;justify-content:end;flex-direction:column"><strong>'.$value.'</strong>
            <div style="height:'.$height.'px;background:#167970;border-radius:3px 3px 0 0"></div></div>
            <div style="border-top:1px solid #aaa;font-size:11px">'.$d->format('j').'<br>'.$d->format('M').'</div></div>';
        }
        $html .= '</div>';
        if ($start->format('Y-m-d') < '2026-12-23') {
            $html .= '<p>Tracking began on 23 Dec 2026. Earlier days have no recorded data.</p>';
        }
        $html .= '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr))">';
        foreach (['Referrers.getReferrerType'=>['Visits by channel','#246499'],
                  'UserCountry.getCountry'=>['Visits by country','#167970'],
                  'Referrers.getWebsites'=>['Referring websites','#246499'],
                  'UserCountry.getCity'=>['Visits by city','#167970']] as $api=>[$title,$color]) {
            $report = Request::processRequest($api, $params+['period'=>'range'], []);
            $rows = [];
            foreach ($report->getRows() as $row) {
                $label = (string)$row->getColumn('label') ?: 'Unknown';
                $rows[$label] = ($rows[$label] ?? 0) + (int)$row->getColumn('nb_visits');
            }
            arsort($rows);
            $html .= $this->bars($title,array_slice($rows,0,10,true),$color);
        }
        return $html.'</div><p>Top 10 per report. Each chart uses its own scale. Locations are approximate. Direct visits include unknown referrers.</p></div>';
    }
}
