# The Content Edit · contentedit.co.uk

Adam Chetter's wedding content editing brand: couples' content-creator clips edited into one film. £149, under a week from complete footage. Run by Northern Education Videos Limited (13932342).

## How this repository works
- The top of the repository is the live website. Hostinger auto-deploys `main` into `public_html` for contentedit.co.uk.
- `_source/` is where the site is made. Never edit the files at the top by hand: edit `_source`, then run `sh _source/publish.sh`, commit and push to `main`.
- `.htaccess` returns 404 for `_source`, `CLAUDE.md` and `README.md`, so visitors never see them.
- The design is also a design canvas artifact ("The Content Edit — Logo", slug f5219835-af85-4ea8-945b-c61c494bb096, page "Website"). `_source/design/*.dc.html` are copies of its `project/site/` pages: when a page changes, change both and keep them the same.
- `_source/build.py` turns the design pages into plain HTML, with titles, descriptions, structured data, sitemap, robots.txt and llms.txt. `DOMAIN`, `PRICE`, `INSTAGRAM` and `TIKTOK` are set at the top.
- `_source/api/`: the booking and contact form handlers (PHP), the Stripe webhook and the couple's private order page. Orders are JSON in `tce-orders/` beside `public_html`, never in the repository.

## Film delivery (Dropbox, not Bunny: low ticket price)
- Finished films go in Dropbox › The Content Edit › Films › `<ref> - <names>` (made when the couple pays, or with "Make Dropbox folder" in the admin). Every MP4/MOV/M4V in it is listed.
- `api/film.php?r=&t=` is the couple's private film page ("Private film page" on the canvas): plays each film from a 4-hour Dropbox link, lists every file with its length (read by the browser) and size, a Download button each, files stored and downloadable for `download_months` (6) after release. No change request box (removed 22 Dec 2026, Adam: it invites changes); the email has no Small changes section.
- `api/admin.php` (password `admin_password` in tce-private.php): orders, footage links, folder, films found, "Email the couple" (sends "Your film is ready" with an optional note and a "What we did" tick list, `FILM_DONE` in lib.php, last ticks kept in `film_done`; "Preview the email" and "Send me a test" (to `to_email`) change nothing; films are already on the viewing page), a name for each film ("Wedding film", "Couple film", `film_names`) and "Make this the main film" (`main_film`, plays first), send again, "Edit details" (names, email, wedding date, note; the address and Dropbox folder stay as they are). Each order card has an "Upload films" box (`api/upload.php`: 6 MB pieces into a Dropbox upload session, saved in the order's folder). "+ Add an order" adds a manual order (`source: manual`: paid another way, no charge, or not paid yet, then "Mark as paid"); "Remove order" moves its record to `tce-orders/removed/` and leaves Dropbox alone.
- `api/dropbox-connect.php` links Dropbox once (app key/secret in tce-private.php; refresh token saved in `tce-orders/.dropbox.json`).
- Dropbox's paid-plan sharing limit is 1 TB a day across the whole account; going over pauses all of Adam's Dropbox links for 24 hours. Move to Bunny if volume grows.

## Couples' addresses
- Each couple has a viewing page at their first names, contentedit.co.uk/megan-kyle (a plain viewing page: every film in their Dropbox folder shows there as soon as it is uploaded; with none yet it says the film is being made), and a footage page at /megan-kyle/footage (the old order page, linked from the "Your order is confirmed" email) (`slug`, made by `ensure_slug()` in lib.php when paid or added; if taken: kyle-megan, megan-and-kyle, megankyle, megan-kyle-2). `.htaccess` sends any path that isn't a real file or folder to `api/couple.php`, (`p=footage` for the footage page). `RESERVED_SLUGS` keeps site pages out. Adam can change an address on the admin card. Pages send noindex. Older links (`api/order.php?r=&t=`, `api/film.php?r=&t=`) still work.

## This repository is public
- Nothing private goes in it: no keys, no Stripe webhook secret, no postal address, no orders.
- Private settings live on the server in `tce-private.php`, beside `public_html`, and override `api/config.php`:
  `<?php return ['stripe_webhook_secret' => 'whsec_...', 'usb_address' => "...", 'admin_password' => '...', 'dropbox_app_key' => '...', 'dropbox_app_secret' => '...', 'smtp_user' => '...', 'smtp_pass' => '...'];`
- Never show Adam's home address, phone number or personal email on the site.

## Email (found 22 Dec 2026)
- contentedit.co.uk's DNS had a null MX ("0 .") and SPF "v=spf1 -all", so the site's mail was refused and hello@ couldn't receive.
- Fix: add contentedit.co.uk to Adam's Google Workspace (info@adamchettervideo.com) with hello@contentedit.co.uk as an address on it; in Hostinger DNS replace the null MX with Google's (`smtp.google.com`, priority 1) and the SPF with `v=spf1 include:_spf.google.com ~all`; add hello@ to Gmail's "Send mail as".
- The site then sends through Gmail: `smtp_user` (info@adamchettervideo.com) and `smtp_pass` (a Google app password) in tce-private.php (`mail_out()` in lib.php; without them it uses PHP mail()). From is `from_email`, hello@contentedit.co.uk.

- DKIM on (22 Dec 2026): Google Admin › Gmail › Authenticate email for contentedit.co.uk, TXT `google._domainkey` in Hostinger. DMARC is p=none.
- Gmail signature for hello@: `api/signature.html` (contentedit.co.uk/api/signature.html, noindex), with a Copy button.

## Stripe (Northern Education Videos)
- Payment Link £149: https://book.stripe.com/4gMbJ27TYaRycAR0368so03 (after payment: /booking/confirmed).
- Webhook: https://contentedit.co.uk/api/stripe-webhook.php for `checkout.session.completed` and `checkout.session.async_payment_succeeded`.

## Look and copy (The Cut, rebrand 23 Dec 2026, from Adam's brand pack: brief and logos in `_source/logos`)
- Logo B, The Cut: supplied outlined SVGs only (`_source/logos`, inlined by `tools/pages.py`); never retype the logo as text. Stacked logo in the header and footer; the horizontal one has EDIT sitting slightly low, so it waits for the designer.
- Palette (exact): petrol #153541, ocean #285566, coral #E28B72, glacier #AFDCE1, sand #E7D2B6, paper #F5F3EF. Coral is for buttons (petrol text), the full stop and the 3px cut line, never text on paper.
- Fonts (self-hosted): Archivo Black for big headlines, Archivo 400 to 800 for text and headings, IBM Plex Mono for small labels.
- Headlines end with a coral full stop. Buttons are coral with petrol text, 2px corners. Photo spaces hold generated black-and-white placeholder images (`_source/images/ph-*.jpg`, made in Canva 23 Dec 2026, each tagged "Placeholder image") until Adam has permission-cleared stills. Never invented reviews.
- Sitemap: / , /the-edit, /how-it-works, /watch, /pricing, /questions (FAQs), /for-creators, /order, /contact, /guides, /terms, /privacy. /book and /examples redirect to /order and /watch.
- Facts stay as the site had them (Adam, 23 Dec 2026): £149, under a week, 6 months, one round of small changes. The brief's 4 weeks, 12 months and years-and-weddings counts are not used.
- Design pages are written by `_source/tools/pages.py`: edit that, run it, then `publish.sh`. The canvas page "Website" has copies.
- The site says "we". UK English, formal and friendly, sentences under 18 words, no cheesy or sales wording, no ellipses.
- Stay positive about content creators. Turnaround is under a week from complete footage.
