<?php
// Stripe calls this once a couple has paid. It marks the order paid and emails the couple
// their reference and private order page. Set up in Stripe: see README, "Stripe webhook".
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/dropbox.php';

function done($code, $msg = '') { http_response_code($code); echo $msg; exit; }

$secret = $CFG['stripe_webhook_secret'];
if ($secret === '') done(500, 'Webhook secret not set');

$payload = file_get_contents('php://input');
$sig = $_SERVER['HTTP_STRIPE_SIGNATURE'] ?? '';

// Check the call really came from Stripe: signed with our secret, within five minutes.
$t = null; $v1 = [];
foreach (explode(',', $sig) as $part) {
    $kv = explode('=', trim($part), 2);
    if (count($kv) !== 2) continue;
    if ($kv[0] === 't') $t = (int)$kv[1];
    if ($kv[0] === 'v1') $v1[] = $kv[1];
}
if (!$t || !$v1 || abs(time() - $t) > 300) done(400, 'Bad signature');
$expected = hash_hmac('sha256', $t . '.' . $payload, $secret);
$ok = false;
foreach ($v1 as $s) { if (hash_equals($expected, $s)) $ok = true; }
if (!$ok) done(400, 'Bad signature');

$event = json_decode($payload, true);
if (!is_array($event)) done(400, 'Bad payload');
$type = $event['type'] ?? '';
if (!in_array($type, ['checkout.session.completed', 'checkout.session.async_payment_succeeded'], true)) done(200, 'Ignored');

$s = $event['data']['object'] ?? [];
if (!in_array($s['payment_status'] ?? '', ['paid', 'no_payment_required'], true)) done(200, 'Not paid yet');

$ref = (string)($s['client_reference_id'] ?? '');
// The same Stripe account takes The Guest Gallery, Guest Voices and My Life Story payments: only act on ours.
$ours = preg_match('/^TCE-\d{5}$/', $ref) || (($s['payment_link'] ?? '') === $CFG['stripe_payment_link_id']);
if (!$ours) done(200, 'Not The Content Edit');
$o = order_load($ref);
$amount = isset($s['amount_total']) ? '£' . number_format($s['amount_total'] / 100, 2) : '';
$payer = $s['customer_details']['email'] ?? '';

if (!$o) {
    // Paid without a booking form (someone used the Stripe link directly).
    send_mail($CFG['to_email'], 'Payment with no booking: ' . ($payer ?: 'unknown'), [
        'Stripe took a payment that does not match a booking.', "Email: $payer", "Amount: $amount",
        'Stripe session: ' . ($s['id'] ?? ''), 'Please contact them for their names and wedding date.',
    ], $payer);
    done(200, 'No order');
}

if (($o['status'] ?? '') === 'paid') done(200, 'Already done'); // Stripe can call twice.

$o['status'] = 'paid';
$o['paid_at'] = date('c');
$o['amount'] = $amount;
$o['stripe_session'] = $s['id'] ?? '';
if (empty($o['token'])) $o['token'] = bin2hex(random_bytes(16));
ensure_slug($o);
if (!isset($o['footage'])) $o['footage'] = [];
// Make the order's films folder in Dropbox now, ready for the finished edit.
if (dbx_ready()) {
    $folder = dbx_order_folder($o);
    if (dbx_make_folder($folder)) $o['dropbox_folder'] = $folder;
}
order_save($o);

[$html, $text] = paid_email($o);
$sent = send_html_mail($o['email'], "Your order is confirmed: {$o['ref']}", $html, $text);

send_mail($CFG['to_email'], "Paid: {$o['ref']}, {$o['names'][0]} and {$o['names'][1]}", [
    "Reference: {$o['ref']}", "Names: {$o['names'][0]} and {$o['names'][1]}", "Email: {$o['email']}",
    "Wedding date: {$o['wedding_date']}", "Amount: $amount", 'Footage by: ' . method_name($o['transfer']),
    'Referral code: ' . ($o['referral_code'] ?: 'none'),
    'Couple emailed: ' . ($sent ? 'yes' : 'NO, the email failed. Please send them their order page.'),
    'Order page: ' . order_link($o),
    'Dropbox folder: ' . ($o['dropbox_folder'] ?? 'not made yet (made from the admin page)'),
], $o['email']);

done(200, 'OK');
