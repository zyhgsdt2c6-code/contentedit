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
@font-face{font-family:"Archivo Black";font-display:swap;src:url(/assets/fonts/archivo-black-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Archivo;font-weight:400;font-display:swap;src:url(/assets/fonts/archivo-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Archivo;font-weight:700;font-display:swap;src:url(/assets/fonts/archivo-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Archivo;font-weight:800;font-display:swap;src:url(/assets/fonts/archivo-latin-800-normal.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-weight:500;font-display:swap;src:url(/assets/fonts/ibm-plex-mono-latin-500-normal.woff2) format("woff2")}

*{box-sizing:border-box}body{margin:0;background:#F5F3EF;color:#153541;font:400 17px/1.7 Archivo,Helvetica,Arial,sans-serif}
a{color:#153541}a:hover{color:#285566}
a:focus-visible,button:focus-visible,summary:focus-visible,textarea:focus-visible{outline:2px solid #153541;outline-offset:3px}
header{border-bottom:1px solid #D5DADA;padding:20px 24px;text-align:center}
.logo{display:inline-flex;align-items:center;gap:12px;font:800 26px/1 Archivo,Arial,sans-serif;letter-spacing:-.02em;color:#153541;text-decoration:none}
.logo i{}.logo svg{flex:none}
main{max-width:1160px;margin:0 auto;padding:40px 24px 64px}
.player,.still{display:block;width:100%;aspect-ratio:16/9;background:#153541;border-radius:12px}
.still{display:flex;align-items:center;justify-content:center;text-align:center;padding:24px}
.still span{font:800 clamp(24px,3vw,36px)/1.2 Archivo,Arial,sans-serif;letter-spacing:-.02em;color:#AFDCE1}
.now{margin:14px 0 0;font-size:13px;letter-spacing:.24em;text-transform:uppercase;color:#285566}.now b{font-weight:500;color:#153541}
h1{font:800 clamp(44px,7vw,84px)/1.06 Archivo,Arial,sans-serif;letter-spacing:-.02em;margin:0;overflow-wrap:anywhere}
h2{font:800 clamp(26px,3vw,34px)/1.2 Archivo,Arial,sans-serif;letter-spacing:-.02em;margin:40px 0 10px}
.lead{font-size:19px;font-weight:300;color:#285566;max-width:34em;margin:18px 0 0}
.cols{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:48px;margin-top:48px;align-items:start}
@media (max-width:820px){.cols{grid-template-columns:1fr;gap:32px}}
.films{list-style:none;margin:0;padding:0}
.films li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;padding:18px 0;border-top:1px solid #D5DADA}
.films li:last-child{border-bottom:1px solid #D5DADA}
.fi b{display:block;font:600 24px/1.25 Archivo,Arial,sans-serif}.fi span{display:block;font-size:15px;color:#285566}.fi i{font-style:normal}
.films li.on .fi b{color:#E28B72}
.fb{display:flex;gap:10px;flex-wrap:wrap}
.play,.dl{display:inline-flex;align-items:center;justify-content:center;gap:9px;min-height:46px;padding:10px 22px;border-radius:2px;font:500 13px/1.2 Archivo,Helvetica,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;cursor:pointer;text-decoration:none}
.play{border:1px solid #153541;background:transparent;color:#153541}.play:hover{background:#153541;color:#F5F3EF}
.dl{border:1px solid #153541;background:#153541;color:#F5F3EF}.dl:hover{background:#285566;color:#F5F3EF}
.small{font-size:15px;color:#285566;margin:14px 0 0}
.dates{margin:0;background:#F5E9E5;border-radius:14px;padding:28px}
.dates dt{font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:#285566}
.dates dd{margin:8px 0 0;font:800 30px/1.2 Archivo,Arial,sans-serif;letter-spacing:-.02em}
.hp{position:absolute;left:-9999px}
.top{margin-top:48px}
.foot{margin:56px 0 0;padding-top:24px;border-top:1px solid #D5DADA;font-size:15px;color:#285566}
.dl{background:#E28B72;border-color:#E28B72;color:#153541}.dl:hover{background:#153541;border-color:#153541;color:#F5F3EF}.films li.on .fi b{color:#153541;text-decoration:underline;text-decoration-color:#E28B72;text-decoration-thickness:3px;text-underline-offset:6px}h1{font-family:"Archivo Black",Archivo,Arial,sans-serif;font-weight:400;letter-spacing:-.03em}header{text-align:left;padding:16px 24px}.still span{color:#AFDCE1}.dates{background:#FFFFFF;border-top:3px solid #E28B72;border-radius:0}
</style></head><body><header><a class="logo" href="/" aria-label="The Content Edit, home"><svg width="130" style="display:block;height:auto" aria-label="The Content Edit" xmlns="http://www.w3.org/2000/svg" viewBox="-9 -9 649 304" role="img"><title>The Content Edit</title><defs><clipPath id="splice"><path d="M155 78H424V180H155ZM155 186H424V288H155Z"/></clipPath></defs><g fill="#153541"><g transform="scale(0.8146067 0.93)" fill-rule="evenodd"><path transform="translate(0 0)" d="M0 0H64V23H44V72H20V23H0Z"/><path transform="translate(68 0)" d="M0 0H24V25H41V0H65V72H41V48H24V72H0Z"/><path transform="translate(137 0)" d="M0 0H58V21H23V26H52V46H23V51H58V72H0Z"/><path transform="translate(221 0)" d="M68 12 51 28Q46 21 37 21A15 15 0 1 0 37 51Q46 51 51 44L68 60Q55 74 36 74A38 38 0 1 1 36 -2Q55 -2 68 12Z"/><path transform="translate(295 0)" d="M37.5 -2A37.5 38 0 1 1 37.5 74A37.5 38 0 1 1 37.5 -2ZM37.5 21A14.5 15 0 1 0 37.5 51A14.5 15 0 1 0 37.5 21Z"/><path transform="translate(374 0)" d="M0 0H23L45 33V0H68V72H45L23 39V72H0Z"/><path transform="translate(446 0)" d="M0 0H64V23H44V72H20V23H0Z"/><path transform="translate(514 0)" d="M0 0H58V21H23V26H52V46H23V51H58V72H0Z"/><path transform="translate(576 0)" d="M0 0H23L45 33V0H68V72H45L23 39V72H0Z"/><path transform="translate(648 0)" d="M0 0H64V23H44V72H20V23H0Z"/></g></g><g fill="#153541">
    <path d="M0 80H150V135H57V153H134V205H57V232H150V286H0Z"/>
    <g clip-path="url(#splice)" fill-rule="evenodd">
    <path d="M160 80H237C301 80 340 122 340 183C340 244 301 286 237 286H160ZM220 135V231H236C266 231 280 213 280 183C280 153 266 135 236 135Z"/>
    <path d="M352 80H420V286H352Z"/>
    </g><path d="M432 80H582V135H537V286H477V135H432Z"/>
    <circle cx="596" cy="251" r="35" fill="#E28B72"/>
    </g></svg></a></header><main>' . $body . '</main>'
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
