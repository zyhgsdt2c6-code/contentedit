<?php
// Shared helpers for the form handlers.
$CFG = require __DIR__ . '/config.php';
// Private settings (the Stripe webhook secret) live outside public_html, so a deploy never overwrites them.
$PRIV = dirname(__DIR__, 2) . '/tce-private.php';
if (is_file($PRIV)) { $CFG = array_merge($CFG, require $PRIV); }

function only_post() {
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: /'); exit; }
}

function field($k, $max = 300) {
    $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : '';
    $v = str_replace(["\r", "\0"], '', $v);
    return mb_substr($v, 0, $max);
}

function is_spam() {
    // The hidden "website" box is left empty by people and filled in by bots.
    return field('website') !== '';
}

function valid_email($e) {
    return (bool)filter_var($e, FILTER_VALIDATE_EMAIL);
}

function back_with_error($path, $msg) {
    header('Location: ' . $path . '?error=' . rawurlencode($msg) . '#main');
    exit;
}

function send_mail($to, $subject, $lines, $reply_to = '') {
    global $CFG;
    $body = implode("\n", $lines) . "\n";
    $headers = 'From: The Content Edit <' . $CFG['from_email'] . ">\r\n" .
               "Content-Type: text/plain; charset=UTF-8\r\n";
    if ($reply_to && valid_email($reply_to)) { $headers .= 'Reply-To: ' . $reply_to . "\r\n"; }
    return mail_out($to, $subject, $headers, $body);
}

// Sends through Gmail (smtp_user and smtp_pass, a Google app password, in tce-private.php) when set, else PHP mail().
// The from_email must be a "Send mail as" address on that Gmail account.
function mail_out($to, $subject, $headers, $body) {
    global $CFG;
    if (preg_match('/[\r\n]/', $to . $subject) || !valid_email($to)) return false;
    $subj = '=?UTF-8?B?' . base64_encode($subject) . '?=';
    if (empty($CFG['smtp_user']) || empty($CFG['smtp_pass'])) return @mail($to, $subj, $body, $headers);
    try {
        $host = $CFG['smtp_host'] ?? 'smtp.gmail.com'; $port = (int)($CFG['smtp_port'] ?? 465);
        $fp = @stream_socket_client(($port === 465 ? 'ssl://' : 'tcp://') . $host . ':' . $port, $en, $es, 20);
        if (!$fp) throw new RuntimeException("Can't reach the mail server: $es");
        stream_set_timeout($fp, 20);
        $read = function () use ($fp) { $out = ''; while (($l = fgets($fp, 515)) !== false) { $out .= $l; if (isset($l[3]) && $l[3] === ' ') break; } return $out; };
        $cmd = function ($c, $ok) use ($fp, $read) { fwrite($fp, $c . "\r\n"); $r = $read(); if (!in_array((int)substr($r, 0, 3), $ok, true)) throw new RuntimeException('Mail server said: ' . trim($r)); return $r; };
        $read();
        $cmd('EHLO contentedit.co.uk', [250]);
        if ($port !== 465 && empty($CFG['smtp_test_plain'])) { $cmd('STARTTLS', [220]); stream_socket_enable_crypto($fp, true, STREAM_CRYPTO_METHOD_TLS_CLIENT); $cmd('EHLO contentedit.co.uk', [250]); }
        $cmd('AUTH LOGIN', [334]); $cmd(base64_encode($CFG['smtp_user']), [334]); $cmd(base64_encode($CFG['smtp_pass']), [235]);
        $cmd('MAIL FROM:<' . $CFG['from_email'] . '>', [250]); $cmd("RCPT TO:<$to>", [250, 251]); $cmd('DATA', [354]);
        $msg = "To: <$to>\r\nSubject: $subj\r\nDate: " . date('r') . "\r\nMessage-ID: <" . bin2hex(random_bytes(12)) . "@contentedit.co.uk>\r\n" . rtrim($headers, "\r\n") . "\r\n\r\n"
             . preg_replace('/^\./m', '..', str_replace(["\r\n", "\n"], ["\n", "\r\n"], $body));
        fwrite($fp, $msg . "\r\n.\r\n");
        $r = $read(); if ((int)substr($r, 0, 3) !== 250) throw new RuntimeException('Mail server said: ' . trim($r));
        $cmd('QUIT', [221]); fclose($fp);
        return true;
    } catch (Throwable $e) {
        error_log('The Content Edit email failed: ' . $e->getMessage());
        return false;
    }
}

// ---- Orders ----
function order_path($ref) {
    global $CFG;
    if (!preg_match('/^TCE-\d{5}$/', $ref)) return '';
    return $CFG['orders_dir'] . '/' . $ref . '.json';
}

function order_load($ref) {
    $p = order_path($ref);
    if ($p === '' || !is_file($p)) return null;
    return json_decode(file_get_contents($p), true);
}

function order_save($o) {
    file_put_contents(order_path($o['ref']), json_encode($o, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE), LOCK_EX);
}

// Each couple's address is their first names, e.g. contentedit.co.uk/megan-kyle (like Film Premiere's).
// Site pages and folders are never used; if taken: kyle-megan, megan-and-kyle, megankyle, then a number.
const RESERVED_SLUGS = ['book', 'booking', 'examples', 'questions', 'order', 'watch', 'pricing', 'the-edit', 'contact', 'logos', 'how-it-works', 'for-creators', 'guides', 'terms', 'privacy',
    'thanks', 'film', 'order', 'api', 'assets', 'admin', 'sitemap', 'robots', 'llms', 'favicon', 'index', '404', 'about', 'contact'];

function slug_part($s) {
    $a = function_exists('iconv') ? @iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', $s) : '';
    return trim(preg_replace('/[^a-z0-9]+/', '-', strtolower($a ?: $s)), '-');
}

function slug_free($slug, $ref = '') {
    if (!preg_match('/^[a-z0-9]+(-[a-z0-9]+)+$/', $slug) && !preg_match('/^[a-z0-9]{3,}$/', $slug)) return false;
    if (in_array($slug, RESERVED_SLUGS, true)) return false;
    $other = order_by_slug($slug);
    return !$other || $other['ref'] === $ref;
}

function ensure_slug(&$o) {
    if (!empty($o['slug'])) return false;
    $a = slug_part($o['names'][0]) ?: 'couple'; $b = slug_part($o['names'][1]) ?: 'film';
    $tries = ["$a-$b", "$b-$a", "$a-and-$b", "$a$b"];
    for ($n = 2; $n < 50; $n++) $tries[] = "$a-$b-$n";
    foreach ($tries as $t) { $t = substr($t, 0, 60); if (slug_free($t, $o['ref'])) { $o['slug'] = $t; break; } }
    if (empty($o['token'])) $o['token'] = bin2hex(random_bytes(16));
    return true;
}

function order_by_slug($slug) {
    global $CFG;
    if (!preg_match('/^[a-z0-9-]{3,60}$/', $slug)) return null;
    foreach (glob($CFG['orders_dir'] . '/TCE-*.json') ?: [] as $p) {
        $o = json_decode(file_get_contents($p), true);
        if ($o && ($o['slug'] ?? '') === $slug) return $o;
    }
    return null;
}

function order_link($o) {
    global $CFG;
    if (!empty($o['slug'])) return rtrim($CFG['site_url'], '/') . '/' . $o['slug'] . '/footage';
    return rtrim($CFG['site_url'], '/') . '/api/order.php?r=' . rawurlencode($o['ref']) . '&t=' . rawurlencode($o['token']);
}

function method_name($m) {
    return ['wetransfer' => 'WeTransfer', 'dropbox' => 'Dropbox', 'usb' => 'USB stick'][$m] ?? 'WeTransfer';
}

function film_link($o) {
    global $CFG;
    if (!empty($o['slug'])) return rtrim($CFG['site_url'], '/') . '/' . $o['slug'];
    return rtrim($CFG['site_url'], '/') . '/api/film.php?r=' . rawurlencode($o['ref']) . '&t=' . rawurlencode($o['token']);
}

function uk_date($ts) { return date('j F Y', $ts); }
// Dates count from the "film is ready" email, else from when the films first went on the viewing page.
function live_from($o) { $d = $o['delivered_at'] ?? ($o['films_at'] ?? ''); return $d ? strtotime($d) : time(); }
function download_until($o) { global $CFG; return strtotime('+' . (int)$CFG['download_months'] . ' months', live_from($o)); }
function changes_until($o) { global $CFG; return strtotime('+' . (int)$CFG['change_days'] . ' days', live_from($o)); }

// Each film's name on the viewing page (Adam can name them, e.g. "Wedding film", "Couple film"),
// and the order: the main film first, then the rest by file name.
function film_label($o, $f) { $n = trim($o['film_names'][$f['path']] ?? ''); return $n !== '' ? $n : film_title($f['name']); }
function films_ordered($o, $films) {
    $main = $o['main_film'] ?? '';
    usort($films, function ($a, $b) use ($main) {
        if ($a['path'] === $main) return -1; if ($b['path'] === $main) return 1;
        return strnatcasecmp($a['name'], $b['name']);
    });
    return $films;
}

function h($s) { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }

// ---- Branded HTML email ----
// Email programs ignore most web fonts, so the titles fall back to Impact and the text to Arial.
function email_html($preheader, $title, $inner) {
    global $CFG;
    $site = rtrim($CFG['site_url'], '/');
    $T = "font-family:'Archivo Black',Archivo,'Arial Black',Arial,sans-serif;font-weight:900;letter-spacing:-.02em;";
    $B = "font-family:Archivo,Helvetica,Arial,sans-serif;";
    return '<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      . '<meta name="color-scheme" content="light only"><title>' . h($title) . '</title>'
      . '<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;700;800&family=Archivo+Black&display=swap" rel="stylesheet"></head>'
      . '<body style="margin:0;padding:0;background:#F5F3EF">'
      . '<div style="display:none;max-height:0;overflow:hidden;opacity:0">' . h($preheader) . '</div>'
      . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F5F3EF"><tr><td align="center" style="padding:32px 12px">'
      . '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#FFFFFF;border-top:6px solid #153541">'
      . '<tr><td style="padding:32px 36px 26px;border-bottom:3px solid #E28B72" align="left">'
      . '<a href="' . h($site) . '" style="text-decoration:none"><img src="' . h($site) . '/assets/email-logo.png" width="150" alt="The Content Edit" style="display:block;width:150px;height:auto;border:0"></a>'
      . '<h1 style="' . $T . 'color:#153541;font-size:34px;line-height:1.05;margin:26px 0 0">' . h($title) . '</h1>'
      . '</td></tr>'
      . '<tr><td style="padding:30px 36px 12px;' . $B . 'font-size:16px;line-height:1.7;color:#153541">' . $inner . '</td></tr>'
      . '<tr><td style="background:#153541;padding:24px 28px;' . $B . 'font-size:13px;line-height:1.7;color:#AFDCE1" align="center">'
      . '<span style="' . $T . 'color:#F5F3EF;font-size:18px">THE CONTENT EDIT<span style="color:#E28B72">.</span></span><br>Made to be watched, not scrolled.<br>'
      . '<a href="' . h($site) . '" style="color:#F5F3EF">' . h(preg_replace('#^https?://#', '', $site)) . '</a>'
      . '</td></tr></table>'
      . '<p style="' . $B . 'font-size:12px;color:#285566;margin:16px 0 0">The Content Edit is run by Northern Education Videos Limited, company 13932342.</p>'
      . '</td></tr></table></body></html>';
}

function email_button($url, $label) {
    return '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:26px 0"><tr><td style="background:#E28B72;border-radius:2px">'
      . '<a href="' . h($url) . '" style="display:inline-block;padding:15px 30px;font-family:Archivo,Helvetica,Arial,sans-serif;font-weight:700;font-size:16px;color:#153541;text-decoration:none">' . h($label) . '</a>'
      . '</td></tr></table>';
}

function send_html_mail($to, $subject, $html, $text, $reply_to = '') {
    global $CFG;
    $b = 'tce' . bin2hex(random_bytes(8));
    $headers = 'From: The Content Edit <' . $CFG['from_email'] . ">\r\n"
             . 'Reply-To: ' . ($reply_to && valid_email($reply_to) ? $reply_to : $CFG['to_email']) . "\r\n"
             . "MIME-Version: 1.0\r\nContent-Type: multipart/alternative; boundary=\"$b\"\r\n";
    $body = "--$b\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($text))
          . "--$b\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html))
          . "--$b--\r\n";
    return mail_out($to, $subject, $headers, $body);
}

// The couple's "order confirmed" email, sent once Stripe confirms payment.
function paid_email($o) {
    $first = h($o['names'][0]) . ' and ' . h($o['names'][1]);
    $ref = h($o['ref']); $link = order_link($o); $m = $o['transfer'];
    $T = "font-family:'Archivo Black',Archivo,'Arial Black',Arial,sans-serif;font-weight:900;letter-spacing:-.02em;";
    if ($m === 'usb') {
        $how = 'Please post your USB stick to the address on your order page. Put a note inside with your reference, ' . $ref . '.';
        $btn = 'See the postal address';
        $how_t = "Please post your USB stick to the address on your order page. Put a note inside with your reference, {$o['ref']}.";
    } else {
        $name = method_name($m);
        $how = "Your content creator will have sent you a link to your clips. Paste that $name link into your order page, and we'll take it from there.";
        $btn = 'Send us your footage';
        $how_t = "Your content creator will have sent you a link to your clips. Paste that $name link into your order page, and we'll take it from there.";
    }
    $inner = '<p style="margin:0 0 16px">Hi ' . $first . ',</p>'
      . '<p style="margin:0 0 16px">Thank you for ordering your film. Your payment has come through, so your order is confirmed.</p>'
      . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 22px"><tr><td style="background:#153541;padding:16px 18px" align="center">'
      . '<span style="font-family:Archivo,Helvetica,Arial,sans-serif;color:#AFDCE1;font-size:12px;letter-spacing:.24em;text-transform:uppercase">Your reference</span><br>'
      . '<span style="' . $T . 'color:#F5F3EF;font-size:34px;letter-spacing:.02em">' . $ref . '</span></td></tr></table>'
      . '<h2 style="' . $T . 'font-size:26px;line-height:1.2;margin:0 0 8px;color:#153541">Next, your footage</h2>'
      . '<p style="margin:0">' . $how . '</p>'
      . email_button($link, $btn)
      . '<h2 style="' . $T . 'font-size:26px;line-height:1.2;margin:0 0 8px;color:#153541">What to send</h2>'
      . '<p style="margin:0 0 16px">Every original clip your creator filmed, including the full vows and speeches if you have them. There\'s no need to sort or rename anything.</p>'
      . '<h2 style="' . $T . 'font-size:26px;line-height:1.2;margin:0 0 8px;color:#153541">What happens then</h2>'
      . '<p style="margin:0 0 16px">We check everything has come through, then edit it all into one film in the order the day happened. Once we have the full footage, your film is with you in under a week.</p>'
      . '<p style="margin:0 0 16px">Is there a moment from the day you\'d most like us to get right? Just reply to this email and tell us.</p>'
      . '<p style="margin:0 0 22px">Speak soon,<br><strong>The Content Edit</strong></p>'
      . '<p style="margin:0 0 20px;font-size:13px;color:#555555">Keep this email. The button opens your private order page, where you can also add a new link if one runs out.</p>';
    $text = "Hi {$o['names'][0]} and {$o['names'][1]},\n\nThank you for ordering your film. Your payment has come through, so your order is confirmed.\n\n"
      . "Your reference: {$o['ref']}\n\nNEXT, YOUR FOOTAGE\n$how_t\n\nYour order page: $link\n\n"
      . "WHAT TO SEND\nEvery original clip your creator filmed, including the full vows and speeches if you have them. There's no need to sort or rename anything.\n\n"
      . "WHAT HAPPENS THEN\nWe check everything has come through, then edit it all into one film in the order the day happened. Once we have the full footage, your film is with you in under a week.\n\n"
      . "Is there a moment from the day you'd most like us to get right? Just reply to this email and tell us.\n\nSpeak soon,\nThe Content Edit\n";
    return [email_html("Your reference is {$o['ref']}. Here's how to send your footage.", "Your order is confirmed", $inner), $text];
}

// The couple's "Your film is ready" email, sent when Adam presses Release in the admin page.
// What was done to the film: Adam ticks these when he emails the couple.
const FILM_DONE = [
    'order' => 'Every clip put in the order of the day',
    'trim' => 'Shaky starts and ends trimmed from each clip',
    'unusable' => 'Unusable shots removed',
    'crossfade' => 'Sound crossfaded between clips, so it flows when you listen',
    'title' => 'Titles with your names',
    'music' => 'Music added',
    'couple' => 'A separate couple film made',
    'slowmo' => 'Couple shots slowed into slow motion',
    'drone' => 'Archive drone footage of your venue added',
];
function ready_email($o, $count, $note = '', $done = []) {
    $done = array_values(array_filter(array_map(function ($k) { return FILM_DONE[$k] ?? null; }, (array)$done)));
    $note = trim($note);
    $first = h($o['names'][0]) . ' and ' . h($o['names'][1]);
    $T = "font-family:'Archivo Black',Archivo,'Arial Black',Arial,sans-serif;font-weight:900;letter-spacing:-.02em;";
    $films = $count > 1 ? "Your $count films are" : 'Your film is';
    $link = film_link($o); $dl = uk_date(download_until($o)); $ch = uk_date(changes_until($o));
    $inner = '<p style="margin:0 0 16px">Hi ' . $first . ',</p>'
      . '<p style="margin:0 0 16px">' . $films . ' ready to watch. Every clip from your day is now in one place, in the order it happened.</p>'
      . ($note !== '' ? '<p style="margin:0 0 16px;padding:14px 18px;background:#F5F3EF;border-left:4px solid #E28B72">' . nl2br(h($note)) . '</p>' : '')
      . ($done ? '<h2 style="' . $T . 'font-size:26px;line-height:1.2;margin:0 0 8px;color:#153541">What we did</h2><table role="presentation" style="margin:0 0 18px;border-collapse:collapse">' . implode('', array_map(function ($d) { return '<tr><td style="padding:3px 10px 3px 0;vertical-align:top;color:#E28B72;font-weight:500">&#10003;</td><td style="padding:3px 0">' . h($d) . '</td></tr>'; }, $done)) . '</table>' : '')
      . '<p style="margin:0 0 16px">Find a free evening, get comfortable on the sofa and press play together.</p>'
      . email_button($link, $count > 1 ? 'Watch your films' : 'Watch your film')
      . '<h2 style="' . $T . 'font-size:26px;line-height:1.2;margin:0 0 8px;color:#153541">Keep a copy</h2>'
      . '<p style="margin:0 0 16px">We store your files for 6 months. You can download ' . ($count > 1 ? 'every film' : 'your film') . ' from the same page until <strong>' . $dl . '</strong>, so please save a copy somewhere safe before then.</p>'
      . '<p style="margin:0 0 16px">Once you\'ve watched it, which moment did you enjoy seeing again most? Just reply and tell us.</p>'
      . '<p style="margin:0 0 22px">Enjoy the film,<br><strong>The Content Edit</strong></p>';
    $text = "Hi {$o['names'][0]} and {$o['names'][1]},\n\n$films ready to watch. Every clip from your day is now in one place, in the order it happened.\n\n"
      . ($note !== '' ? "$note\n\n" : '')
      . ($done ? "WHAT WE DID\n" . implode('', array_map(function ($d) { return "- $d\n"; }, $done)) . "\n" : '')
      . "Find a free evening, get comfortable on the sofa and press play together.\n\nWatch here: $link\n\n"
      . "KEEP A COPY\nWe store your files for 6 months. You can download from the same page until $dl, so please save a copy somewhere safe before then.\n\n"
      . "Once you've watched it, which moment did you enjoy seeing again most? Just reply and tell us.\n\nEnjoy the film,\nThe Content Edit\n";
    return [email_html(($count > 1 ? 'Your films are' : 'Your film is') . " ready to watch, {$o['names'][0]} and {$o['names'][1]}.", $count > 1 ? 'Your films are ready' : 'Your film is ready', $inner), $text];
}
