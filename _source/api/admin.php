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
    if (($_POST['do'] ?? '') === 'add') add_order();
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
    if ($do === 'markpaid') {
        $o['status'] = 'paid'; $o['paid_at'] = date('c'); $o['payment'] = 'Paid another way';
        if (dbx_ready()) { $f = dbx_order_folder($o); if (dbx_make_folder($f)) $o['dropbox_folder'] = $f; }
        order_save($o);
        [$html, $text] = paid_email($o);
        $sent = send_html_mail($o['email'], "You're booked in: {$o['ref']}", $html, $text);
        back("$who is marked as paid." . ($sent ? " They've been sent their \"You're booked in\" email." : ''));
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
    if ($do === 'remove') {
        $dir = $CFG['orders_dir'] . '/removed';
        if (!is_dir($dir)) mkdir($dir, 0700, true);
        rename(order_path($o['ref']), "$dir/{$o['ref']}.json");
        back("Removed $who. Its Dropbox folder is left as it is.");
    }
    if ($do === 'reopen') { unset($o['change_request']); order_save($o); back("The change box is open again for $who."); }
    back('Nothing changed.');
}

function add_order() {
    global $CFG;
    $n1 = field('name1', 60); $n2 = field('name2', 60); $email = field('email', 120);
    $date = field('wedding_date', 10); $method = field('method', 20); $pay = field('pay', 20);
    $amount = field('amount', 20); $note = field('note', 500);
    if ($n1 === '' || $n2 === '') back('Please add both names.');
    if (!valid_email($email)) back('Please add a valid email address.');
    if ($date !== '' && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $date)) back('Please use the date picker for the wedding date.');
    if (!in_array($method, ['wetransfer', 'dropbox', 'usb'], true)) $method = 'wetransfer';
    $dir = $CFG['orders_dir'];
    if (!is_dir($dir)) mkdir($dir, 0700, true);
    do { $ref = 'TCE-' . random_int(10000, 99999); } while (file_exists("$dir/$ref.json"));
    $paid = $pay !== 'unpaid';
    $o = ['ref' => $ref, 'status' => $paid ? 'paid' : 'awaiting payment', 'created' => date('c'), 'source' => 'manual',
          'names' => [$n1, $n2], 'email' => $email, 'wedding_date' => $date, 'transfer' => $method, 'referral_code' => '',
          'payment' => ['paid' => 'Paid another way', 'free' => 'No charge', 'unpaid' => 'Not paid yet'][$pay] ?? 'Paid another way',
          'amount' => $amount !== '' ? '£' . ltrim($amount, '£') : '', 'note' => $note, 'token' => bin2hex(random_bytes(16)), 'footage' => []];
    if ($paid) $o['paid_at'] = date('c');
    if ($paid && dbx_ready()) { $f = dbx_order_folder($o); if (dbx_make_folder($f)) $o['dropbox_folder'] = $f; }
    order_save($o);
    $sent = false;
    if ($paid && field('send') === 'yes') { [$html, $text] = paid_email($o); $sent = send_html_mail($email, "You're booked in: $ref", $html, $text); }
    back("Added $ref for $n1 and $n2." . (!empty($o['dropbox_folder']) ? ' Its Dropbox folder is ready.' : '') . ($sent ? " They've been sent their \"You're booked in\" email." : ''));
}

$body = $msg !== '' ? '<p class="ok">' . h($msg) . '</p>' : '';
if (!dbx_ready()) {
    $body .= '<p class="warn">Dropbox is not connected yet, so films cannot be found or played. <a class="btn pink" href="/api/dropbox-connect.php">Connect Dropbox</a></p>';
}

$csrf = admin_csrf();
$body .= '<details class="card add"><summary class="btn pink">+ Add an order</summary>'
  . '<form method="post" class="addform"><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="do" value="add">'
  . '<label>First name<input name="name1" required maxlength="60"></label><label>Second name<input name="name2" required maxlength="60"></label>'
  . '<label>Email<input type="email" name="email" required maxlength="120"></label><label>Wedding date<input type="date" name="wedding_date"></label>'
  . '<label>Footage by<select name="method"><option value="wetransfer">WeTransfer link</option><option value="dropbox">Dropbox link</option><option value="usb">USB stick by post</option></select></label>'
  . '<label>Payment<select name="pay"><option value="paid">Paid another way</option><option value="free">No charge (test or gift)</option><option value="unpaid">Not paid yet</option></select></label>'
  . '<label>Amount paid (optional)<input name="amount" placeholder="149" maxlength="20"></label><label class="wide">Note (only you see this)<input name="note" maxlength="500"></label>'
  . '<label class="tick wide"><input type="checkbox" name="send" value="yes" checked> Send them the "You\'re booked in" email with their order page</label>'
  . '<button class="btn pink wide" type="submit">Add the order</button></form></details>';

$all = isset($_GET['all']);
$orders = [];
foreach (glob($CFG['orders_dir'] . '/TCE-*.json') ?: [] as $p) {
    $o = json_decode(file_get_contents($p), true);
    if (!$o) continue;
    if (!$all && ($o['status'] ?? '') === 'awaiting payment' && empty($o['source'])) continue;
    $orders[] = $o;
}
usort($orders, fn($a, $b) => strcmp($b['created'] ?? $b['ref'], $a['created'] ?? $a['ref']));

$body .= '<p class="meta">' . count($orders) . ' order' . (count($orders) === 1 ? '' : 's') . ($all ? ', unpaid bookings included.' : '.') . ' <a href="/api/admin.php' . ($all ? '' : '?all=1') . '">' . ($all ? 'Hide unpaid bookings' : 'Show unpaid bookings too') . '</a></p>';
if (!$orders) $body .= '<div class="card"><p>No paid orders yet. They appear here as soon as a couple pays.</p></div>';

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
      . (!empty($o['source']) ? '<p class="meta"><b>Added by you</b> · ' . h($o['payment'] ?? '') . (!empty($o['amount']) ? ' · ' . h($o['amount']) : '') . (!empty($o['note']) ? ' · ' . h($o['note']) : '') . '</p>' : '')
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
        $body .= '<a class="btn line" target="_blank" href="' . h(order_link($o)) . '">Open order page</a>';
    } else $body .= '<div class="btns">' . (!empty($o['source']) ? $form('markpaid', 'Mark as paid and email the couple', 'pink') : '');
    $body .= str_replace('<button ', '<button onclick="return confirm(\'Remove this order from the list? Its Dropbox folder and films stay in Dropbox.\')" ', $form('remove', 'Remove order', 'line')) . '</div>';
    $body .= '</div>';
}
admin_page('Orders', $body);
