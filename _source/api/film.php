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
if (($o['status'] ?? '') !== 'delivered' || empty($o['delivered_at'])) {
    // Before release: the same viewing page, saying where things are, with the way to send footage.
    $st = $o['status'] ?? 'paid';
    $done = [true, !empty($o['footage']) || in_array($st, ['footage sent', 'editing'], true), $st === 'editing', false];
    $steps = '';
    foreach (['Booked', 'Footage in', 'Editing', 'Your film'] as $i => $l) $steps .= '<li class="' . ($done[$i] ? 'done' : '') . '"><b>' . ($done[$i] ? '✓' : $i + 1) . '</b>' . $l . '</li>';
    $lead = $st === 'editing' ? 'We\'re editing your film now. We\'ll email you the moment it\'s ready to watch here.'
        : ($done[1] ? 'We have your footage. Your film will be ready to watch on this page in under a week.'
        : 'Your film will play on this page once it\'s ready. First, we need your footage.');
    $body = '<div class="still soon"><span>Your film will play here</span></div>'
      . '<div class="cols"><div class="main"><h1>' . h($o['names'][0] . ' and ' . $o['names'][1]) . '</h1><p class="lead">' . h($lead) . '</p>'
      . '<ol class="steps">' . $steps . '</ol>'
      . '<p class="soonbtn"><a class="dl" href="' . h(order_link($o)) . '">' . ($done[1] ? 'Add more footage' : 'Send us your footage') . '</a></p></div>'
      . '<dl class="dates"><div><dt>Your reference</dt><dd>' . h($o['ref']) . '</dd></div><div><dt>Keep this page</dt><dd style="font-size:17px;font-weight:400">Your film appears at this same address.</dd></div></dl></div>';
    $art = is_file(__DIR__ . '/film-art.svg') ? file_get_contents(__DIR__ . '/film-art.svg') : '';
    $body .= '<div class="art">' . $art . '</div><p class="foot">This page is private to you. Any questions? Write to <a href="mailto:' . h($CFG['to_email']) . '">' . h($CFG['to_email']) . '</a> with reference ' . h($o['ref']) . '.</p>';
    film_page('Your wedding film', $o['names'][0] . ' and ' . $o['names'][1], $body);
    exit;
}

$names = $o['names'][0] . ' and ' . $o['names'][1];
$until = download_until($o);
$chUntil = changes_until($o);
$self = film_link($o) . (strpos(film_link($o), '?') === false ? '?' : '&') . 'x=1';

// The one round of changes.
$note = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && !is_spam()) {
    $txt = field('changes', 4000);
    if (!empty($o['change_request'])) $note = 'Your changes have already been sent.';
    elseif (time() > $chUntil) $note = 'The time for changes has passed. Please reply to your film email if something is wrong.';
    elseif (mb_strlen($txt) < 5) $note = 'Please tell us what you would like changed.';
    else {
        $o['change_request'] = ['text' => $txt, 'at' => date('c')];
        order_save($o);
        send_mail($CFG['to_email'], "Change request: {$o['ref']}, $names", [
            "Reference: {$o['ref']}", "Names: $names", "Email: {$o['email']}", '', 'Their changes:', $txt, '',
            'Admin: ' . rtrim($CFG['site_url'], '/') . '/api/admin.php',
        ], $o['email']);
        header('Location: ' . $self . '&sent=1#changes');
        exit;
    }
}

$gone = time() > $until;
$films = [];
if (!$gone) {
    $list = dbx_films(dbx_order_folder($o));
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
    order_save($o);
}

$C = "font-family:Oswald,Impact,sans-serif;font-weight:700;text-transform:uppercase";
$body = '';
if ($gone) {
    $body .= '<div class="still"><span>Downloads closed on ' . h(uk_date($until)) . '</span></div>'
      . '<h1>' . h($names) . '</h1><p class="lead">This page has now closed. If you need a copy of your film, reply to your film email with reference ' . h($o['ref']) . '.</p>';
} elseif (!$films) {
    $body .= '<div class="still"><span>Your film is on its way</span></div>'
      . '<h1>' . h($names) . '</h1><p class="lead">We\'re just getting your film ready to play. Please try again in a few minutes.</p>';
} else {
    $first = $films[0];
    $body .= '<video id="player" class="player" controls playsinline preload="metadata" src="' . h($first['url']) . '#t=0.1"></video>'
      . '<p class="now">Now playing: <b id="nowname">' . h(film_title($first['name'])) . '</b></p>'
      . '<div class="cols"><div class="main"><h1>' . h($names) . '</h1>'
      . '<p class="lead">' . (count($films) > 1 ? 'Your wedding films are ready.' : 'Your wedding film is ready.') . ' We hope you enjoy watching together.</p>'
      . '<h2>' . (count($films) > 1 ? 'Your ' . count($films) . ' films' : 'Your film') . '</h2><ul class="films">';
    $total = 0;
    foreach ($films as $i => $f) {
        $total += $f['size'];
        $body .= '<li data-src="' . h($f['url']) . '" data-name="' . h(film_title($f['name'])) . '"' . ($i === 0 ? ' class="on"' : '') . '>'
          . '<div class="fi"><b>' . h(film_title($f['name'])) . '</b><span><i class="len">Length …</i> · ' . h(nice_size($f['size'])) . ' · MP4</span></div>'
          . '<div class="fb"><button type="button" class="play">Play</button>'
          . '<a class="dl" href="' . h($f['url']) . '" download="' . h($f['name']) . '"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1 V11 M3.5 6.5 L8 11 L12.5 6.5 M2 15 H14" fill="none" stroke="#FFFFFF" stroke-width="1.6"/></svg>Download</a></div></li>';
    }
    $body .= '</ul>'
      . (count($films) > 1 ? '<p class="small">' . count($films) . ' films, ' . h(nice_size($total)) . ' in all. Download each one to keep it.</p>' : '')
      . '<p class="small">On an iPhone, if the film opens instead of saving, tap Share, then Save Video.</p></div>'
      . '<dl class="dates"><div><dt>Files stored and downloadable until</dt><dd>' . h(uk_date($until)) . '</dd></div>'
      . '<div><dt>Small changes can be requested until</dt><dd>' . h(uk_date($chUntil)) . '</dd></div></dl></div>';

    // Request a change
    $body .= '<section id="changes" class="changes">';
    if (!empty($o['change_request'])) {
        $body .= '<h2>Your changes</h2><p class="ok">' . (isset($_GET['sent']) ? 'Thank you, we have your changes. We\'ll email you when the new version is here.' : 'Sent on ' . h(uk_date(strtotime($o['change_request']['at']))) . '. We\'ll email you when the new version is here.') . '</p>'
          . '<blockquote>' . nl2br(h($o['change_request']['text'])) . '</blockquote>';
    } elseif (time() > $chUntil) {
        $body .= '<h2>Request a change</h2><p>The time for changes closed on ' . h(uk_date($chUntil)) . '.</p>';
    } else {
        $body .= '<details' . ($note ? ' open' : '') . '><summary>Request a change</summary><div>'
          . '<p>One round of small changes is included, such as a spelling correction or a swapped clip. Please list everything together, as this can only be sent once.</p>'
          . ($note ? '<p class="err" role="alert">' . h($note) . '</p>' : '')
          . '<form method="post" action="/api/film.php"><input type="hidden" name="r" value="' . h($o['ref']) . '"><input type="hidden" name="t" value="' . h($o['token']) . '">'
          . '<div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>'
          . '<label for="changes-box">Your changes</label><textarea id="changes-box" name="changes" rows="5" required></textarea>'
          . '<button type="submit" class="send">Send my changes</button></form></div></details>';
    }
    $body .= '</section>';
}
$art = is_file(__DIR__ . '/film-art.svg') ? file_get_contents(__DIR__ . '/film-art.svg') : '';
$body .= '<div class="art">' . $art . '</div>'
  . '<p class="foot">This page is private to you. Please keep a copy of your film somewhere safe. Any questions? Reply to your film email, or write to <a href="mailto:' . h($CFG['to_email']) . '">' . h($CFG['to_email']) . '</a>, with reference ' . h($o['ref']) . '.</p>';

film_page('Your wedding film', $names, $body);

function film_page($title, $names, $body) {
    echo '<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      . '<meta name="robots" content="noindex,nofollow"><title>' . h($title) . ($names ? ' · ' . h($names) : '') . ' · The Content Edit</title><link rel="icon" href="/favicon.svg">'
      . '<style>
@font-face{font-family:Oswald;font-weight:700;font-display:swap;src:url(/assets/fonts/oswald-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Figtree;font-weight:400;font-display:swap;src:url(/assets/fonts/figtree-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Figtree;font-weight:700;font-display:swap;src:url(/assets/fonts/figtree-latin-700-normal.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#111;color:#FFFCF5;font:17px/1.65 Figtree,Arial,sans-serif}
a{color:#FFFCF5}
a:focus-visible,button:focus-visible,summary:focus-visible,textarea:focus-visible{outline:3px solid #111;outline-offset:3px;box-shadow:0 0 0 7px #FFE94A}
header{max-width:1320px;margin:0 auto;padding:26px 24px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:12px 32px}
.logo{font:700 24px/1 Oswald,Impact,sans-serif;text-transform:uppercase;letter-spacing:.02em;color:#FFFCF5;text-decoration:none}
.logo i{font-style:normal;color:#111;background:#FFE94A;padding:2px 8px 4px;margin-left:4px;display:inline-block;transform:rotate(-3deg)}
header span{font-size:15px;color:#D0D0D0}
main{max-width:1320px;margin:0 auto;padding:24px 24px 96px}
.player{display:block;width:100%;aspect-ratio:16/9;background:#000}
.still{aspect-ratio:16/9;background:#222;display:flex;align-items:flex-end}.still span{padding:24px 28px;font-size:14px;color:#F2F2F2}
.now{margin:12px 0 0;font-size:15px;color:#D0D0D0}
.cols{margin-top:48px;display:flex;flex-wrap:wrap;gap:40px 80px;align-items:flex-start}
.main{flex:1 1 560px;min-width:0}
h1{font:700 clamp(40px,8vw,124px)/1.1 Oswald,Impact,sans-serif;text-transform:uppercase;margin:0;overflow-wrap:anywhere}
h2{font:700 clamp(26px,3vw,36px)/1.1 Oswald,Impact,sans-serif;text-transform:uppercase;margin:40px 0 14px}
.lead{margin:14px 0 0;color:#F2F2F2}
.films{list-style:none;margin:0;padding:0;border-top:2px solid #444}
.films li{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px 24px;padding:18px 0;border-bottom:2px solid #444}
.films li.on .fi b{color:#FFE94A}
.fi{min-width:0}.fi b{display:block;font-size:20px;overflow-wrap:anywhere}.fi span{font-size:15px;color:#D0D0D0}.fi i{font-style:normal}
.fb{display:flex;gap:12px;flex-wrap:wrap}
.play{font:inherit;font-size:16px;font-weight:700;border:2px solid #FFFCF5;background:transparent;color:#FFFCF5;padding:12px 24px;cursor:pointer;min-height:50px}
.dl{background:#F0177A;color:#FFF;text-decoration:none;padding:13px 26px;font-size:16px;font-weight:700;display:inline-flex;align-items:center;gap:10px;min-height:50px}
.small{font-size:15px;color:#D0D0D0;margin:14px 0 0}
.dates{flex:1 1 340px;min-width:0;margin:0}.dates div{padding:20px 0;border-top:2px solid #444}.dates div:last-child{border-bottom:2px solid #444}
dt{font-size:15px;color:#D0D0D0}dd{margin:4px 0 0;font-weight:700;font-size:24px}
.changes{margin-top:64px}
details{border-top:2px solid #444;border-bottom:2px solid #444}
summary{list-style:none;cursor:pointer;padding:26px 0;font-weight:700;font-size:26px}summary::-webkit-details-marker{display:none}
details>div{padding-bottom:32px;max-width:720px}details p{margin:0;color:#F2F2F2}
label{display:block;margin:22px 0 8px;font-size:15px}
textarea{width:100%;font:inherit;padding:15px 16px;border:2px solid #FFF;background:#1E1E1C;color:#FFFCF5;resize:vertical}
.send{margin-top:20px;font:inherit;font-size:16px;border:1px solid #FFFCF5;background:transparent;color:#FFFCF5;cursor:pointer;padding:14px 28px;min-height:52px}
.ok{background:#2D4BFF;color:#fff;padding:14px 18px;font-weight:700}.err{background:#FFE94A;color:#111!important;padding:12px 16px;font-weight:700;margin-top:16px!important}
blockquote{margin:16px 0 0;padding:16px 20px;border-left:4px solid #F0177A;background:#1E1E1C}
.hp{position:absolute;left:-9999px}
.art{margin-top:56px;display:flex;justify-content:center}
.soon{background:linear-gradient(135deg,#F0177A,#2D4BFF)}.soon span{font:700 clamp(22px,3vw,34px) Oswald,Impact,sans-serif;text-transform:uppercase;color:#fff}
.steps{list-style:none;padding:0;margin:28px 0 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}
.steps li{font:700 16px/1.2 Oswald,Impact,sans-serif;text-transform:uppercase;display:flex;align-items:center;gap:10px;color:#999}
.steps b{flex:none;width:36px;height:36px;border-radius:50%;border:2px solid #666;display:grid;place-items:center;font-size:16px}
.steps .done{color:#FFFCF5}.steps .done b{background:#F0177A;border-color:#F0177A;color:#fff}
.soonbtn{margin:34px 0 0}
.foot{margin:48px 0 0;font-size:15px;color:#D0D0D0}
</style></head><body><header><a class="logo" href="/">The Content <i>Edit</i></a><span>Private film page</span></header><main>' . $body . '</main>'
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
