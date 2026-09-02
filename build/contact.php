<?php
/**
 * Contact form handler for Apache/PHP static hosting.
 * Change $to to your inbox before deploying.
 */
header('Content-Type: application/json; charset=utf-8');

$to = 'info@tuodominio.it';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['ok' => false, 'error' => 'Method not allowed']);
    exit;
}

// Honeypot: bots fill this; pretend success
$botField = trim((string) ($_POST['bot-field'] ?? ''));
if ($botField !== '') {
    http_response_code(200);
    echo json_encode(['ok' => true]);
    exit;
}

$name = trim((string) ($_POST['name'] ?? ''));
$email = trim((string) ($_POST['email'] ?? ''));
$subjectLine = trim((string) ($_POST['budget'] ?? ''));
$message = trim((string) ($_POST['message'] ?? ''));
$privacy = $_POST['privacy'] ?? null;

$maxName = 200;
$maxSubject = 300;
$maxMessage = 5000;

if ($name === '' || $email === '' || $message === '') {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Missing required fields']);
    exit;
}

if ($privacy === null || $privacy === '' || $privacy === 'false') {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Privacy policy must be accepted']);
    exit;
}

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Invalid email address']);
    exit;
}

if (
    mb_strlen($name) > $maxName
    || mb_strlen($subjectLine) > $maxSubject
    || mb_strlen($message) > $maxMessage
) {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Field too long']);
    exit;
}

$safeName = str_replace(["\r", "\n"], '', $name);
$safeEmail = str_replace(["\r", "\n"], '', $email);
$safeSubject = $subjectLine !== ''
    ? str_replace(["\r", "\n"], '', $subjectLine)
    : 'Website contact form';

$mailSubject = 'ForgePlay contact: ' . $safeSubject;
$body = "Name: {$safeName}\n"
    . "Email: {$safeEmail}\n"
    . "Subject: {$safeSubject}\n\n"
    . "Message:\n{$message}\n";

$headers = [
    'From: ' . $to,
    'Reply-To: ' . $safeEmail,
    'Content-Type: text/plain; charset=UTF-8',
    'X-Mailer: PHP/' . phpversion(),
];

$sent = @mail($to, $mailSubject, $body, implode("\r\n", $headers));

if (!$sent) {
    http_response_code(500);
    echo json_encode(['ok' => false, 'error' => 'Unable to send message']);
    exit;
}

http_response_code(200);
echo json_encode(['ok' => true]);
