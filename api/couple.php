<?php
// contentedit.co.uk/<names>: the couple's one address. Their order page until the film is released, then their film page.
require_once __DIR__ . '/lib.php';
$o = order_by_slug((string)($_GET['s'] ?? ''));
if (!$o || ($o['status'] ?? '') === 'awaiting payment' && empty($o['source'])) {
    http_response_code(404);
    $nf = dirname(__DIR__) . '/404.html';
    if (is_file($nf)) readfile($nf); else echo 'Not found';
    exit;
}
// /<names> is always the viewing page; /<names>/footage is where they send their footage.
if (($_GET['p'] ?? '') === 'footage') require __DIR__ . '/order.php';
else require __DIR__ . '/film.php';
