<?php
// Booking form: saves the booking, emails it to Adam, then sends the couple to Stripe to pay.
// The order only counts as paid once Stripe confirms it (see README: Stripe webhook, next step).
require_once __DIR__ . '/lib.php';
only_post();
if (is_spam()) { header('Location: /booking/confirmed'); exit; }

$n1 = field('name1', 60); $n2 = field('name2', 60); $email = field('email', 120);
$date = field('wedding_date', 10); $method = field('method', 20); $code = strtoupper(field('referral_code', 40));

if ($n1 === '' || $n2 === '') back_with_error('/order', 'Please add both names as you want them on the film.');
if (!valid_email($email)) back_with_error('/order', 'Please add a valid email address.');
if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $date) || $date > date('Y-m-d')) back_with_error('/order', 'Please add your wedding date. It needs to be in the past.');
if (field('permission') !== 'yes' || field('terms') !== 'yes') back_with_error('/order', 'Please tick both boxes to continue.');
if (!in_array($method, ['wetransfer', 'dropbox', 'usb'], true)) $method = 'wetransfer';

$dir = $CFG['orders_dir'];
if (!is_dir($dir)) { mkdir($dir, 0700, true); }
do { $ref = 'TCE-' . random_int(10000, 99999); } while (file_exists("$dir/$ref.json"));

$order = [
    'ref' => $ref, 'status' => 'awaiting payment', 'created' => date('c'),
    'names' => [$n1, $n2], 'email' => $email, 'wedding_date' => $date, 'transfer' => $method,
    'referral_code' => $code, 'permission' => true, 'terms_version' => $CFG['terms_version'],
];
file_put_contents("$dir/$ref.json", json_encode($order, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE), LOCK_EX);

send_mail($CFG['to_email'], "New booking started: $ref, $n1 and $n2", [
    "Reference: $ref", "Names: $n1 and $n2", "Email: $email", "Wedding date: $date",
    "Footage by: $method", "Referral code: " . ($code ?: 'none'), "Status: sent to Stripe to pay",
], $email);

$link = $CFG['stripe_payment_link'];
$sep = strpos($link, '?') === false ? '?' : '&';
// A creator's code doubles as a Stripe promotion code: Stripe applies it if one exists with that name.
$promo = $code !== '' && preg_match('/^[A-Z0-9_-]{3,40}$/', $code) ? '&prefilled_promo_code=' . rawurlencode($code) : '';
header('Location: ' . $link . $sep . 'client_reference_id=' . rawurlencode($ref) . '&prefilled_email=' . rawurlencode($email) . $promo);
exit;
