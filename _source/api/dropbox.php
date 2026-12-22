<?php
// Dropbox for The Content Edit: finished films live in Dropbox › The Content Edit › Films › <ref - names>.
// The app's key and secret go in tce-private.php; the long-lived refresh token is saved by
// dropbox-connect.php in the orders folder, outside public_html. Nothing here is ever sent to a browser
// except short-lived (4 hour) file links.

function dbx_ready() {
    global $CFG;
    return $CFG['dropbox_app_key'] !== '' && $CFG['dropbox_app_secret'] !== '' && dbx_refresh_token() !== '';
}

function dbx_store_path() { global $CFG; return $CFG['orders_dir'] . '/.dropbox.json'; }

function dbx_store() {
    $p = dbx_store_path();
    return is_file($p) ? (json_decode(file_get_contents($p), true) ?: []) : [];
}

function dbx_store_save($d) {
    global $CFG;
    if (!is_dir($CFG['orders_dir'])) mkdir($CFG['orders_dir'], 0700, true);
    file_put_contents(dbx_store_path(), json_encode($d), LOCK_EX);
    @chmod(dbx_store_path(), 0600);
}

function dbx_refresh_token() { return (string)(dbx_store()['refresh_token'] ?? ''); }

function dbx_http($url, $body, $headers) {
    global $CFG;
    if (!empty($CFG['dropbox_test_base'])) $url = preg_replace('#^https://(api|content)\.dropboxapi\.com#', $CFG['dropbox_test_base'], $url); // local tests only
    $ch = curl_init($url);
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_HTTPHEADER => $headers,
        CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 25]);
    $out = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
    return [$code, json_decode((string)$out, true), (string)$out];
}

// Swap the code from Dropbox's sign-in page for a refresh token (once, from dropbox-connect.php).
function dbx_exchange_code($code, $redirect) {
    global $CFG;
    [$c, $j] = dbx_http('https://api.dropboxapi.com/oauth2/token', http_build_query([
        'code' => $code, 'grant_type' => 'authorization_code', 'redirect_uri' => $redirect,
        'client_id' => $CFG['dropbox_app_key'], 'client_secret' => $CFG['dropbox_app_secret']]), []);
    if ($c !== 200 || empty($j['refresh_token'])) return false;
    $d = dbx_store(); $d['refresh_token'] = $j['refresh_token'];
    $d['access_token'] = $j['access_token'] ?? ''; $d['expires'] = time() + (int)($j['expires_in'] ?? 0) - 120;
    dbx_store_save($d);
    return true;
}

function dbx_access_token() {
    global $CFG;
    $d = dbx_store();
    if (!empty($d['access_token']) && ($d['expires'] ?? 0) > time()) return $d['access_token'];
    if (empty($d['refresh_token'])) return '';
    [$c, $j] = dbx_http('https://api.dropboxapi.com/oauth2/token', http_build_query([
        'grant_type' => 'refresh_token', 'refresh_token' => $d['refresh_token'],
        'client_id' => $CFG['dropbox_app_key'], 'client_secret' => $CFG['dropbox_app_secret']]), []);
    if ($c !== 200 || empty($j['access_token'])) return '';
    $d['access_token'] = $j['access_token']; $d['expires'] = time() + (int)$j['expires_in'] - 120;
    dbx_store_save($d);
    return $d['access_token'];
}

function dbx_api($endpoint, $args) {
    $t = dbx_access_token();
    if ($t === '') return [0, null];
    [$c, $j] = dbx_http('https://api.dropboxapi.com/2/' . $endpoint, json_encode($args),
        ['Authorization: Bearer ' . $t, 'Content-Type: application/json']);
    return [$c, $j];
}

// The order's folder in Dropbox, e.g. "/The Content Edit/Films/TCE-24817 - Sophie and Tom".
function dbx_order_folder($o) {
    global $CFG;
    if (!empty($o['dropbox_folder'])) return $o['dropbox_folder'];
    $name = preg_replace('/[\\\\\/:*?"<>|]+/', '', $o['ref'] . ' - ' . $o['names'][0] . ' and ' . $o['names'][1]);
    return rtrim($CFG['dropbox_root'], '/') . '/' . trim($name);
}

function dbx_make_folder($path) {
    [$c, $j] = dbx_api('files/create_folder_v2', ['path' => $path, 'autorename' => false]);
    if ($c === 200) return true;
    return $c === 409 && strpos(json_encode($j), 'conflict') !== false; // already there
}

// Every film file in the folder, sorted by name: name, size in bytes, Dropbox path.
function dbx_films($path) {
    [$c, $j] = dbx_api('files/list_folder', ['path' => $path, 'recursive' => false, 'limit' => 200]);
    if ($c !== 200) return null;
    $out = [];
    foreach ($j['entries'] ?? [] as $e) {
        if (($e['.tag'] ?? '') !== 'file') continue;
        if (!preg_match('/\.(mp4|m4v|mov)$/i', $e['name'])) continue;
        $out[] = ['name' => $e['name'], 'size' => (int)$e['size'], 'path' => $e['path_lower'], 'id' => $e['id']];
    }
    usort($out, fn($a, $b) => strnatcasecmp($a['name'], $b['name']));
    return $out;
}

// A 4-hour link to one file: plays in the page's player and downloads.
function dbx_temp_link($path) {
    [$c, $j] = dbx_api('files/get_temporary_link', ['path' => $path]);
    return $c === 200 ? (string)($j['link'] ?? '') : '';
}

// "Sophie_and_Tom_Wedding_Film.mp4" -> "Sophie and Tom Wedding Film"
function film_title($name) {
    $t = preg_replace('/\.[a-z0-9]+$/i', '', $name);
    $t = preg_replace('/^\d+[\s._-]+/', '', $t); // "01 - " ordering prefixes
    return trim(preg_replace('/[_]+/', ' ', $t));
}

function nice_size($b) {
    if ($b >= 1073741824) return number_format($b / 1073741824, 1) . ' GB';
    return max(1, round($b / 1048576)) . ' MB';
}

// Upload-session calls (content endpoint): the admin page sends a film in pieces.
function dbx_content($endpoint, $args, $data) {
    $t = dbx_access_token();
    if ($t === '') return [0, null, ''];
    [$c, $j, $raw] = dbx_http('https://content.dropboxapi.com/2/' . $endpoint, $data,
        ['Authorization: Bearer ' . $t, 'Content-Type: application/octet-stream',
         'Dropbox-API-Arg: ' . json_encode($args)]); // default escaping keeps the header plain ASCII
    return [$c, $j, $raw];
}
