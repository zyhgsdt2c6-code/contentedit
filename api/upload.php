<?php
// Admin film upload: the browser sends each film in 6 MB pieces; this passes them to a Dropbox upload session
// and finishes the file in the order's folder. Admin only.
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/dropbox.php';
require_once __DIR__ . '/admin-auth.php';
header('Content-Type: application/json');
function out($a, $code = 200) { http_response_code($code); echo json_encode($a); exit; }
if (!admin_ok()) out(['error' => 'Please sign in again.'], 401);
if (!hash_equals($_SESSION['csrf'] ?? '', (string)($_SERVER['HTTP_X_CSRF'] ?? ''))) out(['error' => 'Please reload the page and try again.'], 400);
if (!dbx_ready()) out(['error' => 'Dropbox is not connected.'], 400);
session_write_close(); // let several pieces arrive without waiting on the session lock

$o = order_load((string)($_GET['ref'] ?? ''));
if (!$o) out(['error' => 'Order not found.'], 404);
$step = (string)($_GET['step'] ?? '');
$data = file_get_contents('php://input');

if ($step === 'start') {
    [$c, $j] = dbx_content('files/upload_session/start', ['close' => false], $data);
    if ($c !== 200 || empty($j['session_id'])) out(['error' => 'Dropbox would not start the upload.'], 502);
    out(['sid' => $j['session_id'], 'offset' => strlen($data)]);
}
$sid = (string)($_GET['sid'] ?? '');
$off = (int)($_GET['offset'] ?? 0);
if ($sid === '') out(['error' => 'Missing upload.'], 400);
if ($step === 'append') {
    [$c] = dbx_content('files/upload_session/append_v2', ['cursor' => ['session_id' => $sid, 'offset' => $off], 'close' => false], $data);
    if ($c !== 200) out(['error' => 'Dropbox stopped the upload part-way. Please try again.'], 502);
    out(['offset' => $off + strlen($data)]);
}
if ($step === 'finish') {
    $name = preg_replace('/[\\\\\/:*?"<>|]+/', '', (string)($_GET['name'] ?? 'film.mp4'));
    if (!preg_match('/\.(mp4|m4v|mov)$/i', $name)) out(['error' => 'Only MP4, M4V or MOV films can be added.'], 400);
    $folder = dbx_order_folder($o);
    if (empty($o['dropbox_folder'])) { dbx_make_folder($folder); $o['dropbox_folder'] = $folder; order_save($o); }
    [$c, $j] = dbx_content('files/upload_session/finish', ['cursor' => ['session_id' => $sid, 'offset' => $off],
        'commit' => ['path' => $folder . '/' . $name, 'mode' => 'add', 'autorename' => true, 'mute' => true]], $data);
    if ($c !== 200) out(['error' => 'Dropbox could not finish the file. Please try again.'], 502);
    out(['done' => true, 'name' => $j['name'] ?? $name]);
}
out(['error' => 'Unknown step.'], 400);
