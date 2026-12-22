<?php
// One-time link between the site and Adam's Dropbox. Opened from the admin page.
// Dropbox asks Adam to allow it, sends him back here, and the site keeps a refresh token
// in the orders folder (outside public_html). The page is only for a signed-in admin.
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/dropbox.php';
require_once __DIR__ . '/admin-auth.php';
admin_required();

$redirect = rtrim($CFG['site_url'], '/') . '/api/dropbox-connect.php';
if ($CFG['dropbox_app_key'] === '' || $CFG['dropbox_app_secret'] === '') {
    admin_page('Connect Dropbox', '<p class="warn">Add <code>dropbox_app_key</code> and <code>dropbox_app_secret</code> to tce-private.php first, then come back to this page.</p><p><a class="btn" href="/api/admin.php">Back to orders</a></p>');
    exit;
}

if (isset($_GET['code'])) {
    if (!hash_equals($_SESSION['dbx_state'] ?? '', (string)($_GET['state'] ?? ''))) {
        admin_page('Connect Dropbox', '<p class="warn">That link has expired. Please press Connect Dropbox again.</p><p><a class="btn" href="/api/dropbox-connect.php">Try again</a></p>');
        exit;
    }
    unset($_SESSION['dbx_state']);
    $ok = dbx_exchange_code((string)$_GET['code'], $redirect);
    if ($ok) dbx_make_folder(rtrim($CFG['dropbox_root'], '/'));
    header('Location: /api/admin.php?msg=' . rawurlencode($ok ? 'Dropbox is connected.' : 'Dropbox did not connect. Please try again.'));
    exit;
}

$_SESSION['dbx_state'] = bin2hex(random_bytes(16));
$url = 'https://www.dropbox.com/oauth2/authorize?' . http_build_query([
    'client_id' => $CFG['dropbox_app_key'], 'response_type' => 'code', 'redirect_uri' => $redirect,
    'token_access_type' => 'offline', 'state' => $_SESSION['dbx_state']]);
header('Location: ' . $url);
