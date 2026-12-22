<?php
// Sign-in for the admin pages. The password is 'admin_password' in tce-private.php (server only).
header('X-Robots-Tag: noindex, nofollow');
session_set_cookie_params(['lifetime' => 0, 'path' => '/api/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
session_name('tce_admin');
session_start();

function admin_ok() { return !empty($_SESSION['tce_admin']); }

function admin_csrf() {
    if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(16));
    return $_SESSION['csrf'];
}

function admin_check_csrf() {
    if (!hash_equals($_SESSION['csrf'] ?? '', (string)($_POST['csrf'] ?? ''))) { http_response_code(400); exit('Please reload the page and try again.'); }
}

function admin_required() {
    global $CFG;
    if (admin_ok()) return;
    $err = '';
    if ($CFG['admin_password'] === '') {
        admin_page('Sign in', '<p class="warn">Set <code>admin_password</code> in tce-private.php to use this page.</p>');
        exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['password'])) {
        usleep(400000);
        if (hash_equals((string)$CFG['admin_password'], (string)$_POST['password'])) {
            session_regenerate_id(true);
            $_SESSION['tce_admin'] = 1;
            header('Location: ' . strtok($_SERVER['REQUEST_URI'], '#'));
            exit;
        }
        $err = '<p class="warn">That password is not right.</p>';
    }
    admin_page('Sign in', $err . '<form method="post" class="signin"><label for="pw">Password</label><input id="pw" type="password" name="password" autocomplete="current-password" required autofocus><button class="btn" type="submit">Sign in</button></form>');
    exit;
}

function admin_page($title, $body) {
    echo '<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      . '<meta name="robots" content="noindex,nofollow"><title>' . h($title) . ' · The Content Edit admin</title><link rel="icon" href="/favicon.svg"><style>
@font-face{font-family:Oswald;font-weight:700;src:url(/assets/fonts/oswald-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Figtree;font-weight:400;src:url(/assets/fonts/figtree-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Figtree;font-weight:700;src:url(/assets/fonts/figtree-latin-700-normal.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#F6F4F0;color:#111;font:16px/1.55 Figtree,Arial,sans-serif}
.top{background:#F0177A;color:#fff;padding:18px 24px;display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between;border-bottom:3px solid #111}
.top b{font:700 22px/1 Oswald,Impact,sans-serif;text-transform:uppercase;text-shadow:2px 2px 0 #111}.top b i{font-style:normal;color:#111;background:#FFE94A;padding:1px 7px 3px;margin-left:4px;text-shadow:none}
.top a{color:#fff;font-weight:700}
main{max-width:1100px;margin:0 auto;padding:28px 20px 80px}
h1{font:700 40px/1.1 Oswald,Impact,sans-serif;text-transform:uppercase;margin:0 0 18px}
h2{font:700 24px/1.1 Oswald,Impact,sans-serif;text-transform:uppercase;margin:0}
.card{background:#fff;border:2px solid #111;border-radius:14px;padding:20px 22px;margin:0 0 16px}
.row{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:baseline;justify-content:space-between}
.meta{color:#444;font-size:15px}.meta b{color:#111}
.pill{display:inline-block;font:700 13px/1 Figtree,Arial,sans-serif;text-transform:uppercase;letter-spacing:.04em;padding:6px 10px;border-radius:999px;border:2px solid #111}
.s-paid,.s-footage{background:#FFE94A}.s-editing{background:#2D4BFF;color:#fff}.s-delivered{background:#1F9D55;color:#fff}.s-awaiting{background:#eee}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.btns form{margin:0}
.btn{display:inline-block;font:700 15px/1 Figtree,Arial,sans-serif;background:#111;color:#fff;border:2px solid #111;border-radius:999px;padding:11px 18px;text-decoration:none;cursor:pointer}
.btn.pink{background:#F0177A}.btn.line{background:#fff;color:#111}
.films{margin:12px 0 0;padding:0;list-style:none;font-size:15px}.films li{padding:6px 0;border-top:1px solid #E4DED6}
.warn{background:#FFE94A;border:2px solid #111;border-radius:10px;padding:12px 16px;font-weight:700}
.ok{background:#1F9D55;color:#fff;border-radius:10px;padding:12px 16px;font-weight:700}
.change{background:#FFF0F7;border-left:4px solid #F0177A;padding:10px 14px;margin-top:12px;white-space:pre-wrap}
code{background:#eee;padding:1px 5px;border-radius:4px}
.add summary{list-style:none;display:inline-block}.add summary::-webkit-details-marker{display:none}.add[open] summary{margin-bottom:16px}
.addform{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px 18px}.addform label{display:flex;flex-direction:column;gap:4px;font-weight:700;font-size:14px}
.addform input,.addform select{font:inherit;font-weight:400;padding:10px 12px;border:2px solid #111;border-radius:10px;background:#fff}.addform .wide{grid-column:1/-1}.addform .tick{flex-direction:row;align-items:center;gap:10px;font-weight:400}.addform .tick input{width:20px;height:20px}
.signin{max-width:360px}.signin input{width:100%;font:inherit;padding:12px 14px;border:2px solid #111;border-radius:10px;margin:6px 0 14px}
</style></head><body><div class="top"><b>The Content <i>Edit</i></b>' . (admin_ok() ? '<span><a href="/api/admin.php">Orders</a> · <a href="/api/admin.php?out=1">Sign out</a></span>' : '') . '</div><main><h1>' . h($title) . '</h1>' . $body . '</main></body></html>';
}
