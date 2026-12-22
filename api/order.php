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
@font-face{font-family:Oswald;font-weight:700;font-display:swap;src:url(/assets/fonts/oswald-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Figtree;font-weight:400;font-display:swap;src:url(/assets/fonts/figtree-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Figtree;font-weight:700;font-display:swap;src:url(/assets/fonts/figtree-latin-700-normal.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#FFE94A;color:#111;font:17px/1.6 Figtree,Arial,sans-serif}
header{background:#F0177A;border-bottom:3px solid #111;padding:22px 20px 40px;text-align:center;overflow:hidden;position:relative}
.logo{display:inline-flex;align-items:center;gap:10px;font:700 26px/1 Oswald,Impact,sans-serif;text-transform:uppercase;color:#fff;text-decoration:none;text-shadow:2px 2px 0 #111}
.logo i{font-style:normal;color:#111;background:#FFE94A;border:3px solid #111;border-radius:8px;padding:3px 10px 5px;transform:rotate(-4deg);box-shadow:3px 3px 0 #111;text-shadow:none}
h1{font:700 clamp(40px,8vw,72px)/1 Oswald,Impact,sans-serif;text-transform:uppercase;color:#fff;margin:34px 0 0;text-shadow:4px 4px 0 #111}
main{max-width:720px;margin:0 auto;padding:36px 20px 60px}
h2{font:700 clamp(30px,5vw,44px)/1.05 Oswald,Impact,sans-serif;text-transform:uppercase;margin:44px 0 12px}
h3{font:700 22px/1.1 Oswald,Impact,sans-serif;text-transform:uppercase;margin:34px 0 10px}
.hi{font-size:19px;margin:0}
.ref{margin:24px 0 0;background:#111;color:#fff;border-radius:14px;padding:16px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.ref span{font:700 16px Oswald,Impact,sans-serif;text-transform:uppercase;letter-spacing:.06em}.ref strong{font:700 34px/1 Oswald,Impact,sans-serif;color:#FFE94A;letter-spacing:.04em}
.steps{list-style:none;padding:0;margin:28px 0 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}
.steps li{font:700 16px/1.2 Oswald,Impact,sans-serif;text-transform:uppercase;display:flex;align-items:center;gap:10px}
.steps b{flex:none;width:38px;height:38px;border-radius:50%;border:3px solid #111;background:#fff;display:grid;place-items:center;font-size:17px}
.steps .done b{background:#2D4BFF;color:#fff}
label{display:block;font-weight:700;margin:20px 0 6px}
input,textarea{width:100%;font:inherit;padding:14px 16px;border:3px solid #111;border-radius:12px;background:#fff}
input:focus,textarea:focus{outline:4px solid #2D4BFF;outline-offset:2px}
button{margin-top:22px;font:700 20px/1 Oswald,Impact,sans-serif;text-transform:uppercase;letter-spacing:.03em;background:#F0177A;color:#fff;border:3px solid #111;border-radius:999px;padding:16px 34px;box-shadow:4px 4px 0 #111;cursor:pointer;text-shadow:2px 2px 0 #111}
button:active{transform:translate(2px,2px);box-shadow:2px 2px 0 #111}
.ok{background:#2D4BFF;color:#fff;border-radius:12px;padding:14px 18px;font-weight:700}.err{background:#111;color:#FFE94A;border-radius:12px;padding:14px 18px;font-weight:700}
address,.box{font-style:normal;background:#fff;border:3px solid #111;border-radius:12px;padding:16px 20px;font-weight:700}
.small{font-size:15px}.hp{position:absolute;left:-9999px}
.links{list-style:none;padding:0;margin:0}.links li{border-top:2px solid #111;padding:12px 0}.links a{color:#111;font-weight:700;word-break:break-all}.links span{display:block;font-size:14px}
.watch{margin:30px 0 0}.watch a{display:inline-block;font:700 22px/1 Oswald,Impact,sans-serif;text-transform:uppercase;background:#F0177A;color:#fff;text-decoration:none;border:3px solid #111;border-radius:999px;padding:18px 34px;box-shadow:4px 4px 0 #111;text-shadow:2px 2px 0 #111}
.help{margin-top:44px;font-size:15px}.help a{color:#111}
</style></head><body><header><a class="logo" href="/">The Content <i>Edit</i></a><h1>' . h($title) . '</h1></header><main>' . $body . '</main></body></html>';
}
