<?php
// The couple's private film page (design: "Private film page" on the canvas).
// Lists every film in their Dropbox folder with its length and size, plays it here and downloads it.
// Films play straight from Dropbox through 4-hour links, so the real Dropbox address is never shown.
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/dropbox.php';
header('X-Robots-Tag: noindex, nofollow');
header('Referrer-Policy: no-referrer');

$ref = (string)($_GET['r'] ?? $_POST['r'] ?? '');
$tok = (string)($_GET['t'] ?? $_POST['t'] ?? '');
$slug = (string)($_GET['s'] ?? '');
if ($slug !== '') { $o = order_by_slug($slug); if ($o) { $ref = $o['ref']; $tok = $o['token']; } }
else $o = order_load($ref);
if (!$o || empty($o['token']) || !hash_equals($o['token'], $tok)) {
    http_response_code(404);
    film_page('Film not found', '', '<p>We couldn\'t find that film. Please use the button in your email, or reply to it and we\'ll help.</p>');
    exit;
}
$released = ($o['status'] ?? '') === 'delivered' && !empty($o['delivered_at']);

$names = $o['names'][0] . ' and ' . $o['names'][1];
$until = download_until($o);
$chUntil = changes_until($o);
$self = film_link($o) . (strpos(film_link($o), '?') === false ? '?' : '&') . 'x=1';


$gone = !empty($o['films_at']) && time() > $until;
$films = [];
if (!$gone) {
    $list = dbx_films(dbx_order_folder($o));
    if ($list !== null) $list = films_ordered($o, $list);
    if ($list === null) $list = $o['films_cache'] ?? []; // Dropbox busy: use the last list we had
    else { $o['films_cache'] = $list; }
    $links = $o['links'] ?? [];
    foreach ($list as $f) {
        $l = $links[$f['path']] ?? null;
        if (!$l || $l['exp'] < time()) {
            $url = dbx_temp_link($f['path']);
            if ($url !== '') { $l = ['url' => $url, 'exp' => time() + 3 * 3600]; $links[$f['path']] = $l; }
        }
        if ($l) $films[] = $f + ['url' => $l['url']];
    }
    $o['links'] = $links;
    if ($films && empty($o['films_at'])) $o['films_at'] = date('c');
    order_save($o);
}

$body = '';
if ($gone) {
    $body .= '<div class="still"><span>Downloads closed on ' . h(uk_date($until)) . '</span></div>'
      . '<h1>' . h($names) . '</h1><p class="lead">This page has now closed. If you need a copy of your film, reply to your film email.</p>';
} elseif (!$films) {
    // No films in Dropbox yet: the page waits for them.
    $body .= '<div class="still soon"><span>Your film will play here</span></div>'
      . '<h1 class="top">' . h($names) . '</h1>'
      . '<p class="lead">We\'re making your film now. We\'ll email you as soon as it\'s ready to watch here.</p>';
} else {
    $first = $films[0];
    $body .= '<video id="player" class="player" controls playsinline preload="metadata" src="' . h($first['url']) . '#t=0.1"></video>'
      . '<p class="now">Now playing: <b id="nowname">' . h(film_label($o, $first)) . '</b></p>'
      . '<div class="cols"><div class="main"><h1>' . h($names) . '</h1>'
      . '<h2>' . (count($films) > 1 ? 'Your ' . count($films) . ' films' : 'Your film') . '</h2><ul class="films">';
    $total = 0;
    foreach ($films as $i => $f) {
        $total += $f['size'];
        $body .= '<li data-src="' . h($f['url']) . '" data-name="' . h(film_label($o, $f)) . '"' . ($i === 0 ? ' class="on"' : '') . '>'
          . '<div class="fi"><b>' . h(film_label($o, $f)) . '</b><span><i class="len">Length …</i> · ' . h(nice_size($f['size'])) . ' · MP4</span></div>'
          . '<div class="fb"><button type="button" class="play">Play</button>'
          . '<a class="dl" href="' . h($f['url']) . '" download="' . h($f['name']) . '"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1 V11 M3.5 6.5 L8 11 L12.5 6.5 M2 15 H14" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>Download</a></div></li>';
    }
    $body .= '</ul>'
      . (count($films) > 1 ? '<p class="small">' . count($films) . ' films, ' . h(nice_size($total)) . ' in all. Download each one to keep it.</p>' : '')
      . '<p class="small">On an iPhone, if the film opens instead of saving, tap Share, then Save Video.</p></div>'
      . '<dl class="dates"><div><dt>Files stored and downloadable until</dt><dd>' . h(uk_date($until)) . '</dd></div></dl></div>';

}
$body .= '<p class="foot">' . ($films ? 'Please keep a copy of your film somewhere safe. ' : '') . 'Any questions? ' . ($films ? 'Reply to your film email, or w' : 'W') . 'rite to <a href="mailto:' . h($CFG['to_email']) . '">' . h($CFG['to_email']) . '</a>.</p>';

film_page('Your wedding film', $names, $body);

function film_page($title, $names, $body) {
    echo '<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      . ($names ? '<meta name="description" content="' . h($names) . '\'s wedding film, made from the day\'s content clips and edited into one film to watch and keep."><meta property="og:title" content="' . h($names) . ' · Wedding film"><meta property="og:description" content="' . h($names) . '\'s wedding film, made from the day\'s content clips and edited into one film to watch and keep."><meta property="og:image" content="https://contentedit.co.uk/assets/og-image.png"><meta property="og:site_name" content="The Content Edit">' : '')
      . '<meta name="robots" content="noindex,nofollow"><title>' . h($title) . ($names ? ' · ' . h($names) : '') . ' · The Content Edit</title><link rel="icon" href="/favicon.svg">'
      . '<style>
@font-face{font-family:"Cormorant Garamond";font-weight:500;font-display:swap;src:url(/assets/fonts/cormorant-garamond-latin-500-normal.woff2) format("woff2")}
@font-face{font-family:"Cormorant Garamond";font-weight:500;font-style:italic;font-display:swap;src:url(/assets/fonts/cormorant-garamond-latin-500-italic.woff2) format("woff2")}
@font-face{font-family:Jost;font-weight:300;font-display:swap;src:url(/assets/fonts/jost-latin-300-normal.woff2) format("woff2")}
@font-face{font-family:Jost;font-weight:400;font-display:swap;src:url(/assets/fonts/jost-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Jost;font-weight:500;font-display:swap;src:url(/assets/fonts/jost-latin-500-normal.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#FBF7F2;color:#2E2624;font:400 17px/1.7 Jost,Helvetica,Arial,sans-serif}
a{color:#2E2624}a:hover{color:#A06D61}
a:focus-visible,button:focus-visible,summary:focus-visible,textarea:focus-visible{outline:2px solid #2E2624;outline-offset:3px}
header{border-bottom:1px solid #E6D6CF;padding:20px 24px;text-align:center}
.logo{display:inline-flex;align-items:center;gap:12px;font:500 26px/1 "Cormorant Garamond",Georgia,serif;color:#2E2624;text-decoration:none}
.logo i{font-style:italic}.logo svg{flex:none}
main{max-width:1160px;margin:0 auto;padding:40px 24px 64px}
.player,.still{display:block;width:100%;aspect-ratio:16/9;background:#2E2624;border-radius:12px}
.still{display:flex;align-items:center;justify-content:center;text-align:center;padding:24px}
.still span{font:500 clamp(24px,3vw,36px)/1.2 "Cormorant Garamond",Georgia,serif;font-style:italic;color:#EBD5CF}
.now{margin:14px 0 0;font-size:13px;letter-spacing:.24em;text-transform:uppercase;color:#6B5E58}.now b{font-weight:500;color:#2E2624}
h1{font:500 clamp(44px,7vw,84px)/1.06 "Cormorant Garamond",Georgia,serif;margin:0;overflow-wrap:anywhere}
h2{font:500 clamp(26px,3vw,34px)/1.2 "Cormorant Garamond",Georgia,serif;margin:40px 0 10px}
.lead{font-size:19px;font-weight:300;color:#6B5E58;max-width:34em;margin:18px 0 0}
.cols{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:48px;margin-top:48px;align-items:start}
@media (max-width:820px){.cols{grid-template-columns:1fr;gap:32px}}
.films{list-style:none;margin:0;padding:0}
.films li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;padding:18px 0;border-top:1px solid #E6D6CF}
.films li:last-child{border-bottom:1px solid #E6D6CF}
.fi b{display:block;font:600 24px/1.25 "Cormorant Garamond",Georgia,serif}.fi span{display:block;font-size:15px;color:#6B5E58}.fi i{font-style:normal}
.films li.on .fi b{color:#A06D61}
.fb{display:flex;gap:10px;flex-wrap:wrap}
.play,.dl{display:inline-flex;align-items:center;justify-content:center;gap:9px;min-height:46px;padding:10px 22px;border-radius:999px;font:500 13px/1.2 Jost,Helvetica,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;cursor:pointer;text-decoration:none}
.play{border:1px solid #2E2624;background:transparent;color:#2E2624}.play:hover{background:#2E2624;color:#FBF7F2}
.dl{border:1px solid #2E2624;background:#2E2624;color:#FBF7F2}.dl:hover{background:#4A3E3B;color:#FBF7F2}
.small{font-size:15px;color:#6B5E58;margin:14px 0 0}
.dates{margin:0;background:#F5E9E5;border-radius:14px;padding:28px}
.dates dt{font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:#6B5E58}
.dates dd{margin:8px 0 0;font:500 30px/1.2 "Cormorant Garamond",Georgia,serif}
.hp{position:absolute;left:-9999px}
.top{margin-top:48px}
.foot{margin:56px 0 0;padding-top:24px;border-top:1px solid #E6D6CF;font-size:15px;color:#6B5E58}
</style></head><body><header><a class="logo" href="/" aria-label="The Content Edit"><svg width="40" height="40" viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="28.5" fill="none" stroke="#A06D61" stroke-width="1.2"/><circle cx="30" cy="30" r="24.5" fill="none" stroke="#A06D61" stroke-width="0.6"/><text x="30" y="37" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-size="21" fill="#2E2624">CE</text></svg><span>The Content <i>Edit</i></span></a></header><main>' . $body . '</main>'
      . '<script>
(function(){
 var p=document.getElementById("player"); if(!p) return;
 var rows=[].slice.call(document.querySelectorAll(".films li"));
 function fmt(s){s=Math.round(s);var h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return (h?h+" hr "+m+" min":m?m+" min "+(x<10?"0":"")+x+" sec":x+" sec");}
 rows.forEach(function(li){
  var v=document.createElement("video");v.preload="metadata";v.muted=true;
  v.onloadedmetadata=function(){var l=li.querySelector(".len");if(l&&isFinite(v.duration))l.textContent=fmt(v.duration);v.removeAttribute("src");v.load();};
  v.onerror=function(){var l=li.querySelector(".len");if(l)l.textContent="Length not shown";};
  v.src=li.getAttribute("data-src");
  li.querySelector(".play").onclick=function(){
   rows.forEach(function(r){r.classList.remove("on")});li.classList.add("on");
   p.src=li.getAttribute("data-src");document.getElementById("nowname").textContent=li.getAttribute("data-name");
   p.play();window.scrollTo({top:p.getBoundingClientRect().top+window.scrollY-20,behavior:"smooth"});
  };
 });
})();
</script></body></html>';
}
