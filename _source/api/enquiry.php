<?php
// Creator enquiry and contact forms: emailed to Adam, with the sender as the reply-to address.
require_once __DIR__ . '/lib.php';
only_post();
$form = field('form', 20) === 'creator' ? 'creator' : 'contact';
$back = $form === 'creator' ? '/for-creators' : '/questions';
if (is_spam()) { header('Location: /thanks'); exit; }

$name = field('name', 80); $email = field('email', 120);
if ($name === '' || !valid_email($email)) back_with_error($back, 'Please add your name and a valid email address.');

if ($form === 'creator') {
    $biz = field('business', 120);
    if ($biz === '') back_with_error($back, 'Please add your business name.');
    $routes = ['referral' => 'Refer my couples', 'white-label' => 'Under my own name', 'unsure' => 'Not sure yet'];
    $route = $routes[field('route', 20)] ?? 'Refer my couples';
    $ok = send_mail($CFG['to_email'], "Creator enquiry: $biz", [
        "Name: $name", "Business: $biz", "Email: $email", "Route: $route", "Portfolio: " . (field('portfolio', 300) ?: 'none'),
    ], $email);
} else {
    $msg = field('message', 5000);
    if ($msg === '') back_with_error($back, 'Please add your message.');
    $ok = send_mail($CFG['to_email'], "Message from $name", [
        "Name: $name", "Email: $email", "Order reference: " . (field('order_ref', 20) ?: 'none'), '', $msg,
    ], $email);
}
if (!$ok) back_with_error($back, 'Sorry, that did not send. Please try again in a minute.');
header('Location: /thanks?f=' . $form);
exit;
