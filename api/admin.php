<?php
// The Content Edit admin: every paid order, its footage links, its Dropbox films folder,
// and a Release button that opens the couple's film page and sends their "Your film is ready" email.
require __DIR__ . '/lib.php';
require __DIR__ . '/dropbox.php';
require __DIR__ . '/admin-auth.php';

if (isset($_GET['out'])) { $_SESSION = []; session_destroy(); header('Location: /api/admin.php'); exit; }
admin_required();

$msg = (string)($_GET['msg'] ?? '');
function back($m) { header('Location: /api/admin.php?msg=' . rawurlencode($m) . (isset($_POST['all']) ? '&all=1' : '')); exit; }

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    admin_check_csrf();
    $o = order_load((string)($_POST['ref'] ?? ''));
    if (!$o) back('That order could not be found.');
    if (empty($o['token'])) $o['token'] = bin2hex(random_bytes(16));
    $do = (string)($_POST['do'] ?? '');
    $who = $o['ref'] . ', ' . $o['names'][0] . ' and ' . $o['names'][1];
    if ($do === 'folder') {
        $f = dbx_order_folder($o);
        if (!dbx_make_folder($f)) back('Dropbox did not make the folder. Is Dropbox connected?');
        $o['dropbox_folder'] = $f; order_save($o);
        back("Folder ready for $who: Dropbox$f");
    }
    if ($do === 'editing') { $o['status'] = 'editing'; order_save($o); back("$who is marked as editing."); }
    if ($do === 'release' || $do === 'resend') {
        $films = dbx_films(dbx_order_folder($o));
        if (!$films) back("No films found in Dropbox for $who. Put the MP4s in its folder first.");
        if ($do === 'release') { $o['status'] = 'delivered'; $o['delivered_at'] = date('c'); $o['links'] = []; }
        $o['films_cache'] = $films;
        order_save($o);
        [$html, $text] = ready_email($o, count($films));
        $sent = send_html_mail($o['email'], (count($films) > 1 ? 'Your films are ready' : 'Your film is ready') . ": {$o['ref']}", $html, $text);
        back(($do === 'release' ? "Released for $who. " : 'Email sent again. ') . ($sent ? 'The couple has been emailed.' : 'The email did not send: please send them the film page link.'));
    }
    if ($do === 'reopen') { unset($o['change_request']); order_save($o); back("The change box is open again for $who."); }
    back('Nothing changed.');
}

$body = $msg !== '' ? '<p class="ok">' . h($msg) . '</p>' : '';
if (!dbx_ready()) {
    $body .= '<p class="warn">Dropbox is not connected yet, so films cannot be found or played. <a class="btn pink" href="/api/dropbox-connect.php">Connect Dropbox</a></p>';
}

$all = isset($_GET['all']);
$orders = [];
foreach (glob($CFG['orders_dir'] . '/TCE-*.json') ?: [] as $p) {
    $o = json_decode(file_get_contents($p), true);
    if (!$o) continue;
    if (!$all && ($o['status'] ?? '') === 'awaiting payment') continue;
    $orders[] = $o;
}
usort($orders, fn($a, $b) => strcmp($b['created'] ?? $b['ref'], $a['created'] ?? $a['ref']));

$body .= '<p class="meta">' . count($orders) . ' order' . (count($orders) === 1 ? '' : 's') . ($all ? ', unpaid bookings included.' : '.') . ' <a href="/api/admin.php' . ($all ? '' : '?all=1') . '">' . ($all ? 'Hide unpaid bookings' : 'Show unpaid bookings too') . '</a></p>';
if (!$orders) $body .= '<div class="card"><p>No paid orders yet. They appear here as soon as a couple pays.</p></div>';

$csrf = admin_csrf();
foreach ($orders as $o) {
    $st = $o['status'] ?? 'awaiting payment';
    $cls = ['paid' => 's-paid', 'footage sent' => 's-footage', 'editing' => 's-editing', 'delivered' => 's-delivered'][$st] ?? 's-awaiting';
    $folder = dbx_order_folder($o);
    $hasFolder = !empty($o['dropbox_folder']);
    $films = ($hasFolder && dbx_ready() && $st !== 'awaiting payment') ? dbx_films($folder) : null;
    $form = function ($do, $label, $cls = '') use ($o, $csrf, $all) {
        return '<form method="post"><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="ref" value="' . h($o['ref']) . '">'
          . ($all ? '<input type="hidden" name="all" value="1">' : '') . '<button class="btn ' . $cls . '" name="do" value="' . h($do) . '">' . h($label) . '</button></form>';
    };
    $body .= '<div class="card"><div class="row"><h2>' . h($o['names'][0] . ' and ' . $o['names'][1]) . '</h2><span class="pill ' . $cls . '">' . h($st) . '</span></div>'
      . '<p class="meta"><b>' . h($o['ref']) . '</b> · Wedding ' . h($o['wedding_date'] ?? '') . ' · <a href="mailto:' . h($o['email']) . '">' . h($o['email']) . '</a> · Footage by ' . h(method_name($o['transfer'] ?? '')) . (!empty($o['referral_code']) ? ' · Code ' . h($o['referral_code']) : '') . '</p>';
    if (!empty($o['footage'])) {
        $body .= '<p class="meta"><b>Footage links</b></p><ul class="films">';
        foreach ($o['footage'] as $f) $body .= '<li><a href="' . h($f['link']) . '" rel="noopener noreferrer" target="_blank">' . h(mb_strimwidth($f['link'], 0, 70, '…')) . '</a> · ' . h(date('j M, H:i', strtotime($f['added']))) . ($f['note'] ? ' · ' . h($f['note']) : '') . '</li>';
        $body .= '</ul>';
    }
    if ($st !== 'awaiting payment') {
        $body .= '<p class="meta" style="margin-top:12px"><b>Dropbox folder</b> ' . h($folder) . ($hasFolder ? '' : ' (not made yet)') . '</p>';
        if (is_array($films)) {
            if ($films) {
                $body .= '<ul class="films">';
                foreach ($films as $f) $body .= '<li>' . h($f['name']) . ' · ' . h(nice_size($f['size'])) . '</li>';
                $body .= '</ul>';
            } else $body .= '<p class="meta">No films in the folder yet.</p>';
        }
        if (!empty($o['delivered_at'])) $body .= '<p class="meta">Released ' . h(uk_date(strtotime($o['delivered_at']))) . ' · Downloads until ' . h(uk_date(download_until($o))) . ' · Changes until ' . h(uk_date(changes_until($o))) . '</p>';
        if (!empty($o['change_request'])) $body .= '<div class="change"><b>Change request, ' . h(uk_date(strtotime($o['change_request']['at']))) . ':</b>' . "\n" . h($o['change_request']['text']) . '</div>';
        $body .= '<div class="btns">';
        if (!$hasFolder) $body .= $form('folder', 'Make Dropbox folder');
        if (in_array($st, ['paid', 'footage sent'], true)) $body .= $form('editing', 'Mark as editing', 'line');
        if ($st !== 'delivered' && $films) $body .= $form('release', 'Release ' . (count($films) > 1 ? count($films) . ' films' : 'film') . ' and email the couple', 'pink');
        if ($st === 'delivered') {
            $body .= '<a class="btn" target="_blank" href="' . h(film_link($o)) . '">Open film page</a>' . $form('resend', 'Send film email again', 'line');
            if (!empty($o['change_request'])) $body .= $form('reopen', 'Open the change box again', 'line');
        }
        $body .= '<a class="btn line" target="_blank" href="' . h(order_link($o)) . '">Open order page</a></div>';
    }
    $body .= '</div>';
}
admin_page('Orders', $body);
