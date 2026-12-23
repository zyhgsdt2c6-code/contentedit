<?php
// The Content Edit admin: every paid order, its footage links, its Dropbox films folder,
// films show on the viewing page as soon as they're in Dropbox; "Email the couple" sends "Your film is ready".
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/dropbox.php';
require_once __DIR__ . '/admin-auth.php';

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
    if (ensure_slug($o)) order_save($o);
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
        $sent = send_html_mail($o['email'], "Your order is confirmed: {$o['ref']}", $html, $text);
        back("$who is marked as paid." . ($sent ? " They\'ve been sent their \"Your order is confirmed\" email." : ''));
    }
    if ($do === 'slug') {
        $new = trim(preg_replace('/[^a-z0-9]+/', '-', strtolower(field('slug', 60))), '-');
        if (!slug_free($new, $o['ref'])) back("That address is taken or not allowed. Please try another for $who.");
        $o['slug'] = $new; order_save($o);
        back("$who's viewing page is now " . film_link($o));
    }
    if ($do === 'details') {
        $n1 = field('name1', 60); $n2 = field('name2', 60); $email = field('email', 120); $date = field('wedding_date', 10);
        if ($n1 === '' || $n2 === '') back("Please add both names for {$o['ref']}.");
        if (!valid_email($email)) back("Please add a valid email address for {$o['ref']}.");
        if ($date !== '' && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $date)) back('Please use the date picker for the wedding date.');
        $o['names'] = [$n1, $n2]; $o['email'] = $email; $o['wedding_date'] = $date; $o['note'] = field('note', 500);
        order_save($o);
        back("Details saved for {$o['ref']}, $n1 and $n2.");
    }
    if ($do === 'editing') { $o['status'] = 'editing'; order_save($o); back("$who is marked as editing."); }
    if ($do === 'filmname' || $do === 'mainfilm') {
        $path = (string)($_POST['path'] ?? '');
        if (strpos($path, strtolower(dbx_order_folder($o)) . '/') !== 0) back("That film isn't in $who's folder.");
        if ($do === 'mainfilm') { $o['main_film'] = $path; order_save($o); back("That film now plays first for $who."); }
        $o['film_names'][$path] = field('name', 80); order_save($o);
        back("Film name saved for $who.");
    }
    if ($do === 'preview' || $do === 'testmail') {
        // See the "film is ready" email with these ticks and note, or send it to yourself. Nothing changes on the order.
        $films = dbx_films(dbx_order_folder($o)) ?: [];
        $done = array_values(array_intersect(array_keys(FILM_DONE), (array)($_POST['done'] ?? [])));
        [$html, $text] = ready_email($o, max(1, count($films)), field('note', 2000), $done);
        if ($do === 'preview') { header('Content-Type: text/html; charset=utf-8'); echo $html; exit; }
        $sent = send_html_mail($CFG['to_email'], 'TEST: ' . (count($films) > 1 ? 'Your films are ready' : 'Your film is ready') . ": {$o['ref']}", $html, $text);
        back($sent ? "Test email for $who sent to {$CFG['to_email']}. The couple has not been emailed." : 'The test email did not send.');
    }
    if ($do === 'release' || $do === 'resend') {
        $films = dbx_films(dbx_order_folder($o));
        if (!$films) back("No films found in Dropbox for $who. Put the MP4s in its folder first.");
        if ($do === 'release') { $o['status'] = 'delivered'; $o['delivered_at'] = date('c'); }
        $o['films_cache'] = $films;
        order_save($o);
        $done = array_values(array_intersect(array_keys(FILM_DONE), (array)($_POST['done'] ?? [])));
        $o['film_done'] = $done; order_save($o);
        [$html, $text] = ready_email($o, count($films), field('note', 2000), $done);
        $sent = send_html_mail($o['email'], (count($films) > 1 ? 'Your films are ready' : 'Your film is ready') . ": {$o['ref']}", $html, $text);
        back(($do === 'release' ? "$who's film email is sent. " : 'Email sent again. ') . ($sent ? 'The couple has been emailed.' : 'The email did not send: please send them the film page link.'));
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
    ensure_slug($o);
    if ($paid && dbx_ready()) { $f = dbx_order_folder($o); if (dbx_make_folder($f)) $o['dropbox_folder'] = $f; }
    order_save($o);
    $sent = false;
    if ($paid && field('send') === 'yes') { [$html, $text] = paid_email($o); $sent = send_html_mail($email, "Your order is confirmed: $ref", $html, $text); }
    back("Added $ref for $n1 and $n2." . (!empty($o['dropbox_folder']) ? ' Its Dropbox folder is ready.' : '') . ($sent ? " They\'ve been sent their \"Your order is confirmed\" email." : ''));
}

function nice_date($d) { $t = strtotime((string)$d); return $t ? date('j M Y', $t) : 'Not given'; }

$body = $msg !== '' ? '<p class="ok">' . h($msg) . '</p>' : '';
if (!dbx_ready()) {
    $body .= '<p class="warn">Dropbox is not connected yet, so films cannot be found or played. <a class="btn pink" href="/api/dropbox-connect.php">Connect Dropbox</a></p>';
}
$csrf = admin_csrf();
$all = isset($_GET['all']);
$want = (string)($_GET['s'] ?? '');
$orders = [];
foreach (glob($CFG['orders_dir'] . '/TCE-*.json') ?: [] as $p) {
    $o = json_decode(file_get_contents($p), true);
    if (!$o) continue;
    if (!$all && ($o['status'] ?? '') === 'awaiting payment' && empty($o['source'])) continue;
    if (($o['status'] ?? '') !== 'awaiting payment' && ensure_slug($o)) order_save($o);
    $orders[] = $o;
}
usort($orders, fn($a, $b) => strcmp($b['created'] ?? $b['ref'], $a['created'] ?? $a['ref']));

// Tiles: where every order is.
$groups = ['footage' => ['Waiting for footage', ['paid']], 'in' => ['Footage in', ['footage sent']],
           'editing' => ['Editing', ['editing']], 'done' => ['Emailed', ['delivered']]];
$tiles = '';
foreach ($groups as $k => [$label, $sts]) {
    $n = count(array_filter($orders, fn($o) => in_array($o['status'] ?? '', $sts, true)));
    $tiles .= '<a class="tile t-' . $k . ($want === $k ? ' on' : '') . '" href="/api/admin.php?s=' . ($want === $k ? '' : $k) . ($all ? '&all=1' : '') . '"><b>' . $n . '</b><span>' . h($label) . '</span></a>';
}
$body .= '<div class="tiles">' . $tiles . '</div>';

$body .= '<details class="addbox"><summary class="btn pink">+ Add an order</summary><div class="panel">'
  . '<form method="post" class="addform"><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="do" value="add">'
  . '<label>First name<input name="name1" required maxlength="60"></label><label>Second name<input name="name2" required maxlength="60"></label>'
  . '<label>Email<input type="email" name="email" required maxlength="120"></label><label>Wedding date<input type="date" name="wedding_date"></label>'
  . '<label>Footage by<select name="method"><option value="wetransfer">WeTransfer link</option><option value="dropbox">Dropbox link</option><option value="usb">USB stick by post</option></select></label>'
  . '<label>Payment<select name="pay"><option value="paid">Paid another way</option><option value="free">No charge (test or gift)</option><option value="unpaid">Not paid yet</option></select></label>'
  . '<label>Amount paid (optional)<input name="amount" placeholder="149" maxlength="20"></label><label class="wide">Note (only you see this)<input name="note" maxlength="500"></label>'
  . '<label class="tick wide"><input type="checkbox" name="send" value="yes" checked> Send them the "Your order is confirmed" email with their order page</label>'
  . '<button class="btn pink wide" type="submit">Add the order</button></form></div></details>';

if ($want !== '' && isset($groups[$want])) $orders = array_values(array_filter($orders, fn($o) => in_array($o['status'] ?? '', $groups[$want][1], true)));
$body .= '<p class="count">' . count($orders) . ' order' . (count($orders) === 1 ? '' : 's') . ($want !== '' && isset($groups[$want]) ? ' · ' . h($groups[$want][0]) . ' <a href="/api/admin.php' . ($all ? '?all=1' : '') . '">Show all</a>' : '')
  . ' · <a href="/api/admin.php?' . ($all ? '' : 'all=1') . ($want ? '&s=' . h($want) : '') . '">' . ($all ? 'Hide unpaid website bookings' : 'Show unpaid website bookings') . '</a></p>';
if (!$orders) $body .= '<div class="card empty"><p>No orders here yet. Paid bookings appear as soon as a couple pays.</p></div>';

$NEXT = ['awaiting payment' => 'Waiting for payment.', 'paid' => 'Next: their footage link (or USB stick).',
         'footage sent' => 'Next: download their footage and start the edit.', 'editing' => 'Next: upload the finished films. They go on the viewing page straight away.',
         'delivered' => 'Done. The couple has been emailed their viewing page.'];
foreach ($orders as $o) {
    $st = $o['status'] ?? 'awaiting payment';
    $cls = ['paid' => 's-paid', 'footage sent' => 's-footage', 'editing' => 's-editing', 'delivered' => 's-delivered'][$st] ?? 's-awaiting';
    $folder = dbx_order_folder($o);
    $hasFolder = !empty($o['dropbox_folder']);
    $films = ($hasFolder && dbx_ready() && $st !== 'awaiting payment') ? dbx_films($folder) : null;
    $form = function ($do, $label, $cls = '', $confirm = '') use ($o, $csrf, $all) {
        return '<form method="post"' . ($confirm ? ' onsubmit="return confirm(\'' . h($confirm) . '\')"' : '') . '><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="ref" value="' . h($o['ref']) . '">'
          . ($all ? '<input type="hidden" name="all" value="1">' : '') . '<button class="btn ' . $cls . '" name="do" value="' . h($do) . '">' . h($label) . '</button></form>';
    };
    $stepsDone = [$st !== 'awaiting payment', !empty($o['footage']) || in_array($st, ['footage sent', 'editing', 'delivered'], true), in_array($st, ['editing', 'delivered'], true), $st === 'delivered'];
    $steps = '';
    foreach (['Booked', 'Footage in', 'Editing', 'Emailed'] as $i => $l) $steps .= '<li class="' . ($stepsDone[$i] ? 'done' : '') . '"><i>' . ($stepsDone[$i] ? '✓' : $i + 1) . '</i>' . $l . '</li>';

    $facts = [['Wedding', h(nice_date($o['wedding_date'] ?? ''))], ['Email', '<a href="mailto:' . h($o['email']) . '">' . h($o['email']) . '</a>'],
              ['Footage by', h(method_name($o['transfer'] ?? ''))], ['Booked', h(nice_date($o['created'] ?? ''))],
              ['Payment', h(!empty($o['source']) ? ($o['payment'] ?? 'Added by you') . (!empty($o['amount']) ? ', ' . $o['amount'] : '') : ($o['amount'] ?? '') . (($o['amount'] ?? '') ? ' by card' : 'Card'))]];
    if (!empty($o['referral_code'])) $facts[] = ['Code', h($o['referral_code'])];
    $factHtml = '';
    foreach ($facts as [$k, $v]) $factHtml .= '<div><dt>' . $k . '</dt><dd>' . $v . '</dd></div>';

    $foot = '';
    if (!empty($o['footage'])) {
        foreach ($o['footage'] as $f) $foot .= '<li><a href="' . h($f['link']) . '" rel="noopener noreferrer" target="_blank">' . h(mb_strimwidth($f['link'], 0, 54, '…')) . '</a><span>' . h(date('j M, H:i', strtotime($f['added']))) . ($f['note'] ? ' · ' . h($f['note']) : '') . '</span></li>';
        $foot = '<ul class="list">' . $foot . '</ul>';
    } else $foot = '<p class="muted">' . (($o['transfer'] ?? '') === 'usb' ? 'Coming by post on a USB stick.' : 'No link yet. It appears here when they paste it on their order page.') . '</p>';

    $filmHtml = '';
    if ($st !== 'awaiting payment') {
        if (is_array($films) && $films) {
            $filmHtml .= '<ul class="list">';
            if (empty($o['films_at'])) { $o['films_at'] = date('c'); order_save($o); }
            $films = films_ordered($o, $films);
            $hid = '<input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="ref" value="' . h($o['ref']) . '">' . ($all ? '<input type="hidden" name="all" value="1">' : '');
            foreach ($films as $i => $f) {
                $hid2 = $hid . '<input type="hidden" name="path" value="' . h($f['path']) . '">';
                $filmHtml .= '<li class="film"><div class="fl"><b>' . h(film_label($o, $f)) . '</b>' . ($i === 0 ? '<em class="main">Plays first</em>' : '')
                  . '<span>' . h($f['name']) . ' · ' . h(nice_size($f['size'])) . '</span></div>'
                  . '<form method="post" class="fname">' . $hid2 . '<input name="name" list="filmnames" maxlength="80" placeholder="Name on the page, e.g. Wedding film" value="' . h($o['film_names'][$f['path']] ?? '') . '">'
                  . '<button class="btn line" name="do" value="filmname">Save name</button></form>'
                  . ($i > 0 ? '<form method="post">' . $hid2 . '<button class="btn ghost" name="do" value="mainfilm">Make this the main film</button></form>' : '')
                  . '</li>';
            }
            $filmHtml .= '</ul><datalist id="filmnames"><option value="Wedding film"><option value="Couple film"><option value="Ceremony"><option value="Speeches"><option value="Highlights"></datalist>';
        } elseif (is_array($films)) $filmHtml .= '<p class="muted">No films yet.</p>';
        if (dbx_ready()) $filmHtml .= '<label class="drop" data-ref="' . h($o['ref']) . '"><input type="file" accept="video/mp4,video/quicktime,.mp4,.m4v,.mov" multiple hidden>'
            . '<b>Upload films</b><span>Drop MP4s here or click to choose. Start names with 01, 02 to set the order.</span><div class="bars"></div></label>';
        $filmHtml .= '<p class="path">Dropbox: ' . h($folder) . ($hasFolder ? '' : ' (not made yet)') . '</p>';
    }

    $btns = '';
    if ($st === 'awaiting payment') { if (!empty($o['source'])) $btns .= $form('markpaid', 'Mark as paid and email the couple', 'pink'); }
    else {
        $mail = function ($do, $label, $cls) use ($o, $csrf, $all) {
            return '<form method="post" class="mailform"><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="ref" value="' . h($o['ref']) . '">'
              . ($all ? '<input type="hidden" name="all" value="1">' : '')
              . '<fieldset class="donebox"><legend>What was done to the film (ticked ones go in the email)</legend>' . implode('', array_map(function ($k) use ($o) {
                    $on = isset($o['film_done']) ? in_array($k, $o['film_done'], true) : in_array($k, ['order', 'trim', 'unusable', 'crossfade', 'title'], true);
                    return '<label><input type="checkbox" name="done[]" value="' . $k . '"' . ($on ? ' checked' : '') . '> ' . h(FILM_DONE[$k]) . '</label>';
                }, array_keys(FILM_DONE))) . '</fieldset>'
              . '<label>Add a note to the email (optional)<textarea name="note" rows="3" maxlength="2000" placeholder="For example: The couple film is a little extra from us."></textarea></label>'
              . '<div class="mailbtns"><button class="btn ' . $cls . '" name="do" value="' . $do . '" onclick="return confirm(\'' . h('Email ' . $o['names'][0] . ' and ' . $o['names'][1] . ' now?') . '\')">' . h($label) . '</button>'
              . '<button class="btn line" name="do" value="preview" formtarget="_blank">Preview the email</button>'
              . '<button class="btn line" name="do" value="testmail">Send me a test</button></div></form>';
        };
        if ($st !== 'delivered' && $films) $btns .= $mail('release', 'Email the couple: ' . (count($films) > 1 ? 'your films are' : 'your film is') . ' ready', 'pink');
        if (in_array($st, ['paid', 'footage sent'], true)) $btns .= $form('editing', 'Mark as editing', $films ? 'line' : '');
        if (!$hasFolder) $btns .= $form('folder', 'Make Dropbox folder', 'line');
        if ($st === 'delivered') {
            $btns .= $mail('resend', 'Send film email again', 'line');
        }
    }
    $btns .= $form('remove', 'Remove order', 'ghost', 'Remove this order from the list? Its Dropbox folder and films stay in Dropbox.');

    $body .= '<article class="card">'
      . '<header class="head"><div><h2>' . h($o['names'][0] . ' and ' . $o['names'][1]) . '</h2><span class="ref">' . h($o['ref']) . '</span>' . (!empty($o['source']) ? '<span class="ref">Added by you</span>' : '') . '</div><span class="pill ' . $cls . '">' . h($st) . '</span></header>'
      . '<ol class="steps">' . $steps . '</ol><p class="next">' . h(($st !== 'delivered' && $st !== 'awaiting payment' && $films) ? 'Next: the films are on the viewing page. Watch them through, then email the couple.' : ($NEXT[$st] ?? '')) . '</p>'
      . '<dl class="facts">' . $factHtml . '</dl>'
      . (!empty($o['note']) ? '<p class="note">' . h($o['note']) . '</p>' : '')
      . '<details class="editbox"><summary class="btn line">Edit details</summary>'
          . '<form method="post" class="editform"><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="ref" value="' . h($o['ref']) . '">'
          . '<label>First name<input name="name1" required maxlength="60" value="' . h($o['names'][0]) . '"></label>'
          . '<label>Second name<input name="name2" required maxlength="60" value="' . h($o['names'][1]) . '"></label>'
          . '<label>Email<input type="email" name="email" required maxlength="120" value="' . h($o['email']) . '"></label>'
          . '<label>Wedding date<input type="date" name="wedding_date" value="' . h($o['wedding_date'] ?? '') . '"></label>'
          . '<label class="wide">Your note<textarea name="note" rows="2" maxlength="500">' . h($o['note'] ?? '') . '</textarea></label>'
          . '<p class="hint wide">The viewing page address and Dropbox folder stay the same. Change the address below if you need to.</p>'
          . '<div class="wide"><button class="btn" name="do" value="details">Save details</button></div></form></details>'
      . (!empty($o['slug']) ? '<div class="links"><div><span>Viewing page</span><code>' . h(film_link($o)) . '</code>'
          . '<button type="button" class="btn line copy" data-copy="' . h(film_link($o)) . '">Copy</button><a class="btn line" target="_blank" href="' . h(film_link($o)) . '">Open</a></div>'
          . '<div><span>Footage page</span><code>' . h(order_link($o)) . '</code>'
          . '<button type="button" class="btn line copy" data-copy="' . h(order_link($o)) . '">Copy</button><a class="btn line" target="_blank" href="' . h(order_link($o)) . '">Open</a></div>'
          . '<p class="hint">' . 'The viewing page shows every film in their Dropbox folder as soon as it is there. Until then it says the film is being made. The footage page is where they send their footage link.' . '</p>'
          . '<form method="post" class="slugform"><input type="hidden" name="csrf" value="' . h($csrf) . '"><input type="hidden" name="ref" value="' . h($o['ref']) . '">'
          . '<label>Change the address: contentedit.co.uk/<input name="slug" value="' . h($o['slug']) . '" pattern="[a-z0-9-]{3,60}" required></label><button class="btn line" name="do" value="slug">Save address</button></form></div>' : '')
      . ($st !== 'awaiting payment' ? '<div class="two"><section><h3>Footage from the couple</h3>' . $foot . '</section><section><h3>Films for the couple</h3>' . $filmHtml . '</section></div>' : '')
      . (!empty($o['delivered_at']) ? '<p class="dates">Emailed ' . h(uk_date(strtotime($o['delivered_at']))) . ' · Downloads until ' . h(uk_date(download_until($o))) . '</p>' : '')
      . (!empty($o['change_request']) ? '<div class="change"><b>Change request, ' . h(uk_date(strtotime($o['change_request']['at']))) . '</b>' . nl2br(h($o['change_request']['text'])) . '</div>' : '')
      . '<div class="btns">' . $btns . '</div></article>';
}

$body .= '<script>
(function(){
var CSRF=' . json_encode($csrf) . ', CH=6*1024*1024, busy=0;
window.addEventListener("beforeunload",function(e){if(busy){e.preventDefault();e.returnValue="";}});
function send(ref,q,blob){
  var url="/api/upload.php?ref="+encodeURIComponent(ref)+"&"+q, tries=0;
  function go(){return fetch(url,{method:"POST",headers:{"X-CSRF":CSRF,"Content-Type":"application/octet-stream"},body:blob,credentials:"same-origin"})
    .then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.error||"Upload failed");return j;});})
    .catch(function(e){if(++tries<4)return new Promise(function(ok){setTimeout(ok,1500*tries)}).then(go);throw e;});}
  return go();
}
function up(ref,file,bar){
  var size=file.size,sid="",off=0,fill=bar.querySelector("i"),txt=bar.querySelector("em");
  function show(){var p=size?Math.round(off/size*100):100;fill.style.width=p+"%";txt.textContent=p+"%";}
  var first=file.slice(0,Math.min(CH,size));
  return send(ref,"step=start",first).then(function(j){sid=j.sid;off=j.offset;show();
    function next(){
      var end=Math.min(off+CH,size);
      if(size-off<=CH){return send(ref,"step=finish&sid="+encodeURIComponent(sid)+"&offset="+off+"&name="+encodeURIComponent(file.name),file.slice(off,size)).then(function(){off=size;show();txt.textContent="Done";bar.classList.add("ok");});}
      return send(ref,"step=append&sid="+encodeURIComponent(sid)+"&offset="+off,file.slice(off,end)).then(function(j){off=j.offset;show();return next();});
    }
    return next();
  });
}
document.querySelectorAll(".copy").forEach(function(b){b.addEventListener("click",function(){var t=b.getAttribute("data-copy");(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent="Copied";setTimeout(function(){b.textContent="Copy"},1600);},function(){prompt("Copy this link:",t);});});});
document.querySelectorAll(".drop").forEach(function(d){
  var input=d.querySelector("input"),bars=d.querySelector(".bars"),ref=d.getAttribute("data-ref");
  function run(files){
    files=[].slice.call(files).filter(function(f){return /\.(mp4|m4v|mov)$/i.test(f.name);});
    if(!files.length){alert("Please choose MP4, M4V or MOV films.");return;}
    busy++;d.classList.add("busy");
    var chain=Promise.resolve();
    files.forEach(function(f){
      var bar=document.createElement("div");bar.className="bar";bar.innerHTML="<span></span><em>Waiting</em><b><i></i></b>";
      bar.querySelector("span").textContent=f.name+" · "+(f.size/1073741824>=1?(f.size/1073741824).toFixed(1)+" GB":Math.max(1,Math.round(f.size/1048576))+" MB");
      bars.appendChild(bar);
      chain=chain.then(function(){return up(ref,f,bar);});
    });
    chain.then(function(){busy--;location.href="/api/admin.php?msg="+encodeURIComponent(files.length+" film"+(files.length>1?"s":"")+ added for "+ref+". They are on the viewing page now. Name them if you like, then email the couple.");})
      .catch(function(e){busy--;d.classList.remove("busy");alert(e.message+" Any films marked Done are safe in Dropbox.");});
  }
  input.addEventListener("change",function(){run(input.files);});
  ["dragenter","dragover"].forEach(function(t){d.addEventListener(t,function(e){e.preventDefault();d.classList.add("over");});});
  ["dragleave","drop"].forEach(function(t){d.addEventListener(t,function(e){e.preventDefault();d.classList.remove("over");});});
  d.addEventListener("drop",function(e){if(!busy)run(e.dataTransfer.files);});
});
})();
</script>';
admin_page('Orders', $body);
