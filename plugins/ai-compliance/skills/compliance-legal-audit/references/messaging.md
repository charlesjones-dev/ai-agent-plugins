# Messaging checks

Load when the code sends email or texts, has a newsletter or waitlist form, or makes outbound calls. Source IDs point to [sources.md](sources.md).

## C4. Commercial email: consent, unsubscribe and postal address

**Applies when** the app or its owner sends commercial email: newsletters, promotions, launch announcements, upsell sequences. Transactional and relationship messages (receipts, login codes, password resets, account alerts) are exempt from most US requirements. The test is the message's primary purpose. A receipt with a short upsell line is usually still transactional. A "we launched" email is commercial.

**What the law generally requires.**
- **US (CAN-SPAM).** No false header information or deceptive subject line. The message identifies itself as an ad unless the recipient opted in. A valid physical postal address: a street address, a USPS-registered P.O. box or a registered private mailbox. A clear opt-out that works for at least 30 days, honored within 10 business days (S: can-spam). The sender stays responsible when an email tool sends for it. Civil penalties go up to $53,088 per email, a maximum (S: ftc-penalty).
- **Canada, EU and UK.** Marketing email generally needs consent before the first message, not only an unsubscribe link after it (S: casl, uk-pecr-22). A pre-ticked box or automatic enrollment from a signup isn't consent. A business may email its own customers about similar products if they could opt out at the start.
- **Mailbox providers, not law, but they decide delivery.** Gmail and Yahoo require bulk senders to have SPF, DKIM and DMARC, a one-click unsubscribe (`List-Unsubscribe` and `List-Unsubscribe-Post`, RFC 8058) on marketing mail, and unsubscribes honored within two days (S: gmail-bulk). Microsoft enforces SPF, DKIM and DMARC for senders of 5,000 or more messages a day to Outlook.com, Hotmail and Live since 2025-05-05, and rejects mail that still fails (S: ms-bulk).

**Search:**
- Senders: `resend|sendgrid|postmark|mailgun|\bses\b|sesv2|nodemailer|smtp|loops|mailchimp|convertkit|kit\.com|brevo|customer\.io|send_email`.
- Templates: `emails/`, `mail/`, `*.mjml`, `*.hbs`, React Email components. Find the shared layout or footer.
- Footer content: `unsubscribe|preferences|opt.?out|List-Unsubscribe`, and the postal address. Search the whole repo for the address (config, constants, i18n strings, the shared layout), not only email folders.
- Consent: newsletter and waitlist forms, `defaultChecked` on marketing boxes, signup handlers that add every user to a marketing list, and a stored consent record with time and source.

**Confirm.** Build a table in the appendix with one row per template: purpose (commercial or transactional), shared footer, unsubscribe link, address. Count upsell content in transactional templates. Broadcasts sent from the email tool's dashboard, and DNS records (SPF, DKIM, DMARC), are CAN'T VERIFY FROM CODE. List them outside the repo.

**Earlier runs missed** an address in a shared layout. The search had been limited to email folders and to words like "street" or "suite".

**Also flag** a contact or signup form that sends a confirmation email quoting the visitor's message to any address typed into it. Anyone can then send spam through the app's domain. Don't quote user input in emails to unverified addresses.

**Fix:** one shared footer for commercial templates with an unsubscribe link and the postal address (a placeholder until the user gives one). A one-click `List-Unsubscribe` header. An unsubscribe endpoint that records the opt-out and that every marketing send checks. A separate "marketing" preference, so opting out doesn't stop receipts. Unticked consent boxes, a stored consent record, and double opt-in for EU and UK signups.

## E10. Marketing texts and calls (TCPA and state laws)

**Applies when** the app sends texts or makes calls to US numbers, especially marketing or AI voice calls.

**What the law generally requires.** The rules depend on the message's purpose, the technology and the recipient. Marketing texts and calls made with an autodialer or an artificial or prerecorded voice generally need prior express written consent (S: tcpa-64-1200). The FCC treats AI-generated voices as artificial voices (S: fcc-ai-voice). Since 2026-11-25, a sender may name one or more exclusive opt-out methods, disclosed in every message: an automated opt-out on the call, reply words, or a website or phone number. If no method is named, any reasonable means counts. If reply text is a named method, or none is named, the standard words (stop, quit, end, revoke, opt out, cancel, unsubscribe) all count. Honor an opt-out made by an applicable method within 10 business days. An opt-out from a marketing message covers all marketing from that sender. An opt-out from an informational message may cover only that category (S: tcpa-64-1200, fcc-26-67). Federal calling hours are 8 a.m. to 9 p.m. in the recipient's time zone, and some states set shorter hours. Texas treats marketing texts as telephone solicitations since 2025-09-01. Sellers who solicit Texans may need to register unless an exemption applies, such as some messages to current or former customers (S: tx-sb140).

**Search:** SMS and voice providers `twilio|vonage|messagebird|plivo|telnyx|vapi|retell|bland|synthflow`, `calls\.create|dialer|outbound`, phone fields with a marketing opt-in, the consent wording and where it's stored, inbound handlers for `STOP|quit|end|cancel|unsubscribe|revoke|opt out`, a suppression list, and time-zone checks before sending. Uploaded lead lists are a strong signal.

**Fix:** clear consent wording at the phone field, a stored consent record, opt-out handling for any reasonable wording, a suppression list every send checks, and local-time sending windows. Point the user to a lawyer for Texas registration and state rules.
