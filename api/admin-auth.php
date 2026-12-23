<?php
// Sign-in for the admin pages. The password is 'admin_password' in tce-private.php (server only).
header('X-Robots-Tag: noindex, nofollow');
session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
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
@font-face{font-family:"Archivo Black";font-display:swap;src:url(/assets/fonts/archivo-black-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Archivo;font-weight:400;font-display:swap;src:url(/assets/fonts/archivo-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Archivo;font-weight:700;font-display:swap;src:url(/assets/fonts/archivo-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Archivo;font-weight:800;font-display:swap;src:url(/assets/fonts/archivo-latin-800-normal.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-weight:500;font-display:swap;src:url(/assets/fonts/ibm-plex-mono-latin-500-normal.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#F5F3EF;color:#153541;font:16px/1.55 Archivo,Helvetica,Arial,sans-serif}
a{color:#153541}
.top{background:#153541;color:#F5F3EF;padding:16px 28px;display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between;border-bottom:1px solid #8FA3A9}
.top b{font:800 24px/1 Archivo,Arial,sans-serif;letter-spacing:-.02em;}.top b i{}
.top small{font-family:Archivo,Helvetica,Arial,sans-serif;font-weight:500;color:#AFDCE1;margin-left:12px;font-size:14px;letter-spacing:.04em;text-transform:uppercase}
.top a{color:#F5F3EF;font-weight:500}
main{max-width:1180px;margin:0 auto;padding:30px 22px 90px}
h1{font:800 52px/1.1 Archivo,Arial,sans-serif;letter-spacing:-.02em;margin:0 0 22px}
h2{font:800 30px/1.1 Archivo,Arial,sans-serif;letter-spacing:-.02em;margin:0}
h3{font:800 18px/1.2 Archivo,Arial,sans-serif;letter-spacing:-.02em;margin:0 0 10px}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:0 0 20px}
.tile{display:block;text-decoration:none;color:#153541;background:#fff;border:1px solid #8FA3A9;border-radius:16px;padding:16px 18px;}
.tile b{display:block;font:800 44px/1 Archivo,Arial,sans-serif;letter-spacing:-.02em;}.tile span{font-weight:500}
.t-footage b{color:#153541}.t-in b{color:#153541}.t-editing b{color:#153541}.t-done b{color:#285566}
.tile.on{background:#FFFFFF}.tile:hover{transform:translate(-1px,-1px);}
.addbox{margin:0 0 14px}.addbox summary{list-style:none;display:inline-block}.addbox summary::-webkit-details-marker{display:none}
.panel{background:#fff;border:1px solid #8FA3A9;border-radius:16px;padding:20px;margin-top:14px}
.addform{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px 18px}.addform label{display:flex;flex-direction:column;gap:4px;font-weight:500;font-size:14px}
.addform input,.addform select{font:inherit;font-weight:400;padding:10px 12px;border:1px solid #8FA3A9;border-radius:10px;background:#fff}.addform .wide{grid-column:1/-1}.addform .tick{flex-direction:row;align-items:center;gap:10px;font-weight:400}.addform .tick input{width:20px;height:20px}
.count{margin:6px 0 16px;color:#333;font-size:15px}
.card{background:#fff;border:1px solid #8FA3A9;border-radius:18px;padding:24px 26px;margin:0 0 22px;}
.card.empty{box-shadow:none}
.head{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:flex-start;justify-content:space-between}
.head div{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
.ref{font:500 13px/1 Archivo,Helvetica,Arial,sans-serif;background:#153541;color:#FFFFFF;border-radius:2px;padding:6px 11px;letter-spacing:.04em}
.pill{display:inline-block;font:500 13px/1 Archivo,Helvetica,Arial,sans-serif;text-transform:uppercase;letter-spacing:.05em;padding:8px 12px;border-radius:2px;border:1px solid #8FA3A9}
.s-paid{background:#FFFFFF;color:#153541;border-color:#E28B72}.s-footage{background:#FFFFFF}.s-editing{background:#153541;color:#F5F3EF;border-color:#153541}.s-delivered{background:#285566;color:#F5F3EF;border-color:#285566}.s-awaiting{background:#eee}
.steps{list-style:none;margin:18px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px 0}
.steps li{display:flex;align-items:center;gap:8px;font-weight:500;font-size:14px;color:#777;flex:1 1 120px;position:relative}
.steps li i{font-style:normal;width:28px;height:28px;border-radius:50%;border:2px solid #bbb;display:grid;place-items:center;font-size:13px;background:#fff}
.steps li.done{color:#153541}.steps li.done i{background:#E28B72;border-color:#E28B72;color:#F5F3EF}
.next{margin:10px 0 0;font-weight:500;color:#153541}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px 22px;margin:18px 0 0;padding:16px 0 0;border-top:2px solid #EEE7D6}
.facts dt{font-size:13px;color:#666;text-transform:uppercase;letter-spacing:.05em;font-weight:500}.facts dd{margin:2px 0 0;font-weight:500;overflow-wrap:anywhere}
.note{margin:14px 0 0;background:#F5F3EF;border-radius:10px;padding:10px 14px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:20px}
.two section{background:#FAF7F0;border-radius:14px;padding:16px 18px}
.list{list-style:none;margin:0;padding:0}.list li{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid #E4DED6;font-size:15px}.list li:last-child{border-bottom:0}
.list li.film{display:block;padding:12px 0}.fl b{font-size:16px;margin-right:8px}.fl span{display:block;font-size:13px;color:#777}.main{font-style:normal;font-size:12px;font-weight:500;background:#FFFFFF;padding:2px 8px;text-transform:uppercase}
.fname{display:flex;gap:8px;margin:8px 0 0;flex-wrap:wrap}.fname input{flex:1 1 200px;font:inherit;font-size:15px;padding:8px 10px;border:1px solid #8FA3A9}.li-btn{margin-top:6px}
.mailform{flex:1 1 100%;display:flex;flex-direction:column;gap:10px;align-items:flex-start;margin-bottom:6px}.mailbtns{display:flex;flex-wrap:wrap;gap:10px}.donebox{border:2px solid #E4DED6;padding:10px 14px 12px;margin:0;width:100%;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:4px 18px}.donebox legend{font-size:14px;font-weight:500;padding:0 6px}.mailform .donebox label{font-weight:400;font-size:15px;display:flex;gap:8px;align-items:center}
.mailform>label{width:100%;font-size:14px;font-weight:500}.mailform>label textarea{display:block;width:100%;margin-top:6px;font:inherit;font-weight:400;font-size:15px;padding:10px 12px;border:1px solid #8FA3A9;resize:vertical}
.list li.film form{display:inline-flex;margin-top:8px}.list li.film .fname{display:flex}
.list a{font-weight:500;overflow-wrap:anywhere}.list span{color:#666;white-space:nowrap}
.muted{margin:0;color:#666;font-size:15px}
.drop{display:block;margin-top:12px;border:1px dashed #8FA3A9;border-radius:14px;padding:16px;text-align:center;background:#fff;cursor:pointer}
.drop b{display:block;font:800 18px Archivo,Arial,sans-serif;letter-spacing:-.02em;color:#153541}.drop span{font-size:14px;color:#555}
.drop.over{background:#FFFFFF;border-style:solid}.drop.busy{cursor:progress}
.bar{margin-top:10px;text-align:left;font-size:14px}.bar span{font-weight:500;overflow-wrap:anywhere}.bar em{float:right;font-style:normal;color:#555}
.bar b{display:block;height:10px;border-radius:2px;background:#EEE;margin-top:4px;overflow:hidden}.bar b i{display:block;height:100%;width:0;background:#E28B72;transition:width .2s}
.bar.ok b i{background:#285566}
.path{margin:10px 0 0;font-size:13px;color:#777;overflow-wrap:anywhere}
.links{margin:18px 0 0;display:grid;gap:8px;background:#F5F3EF;border-radius:12px;padding:12px 14px}.links .hint{margin:0;font-size:14px;color:#555}
.editbox{margin:0 0 16px}.editbox summary{list-style:none;display:inline-block;cursor:pointer}.editbox summary::-webkit-details-marker{display:none}.editbox[open] summary{margin-bottom:12px}
.editform{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px 14px;padding:16px;border:1px solid #8FA3A9;border-radius:12px;background:#F5F3EF}.editform label{display:flex;flex-direction:column;font-size:14px;font-weight:500;gap:4px}.editform input,.editform textarea{font:inherit;font-weight:400;padding:8px 10px;border:1px solid #8FA3A9;border-radius:8px}.editform .wide{grid-column:1/-1;margin:0}
.slugform{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0}.slugform label{font-size:14px;color:#555}.slugform input{font:inherit;font-size:14px;padding:7px 9px;border:1px solid #8FA3A9;border-radius:8px;margin-left:4px;width:200px}.slugform .btn{padding:8px 14px;font-size:14px}.links div{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}
.links span{font-weight:500;min-width:110px}.links small{font-weight:400;color:#666}.links code{flex:1 1 280px;background:#fff;border:1px solid #8FA3A9;border-radius:8px;padding:8px 10px;font-size:14px;overflow-wrap:anywhere}.links .btn{padding:9px 16px;font-size:14px}
.dates{margin:16px 0 0;font-weight:500;font-size:15px}
.change{background:#FFFFFF;border-left:1px solid #8FA3A9;border-radius:8px;padding:12px 16px;margin-top:16px}.change b{display:block;margin-bottom:4px}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px;padding-top:18px;border-top:2px solid #EEE7D6;align-items:center}.btns form{margin:0}
.btn{display:inline-block;font:500 15px/1 Archivo,Helvetica,Arial,sans-serif;background:#153541;color:#F5F3EF;border:1px solid #8FA3A9;border-radius:2px;padding:12px 20px;text-decoration:none;cursor:pointer}
.btn.pink{background:#E28B72;}.btn.line{background:#fff;color:#153541}.btn.ghost{background:none;border-color:transparent;color:#888;text-decoration:underline;padding:12px 8px}
.warn{background:#FFFFFF;border:1px solid #8FA3A9;border-radius:14px;padding:14px 18px;font-weight:500}
.ok{background:#285566;color:#F5F3EF;border-radius:14px;padding:14px 18px;font-weight:500;border:1px solid #8FA3A9}
code{background:#eee;padding:1px 5px;border-radius:4px}
.signin{max-width:360px}.signin input{width:100%;font:inherit;padding:12px 14px;border:1px solid #8FA3A9;border-radius:10px;margin:6px 0 14px}
@media(max-width:760px){.tiles{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr}h1{font-size:40px}.card{padding:20px}}

</style></head><body><div class="top"><b>The Content <i>Edit</i><small>Admin</small></b>' . (admin_ok() ? '<span><a href="/api/admin.php">Orders</a> · <a href="/api/admin.php?out=1">Sign out</a></span>' : '') . '</div><main><h1>' . h($title) . '</h1>' . $body . '</main></body></html>';
}
