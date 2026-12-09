# The Content Edit: website

Static HTML built from the design. Every word, link, heading and piece of structured data is in the page as sent, so Google, ChatGPT search, Claude and Perplexity can read it.

## Build

```
DOMAIN=https://www.your-domain.co.uk PRICE=£000 INSTAGRAM=https://www.instagram.com/handle python3 build.py
```

This writes `public/`. Upload the contents of `public/` to the web root (Hostinger: `public_html`). The `.htaccess` file handles HTTPS, clean addresses (`/how-it-works`, not `/how-it-works/index.html`), the 404 page and the noindex header on `/film/`.

Until `DOMAIN` and `PRICE` are set, the pages show `[YOUR-DOMAIN]` and `[YOUR PRICE]`. Search the output for `[` before going live.

## What's in it

| Page | Address | Notes |
| --- | --- | --- |
| Home | `/` | Key facts block, Service schema |
| How it works | `/how-it-works` | |
| Examples | `/examples` | Waiting for a real before-and-after film |
| Book | `/book` | Posts to `api/book.php`, then Stripe |
| For creators | `/for-creators` | Posts to `api/enquiry.php` |
| Questions | `/questions` | FAQPage schema; contact form posts to `api/enquiry.php` |
| Guides | `/guides`, two guides | Article schema, author and date |
| Terms, Privacy | `/terms`, `/privacy` | Headings only: owner-approved wording to add |
| Film page | `/film/example` | Template for the couple's private page; noindex |

Also: `robots.txt` (AI search crawlers allowed, private paths blocked), `sitemap.xml`, `llms.txt`, `404.html`, `favicon.svg`, the share image and icons in `assets/`, the fonts in `assets/fonts/` (no Google Fonts), and `/thanks`, `/booking/confirmed` and `/booking/cancelled`.

## Setting up the forms

1. Open `api/config.php` and check the email addresses.
2. In Stripe (Northern Education Videos Ltd), make a Payment Link for the edit. Set its success page to `https://<domain>/booking/confirmed`. Paste the link into `stripe_payment_link`.
3. Orders are saved as JSON in `tce-orders/`, beside `public_html`, so they can't be opened from the web. Each order has a reference, TCE-NNNNN, which Stripe shows as the client reference.
4. Test a booking and the contact form once the site is live. Hostinger sends the emails.

## Stripe webhook: the "You're booked in" email

Once a couple pays, Stripe tells the site. The site marks the order paid and emails the couple their reference and a link to their private order page. You get a "Paid" email too.

1. In Stripe, go to Developers › Webhooks › Add endpoint.
2. Endpoint URL: `https://contentedit.co.uk/api/stripe-webhook.php`
3. Events: `checkout.session.completed` and `checkout.session.async_payment_succeeded`.
4. Copy the signing secret (it starts `whsec_`) into `stripe_webhook_secret` in `public_html/api/config.php` on the server. Don't email it or put it anywhere else.
5. For USB sticks, put the postal address in `usb_address`. It only shows on a couple's private order page. Left empty, couples are asked to reply for it.

The order page (`/api/order.php`) shows the couple's reference and progress, takes WeTransfer or Dropbox links (as many as they need), and emails you each link. Each order is a JSON file in `tce-orders/`; set `status` to `editing` or `delivered` there to move the progress on.

## Still to do before launch

1. **Domain.** Build with `DOMAIN=https://<domain> python3 build.py`.
2. **Price and socials.** `PRICE`, `INSTAGRAM` and `TIKTOK` are set the same way.
3. **Examples.** Add a real film once a couple agrees: a poster image, the video, a short transcript and VideoObject structured data.
4. **Reviews.** Replace the placeholders on Home with real reviews. Add Review structured data only for real ones.
5. **Terms and Privacy.** Add the approved wording.
6. **Search Console.** Add the site, submit `sitemap.xml`, and check it is included in Google's generative AI features (the June 2026 setting). Do the same in Bing Webmaster Tools.
7. **Firewall.** Check Hostinger doesn't block OAI-SearchBot, ChatGPT-User, Claude-SearchBot or PerplexityBot.
8. **Analytics.** No couple names or private links. Track chatgpt.com, perplexity.ai and gemini.google.com as their own sources.

## Changing a page

Change the design on the canvas, then run `build.py` again. The new pages (Examples, Guides, Terms, Privacy, 404) are written in `build.py` itself.
