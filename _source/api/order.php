<?php
// A couple's private order page: their reference, and where they send their footage.
// Opened from the link in their "You're booked in" email. Never indexed by search engines.
require_once __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow');
header('Referrer-Policy: no-referrer');

$ref = (string)($_GET['r'] ?? $_POST['r'] ?? '');
$tok = (string)($_GET['t'] ?? $_POST['t'] ?? '');
$slug = (string)($_GET['s'] ?? '');
if ($slug !== '') { $o = order_by_slug($slug); if ($o) { $ref = $o['ref']; $tok = $o['token']; } }
else $o = order_load($ref);
if (!$o || empty($o['token']) || !hash_equals($o['token'], $tok)) {
    http_response_code(404);
    page('Order not found', '<p>We couldn\'t find that order. Please use the button in your booking email, or reply to it and we\'ll help.</p>');
    exit;
}

$msg = ''; $err = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && !is_spam()) {
    $url = field('link', 500); $note = field('note', 1000);
    $host = strtolower((string)parse_url($url, PHP_URL_HOST));
    if (!preg_match('#^https://#i', $url) || $host === '') {
        $err = 'Please paste the whole link, starting with https://';
    } elseif (count($o['footage']) >= 20) {
        $err = 'That\'s a lot of links. Please reply to your booking email and we\'ll sort it out.';
    } else {
        $o['footage'][] = ['link' => $url, 'note' => $note, 'added' => date('c')];
        if (($o['status'] ?? '') === 'paid') $o['status'] = 'footage sent';
        order_save($o);
        send_mail($CFG['to_email'], "Footage link: {$o['ref']}, {$o['names'][0]} and {$o['names'][1]}", [
            "Reference: {$o['ref']}", "Link: $url", 'Note: ' . ($note ?: 'none'),
            'Links so far: ' . count($o['footage']), 'Order page: ' . order_link($o),
        ], $o['email']);
        header('Location: ' . order_link($o) . (strpos(order_link($o), '?') === false ? '?' : '&') . 'sent=1#footage');
        exit;
    }
}
if (isset($_GET['sent'])) $msg = 'Thank you, we have your link. We\'ll check it and let you know if anything is missing.';

$names = h($o['names'][0]) . ' and ' . h($o['names'][1]);
$usb = $o['transfer'] === 'usb';
$links = '';
foreach (array_reverse($o['footage']) as $f) {
    $links .= '<li><a href="' . h($f['link']) . '" rel="noopener noreferrer">' . h(mb_strimwidth($f['link'], 0, 60, '…')) . '</a>'
            . '<span>Sent ' . h(date('j M Y, H:i', strtotime($f['added']))) . ($f['note'] ? ' · ' . h($f['note']) : '') . '</span></li>';
}
$paid = in_array($o['status'], ['paid', 'footage sent', 'editing', 'delivered'], true);
$steps = [['Booked and paid', $paid], ['Footage sent', count($o['footage']) > 0 || $o['status'] === 'editing' || $o['status'] === 'delivered'],
          ['Editing', in_array($o['status'], ['editing', 'delivered'], true)], ['Film delivered', $o['status'] === 'delivered']];
$stepHtml = '';
foreach ($steps as $i => $s) $stepHtml .= '<li class="' . ($s[1] ? 'done' : '') . '"><b>' . ($s[1] ? '✓' : $i + 1) . '</b>' . h($s[0]) . '</li>';

$body = '<p class="hi">Hi ' . $names . '. This is your private order page, so please keep the link to yourselves.</p>'
  . '<div class="ref"><span>Your reference</span><strong>' . h($o['ref']) . '</strong></div>'
  . '<ol class="steps">' . $stepHtml . '</ol>'
  . (($o['status'] ?? '') === 'delivered' ? '<p class="watch"><a href="' . h(film_link($o)) . '">Watch your film</a></p>' : '')
  . '<section id="footage"><h2>Send your footage</h2>';
if ($msg) $body .= '<p class="ok" role="status">' . h($msg) . '</p>';
if ($err) $body .= '<p class="err" role="alert">' . h($err) . '</p>';
if ($usb) {
    $addr = trim($CFG['usb_address']);
    $body .= '<p>Please post your USB stick to the address below. Put a note inside with your reference, <b>' . h($o['ref']) . '</b>, so we know it\'s yours.</p>'
          . ($addr !== '' ? '<address>' . nl2br(h($addr)) . '</address>' : '<p class="box">Reply to your booking email and we\'ll send you the postal address.</p>')
          . '<p class="small">We\'ll email you once it arrives. If you\'d rather send a link instead, you can paste it below.</p>';
} else {
    $body .= '<p>Your content creator will have sent you a link to your clips. Paste that ' . h(method_name($o['transfer'])) . ' link here, and we\'ll take it from there.</p>';
}
$body .= '<form method="post" action="/api/order.php">'
  . '<input type="hidden" name="r" value="' . h($o['ref']) . '"><input type="hidden" name="t" value="' . h($o['token']) . '">'
  . '<div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>'
  . '<label for="link">Footage link</label><input id="link" name="link" type="url" required placeholder="https://we.tl/…">'
  . '<label for="note">Anything we should know? (optional)</label><textarea id="note" name="note" rows="3" placeholder="For example: this is the second half of the clips"></textarea>'
  . '<button type="submit">Send link</button></form>'
  . '<p class="small">Has a link run out, or is there more footage? Just send another link. Every original clip helps, including the full vows and speeches.</p>';
if ($links) $body .= '<h3>Links you\'ve sent</h3><ul class="links">' . $links . '</ul>';
$body .= '</section><p class="help">Questions? Reply to your booking email, or write to <a href="mailto:' . h($CFG['to_email']) . '">' . h($CFG['to_email']) . '</a>.</p>';

page('Your order', $body);

function page($title, $body) {
    echo '<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      . '<meta name="robots" content="noindex,nofollow"><title>' . h($title) . ' · The Content Edit</title><link rel="icon" href="/favicon.svg">'
      . '<style>
@font-face{font-family:"Cormorant Garamond";font-weight:500;font-display:swap;src:url(/assets/fonts/cormorant-garamond-latin-500-normal.woff2) format("woff2")}
@font-face{font-family:"Cormorant Garamond";font-weight:500;font-style:italic;font-display:swap;src:url(/assets/fonts/cormorant-garamond-latin-500-italic.woff2) format("woff2")}
@font-face{font-family:Jost;font-weight:400;font-display:swap;src:url(/assets/fonts/jost-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Jost;font-weight:500;font-display:swap;src:url(/assets/fonts/jost-latin-500-normal.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#FBF7F2;color:#2E2624;font:400 17px/1.7 Jost,Helvetica,Arial,sans-serif}
a{color:#2E2624}a:hover{color:#A06D61}
a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid #2E2624;outline-offset:3px}
header{background:#F5E9E5;border-bottom:1px solid #E6D6CF;padding:22px 20px 48px;text-align:center}
.logo{display:inline-flex;align-items:center;gap:12px;font:500 26px/1 "Cormorant Garamond",Georgia,serif;color:#2E2624;text-decoration:none}
.logo i{font-style:italic}
h1{font:500 clamp(42px,7vw,68px)/1.08 "Cormorant Garamond",Georgia,serif;margin:36px 0 0}
main{max-width:720px;margin:0 auto;padding:40px 22px 64px}
h2{font:500 clamp(30px,5vw,42px)/1.15 "Cormorant Garamond",Georgia,serif;margin:48px 0 10px}
h3{font:500 26px/1.2 "Cormorant Garamond",Georgia,serif;margin:36px 0 8px}
.hi{font-size:18px}
.ref{margin:24px 0 0;background:#2E2624;color:#FBF7F2;border-radius:14px;padding:18px 22px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.ref span{font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:#EBD5CF}.ref strong{font:500 34px/1 "Cormorant Garamond",Georgia,serif;letter-spacing:.04em}
.steps{list-style:none;padding:0;margin:28px 0 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.steps li{display:flex;align-items:center;gap:10px;font-size:15px;color:#6B5E58}
.steps b{flex:none;width:34px;height:34px;border-radius:50%;border:1px solid #CDB9B1;background:#FFFFFF;display:grid;place-items:center;font-weight:500;font-size:14px}
.steps .done{color:#2E2624}.steps .done b{background:#2E2624;border-color:#2E2624;color:#FBF7F2}
label{display:block;margin:20px 0 7px;font-size:15px;font-weight:500}
input,textarea{width:100%;font:inherit;font-size:17px;padding:14px 16px;border:1px solid #CDB9B1;border-radius:10px;background:#FFFFFF;color:#2E2624}
input:focus,textarea:focus{border-color:#2E2624;outline:none;box-shadow:0 0 0 3px #EBD5CF}
button{margin-top:22px;font:500 14px/1.2 Jost,Helvetica,Arial,sans-serif;text-transform:uppercase;letter-spacing:.12em;background:#2E2624;color:#FBF7F2;border:0;border-radius:999px;padding:17px 34px;min-height:52px;cursor:pointer}
button:hover{background:#4A3E3B}
.ok{background:#F5E9E5;border-radius:12px;padding:14px 18px}.err{background:#F5E9E5;border:1px solid #C9A196;border-radius:12px;padding:14px 18px;font-weight:500}
address,.box{font-style:normal;background:#F5E9E5;border-radius:12px;padding:18px 22px;font-weight:500}
.small{font-size:15px;color:#6B5E58}
.hp{position:absolute;left:-9999px}
.links{list-style:none;padding:0;margin:0}.links li{border-top:1px solid #E6D6CF;padding:12px 0}.links a{font-weight:500;word-break:break-all}.links span{display:block;font-size:14px;color:#6B5E58}
.watch{margin:30px 0 0}.watch a{display:inline-flex;align-items:center;min-height:52px;font:500 14px/1.2 Jost,Helvetica,Arial,sans-serif;text-transform:uppercase;letter-spacing:.12em;background:#2E2624;color:#FBF7F2;text-decoration:none;border-radius:999px;padding:17px 34px}
.help{margin-top:48px;padding-top:22px;border-top:1px solid #E6D6CF;font-size:15px;color:#6B5E58}
</style></head><body><header><a class="logo" href="/" aria-label="The Content Edit"><svg width="40" height="40" viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="28.5" fill="none" stroke="#A06D61" stroke-width="1.2"/><circle cx="30" cy="30" r="24.5" fill="none" stroke="#A06D61" stroke-width="0.6"/><text x="30" y="37" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-size="21" fill="#2E2624">CE</text></svg><span>The Content <i>Edit</i></span></a><h1>' . h($title) . '</h1></header><main>' . $body . '</main></body></html>';
}
