<?php
/**
 * Provisional newsletter signup handler for the static LiteSpeed/PHP deploy.
 * Appends each accepted email to newsletter-subscribers.txt.
 * The list is blocked from the browser by .htaccess; download it from the host file manager.
 * Replace this file later with the Mailchimp form action.
 */
header('Content-Type: application/json; charset=utf-8');

$listFile = __DIR__ . '/newsletter-subscribers.txt';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['ok' => false, 'error' => 'Method not allowed']);
    exit;
}

$botField = trim((string) ($_POST['bot-field'] ?? ''));
if ($botField !== '') {
    http_response_code(200);
    echo json_encode(['ok' => true]);
    exit;
}

$email = strtolower(trim((string) ($_POST['email'] ?? '')));
$privacy = $_POST['privacy'] ?? null;

if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 254) {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Invalid email address']);
    exit;
}

if ($privacy === null || $privacy === '' || $privacy === 'false') {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Privacy policy must be accepted']);
    exit;
}

$handle = fopen($listFile, 'c+');
if ($handle === false) {
    http_response_code(500);
    echo json_encode(['ok' => false, 'error' => 'Unable to save subscription']);
    exit;
}

if (!flock($handle, LOCK_EX)) {
    fclose($handle);
    http_response_code(500);
    echo json_encode(['ok' => false, 'error' => 'Unable to save subscription']);
    exit;
}

$existing = stream_get_contents($handle);
$emails = [];
if (is_string($existing) && $existing !== '') {
    foreach (preg_split("/\r\n|\n|\r/", $existing) as $line) {
        $saved = strtolower(trim($line));
        if ($saved !== '') {
            $emails[$saved] = true;
        }
    }
}

if (!isset($emails[$email])) {
    if ($existing !== '' && !str_ends_with($existing, "\n")) {
        fwrite($handle, "\n");
    }
    $written = fwrite($handle, $email . "\n");
    fflush($handle);
    if ($written === false) {
        flock($handle, LOCK_UN);
        fclose($handle);
        http_response_code(500);
        echo json_encode(['ok' => false, 'error' => 'Unable to save subscription']);
        exit;
    }
}

flock($handle, LOCK_UN);
fclose($handle);
@chmod($listFile, 0640);

http_response_code(200);
echo json_encode(['ok' => true]);
