<?php
// The Content Edit: settings for the booking and enquiry forms. Fill these in on the server.
return [
    // The website's address, used in links in emails.
    'site_url'   => 'https://contentedit.co.uk',
    // Where bookings and enquiries are emailed.
    'to_email'   => 'hello@contentedit.co.uk',
    // The address the emails come from (a mailbox on the same domain, set up in Hostinger).
    'from_email' => 'no-reply@contentedit.co.uk',
    // Stripe Payment Link for the edit (Northern Education Videos Ltd, £149).
    'stripe_payment_link' => 'https://book.stripe.com/4gMbJ27TYaRycAR0368so03',
    // Its id: the Northern Education Videos account also takes other brands' payments, which the webhook ignores.
    'stripe_payment_link_id' => 'plink_1UihUsKFXIq1Qn5ZQXZCLoU6',
    // Stripe webhook signing secret (starts whsec_). Leave empty here: it goes in tce-private.php,
    // beside public_html on the server, as  <?php return ['stripe_webhook_secret' => 'whsec_...'];
    'stripe_webhook_secret' => '',
    // Postal address for USB sticks, shown only on a couple's private order page.
    // Set in tce-private.php on the server (this repository is public). Empty asks couples to reply.
    'usb_address' => '',
    // Folder for booking records, kept outside public_html so nobody can open it from the web.
    'orders_dir' => __DIR__ . '/../../tce-orders',
    // Finished films: Dropbox folder, one sub-folder per order (made automatically when a couple pays).
    'dropbox_root' => '/The Content Edit/Films',
    // Dropbox app key and secret, and the admin password: set in tce-private.php only.
    'dropbox_app_key' => '',
    'dropbox_app_secret' => '',
    'admin_password' => '',
    // How long files are stored (and downloads stay open) after release, and how long the one round of changes stays open.
    'download_months' => 6,
    'change_days' => 14,
    // The version of the booking terms on the site today; saved with each booking.
    'terms_version' => '2026-12',
];
