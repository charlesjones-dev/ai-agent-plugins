# Launch checks

Run these on every public app. They need no feature trigger, and AI coding agents often write these problems into a new app. Source IDs point to [sources.md](sources.md). Search patterns are starting points for `grep -rniE`. Exclude `node_modules`, lock files and build output, and read each hit in context.

## L1. Claims and social proof

**Applies when** the site shows testimonials, ratings, review or user counts, customer logos, "as seen in" logos, certification badges, or promises about security, privacy, data location, AI training, uptime or cancellation.

**What the law generally requires.** The FTC's rule on reviews and testimonials bars fake or AI-invented reviews and testimonials, reviews conditioned on positive sentiment, undisclosed insider reviews, suppressed bad reviews, and fake social-media indicators. Knowing violations can draw civil penalties up to $53,088 each, a maximum (S: ftc-465, ftc-penalty). The FTC sent its first warning letters under the rule on 2025-12-22 (S: ftc-465-letters). Under FTC Act §5, a claim is deceptive when it is likely to mislead reasonable consumers about something material, and a seller needs a basis for its claims before it makes them. A compliance seal nobody earned is a common example (S: ftc-act-5). The UK bans fake reviews since 2025-04-06 (S: uk-dmcc-reviews).

**Search:**
- Social proof: `testimonial|review|rating|stars|trusted by|loved by|used by|as seen|featured in|customers|happy users|\d[\d,.]*\+?\s*(users|customers|teams|companies)`. JSON-LD: `AggregateRating|reviewCount|ratingValue`. Folders: `logos/|brands/|clients/`.
- Placeholder signs: avatar hosts `randomuser\.me|pravatar\.cc|ui-avatars\.com|thispersondoesnotexist`, names such as "Sarah J.", round numbers, lorem ipsum, and quotes that `git log -S` shows arrived with the page scaffold.
- Claims: `SOC ?2|HIPAA|ISO ?27001|GDPR[- ]compliant|PCI|bank[- ]level|military[- ]grade|end[- ]to[- ]end|encrypted at rest|zero[- ]knowledge|never (sell|share)|anonymous|(don't|do not|never) train|stored in (the )?(EU|Europe)|99\.9|uptime|SLA|cancel any ?time|no credit card|free forever|unlimited`.
- Review incentives: referral credits or discounts tied to leaving a review (`review.*(credit|discount|reward)`).
- Affiliate links without a disclosure: `[?&](ref|tag|aff|affiliate)=` in outbound URLs, and affiliate SDKs.

**Confirm.** Test each claim against the code: ad pixels against "we never share", the AI provider's retention and training settings against "we don't train", the database region against "stored in the EU", the quota code against "unlimited", the cancel path against "cancel anytime". A claim the code contradicts is FOUND. A placeholder quote, avatar or count rendered in production is FOUND. A real-looking quote or badge with no contradiction is CAN'T VERIFY FROM CODE: ask the user for the source, the customer's permission or the audit report. A demo fixture that never renders in production is N/A.

**Fix:** remove the quote, logo, count or badge the user can't back up, or narrow the claim to what the code does. Remove `AggregateRating` markup that no real data backs. Add a disclosure to affiliate links and to staff or paid reviews. Never draft a quote.

## L2. Legal pages, seller identity and terms acceptance (includes E1 and E6)

**Applies when** the app is public. An app that collects personal data needs a privacy policy, and most apps need terms.

**What the law generally requires.**
- California's CalOPPA requires a commercial site that collects personal information from Californians to post a privacy policy, with no size threshold. It must list the data collected and who receives it, its effective date, how changes are announced, and how the site responds to Do Not Track (S: caloppa).
- An online seller to Californians must disclose its legal name, the street address it does business from and its refund policy before taking payment. A private mailbox address counts only when the seller and the mailbox service meet the statute's conditions (S: ca-17538d). The EU e-commerce rules require the provider's name, geographic address and email on the site, and Germany's DDG §5 imprint rules lead to warning letters (S: eu-ecd-art5, de-ddg-5).
- A standard consumer contract may not ban or charge for honest reviews (S: us-crfa).
- The EU's online dispute resolution (ODR) platform closed, and the duty to link to it ended on 2025-07-20 (S: eu-odr-repeal). An ODR link or a Privacy Shield claim is a stale-template sign.

**Search:**
- Routes and footer links for privacy, terms, cookies, refunds, imprint and contact. A missing page is a finding only where its duty applies: a privacy policy whenever the app collects personal data, the seller's identity and refund policy when it sells online to Californians (S: ca-17538d) or to EU consumers, a cookie notice when it sets non-essential cookies, and an imprint when it targets Germany or the EU. Equivalent text on another page counts.
- Leftovers: `\[(company|your|insert)[^\]]*\]|\{\{\s*company|lorem ipsum|yourdomain|your company|Acme|TODO|generated by|termly|iubenda|termsfeed|ec\.europa\.eu/consumers/odr|Privacy Shield|\bTMG\b`. Also another company's name, a governing law that doesn't match the user's location, and clauses for features the app lacks ("our stores", "shipping").
- Review gags: `non.?disparag|negative review|remove.*review|penalty.*review`.
- Identity: `LLC|Inc\.|Ltd|GmbH|address|imprint|impressum|VAT|company number` in the footer, terms and contact page.
- **E1, policy drift:** list every third party the code loads or sends data to (analytics, replay, fonts, CDNs, email, payments, error tracking, AI APIs, auth, hosting, storage). A policy may name categories of recipients instead of each vendor. The strong finding is a promise the code contradicts ("we don't use cookies", "no tracking", "we never share data"), or a whole category the policy leaves out. Check the "last updated" date.
- **E6, terms acceptance:** every signup path, including OAuth buttons and invites, shows and links the Terms and Privacy Policy next to the button, or uses a checkbox. A footer link alone is weak. Check that the server stores evidence of assent: `terms_version`, `accepted_at`, the user ID. That record is an engineering recommendation for enforcing the contract, not a GDPR duty. Separate consent boxes, such as marketing, need their own record (S: gdpr-7).

**Fix:** one policy and one terms page linked from the footer and signup, matching the E1 vendor list, with a real effective date. The legal name, address and contact email in the footer or an imprint page, as placeholders until the user gives them. A solo founder who doesn't want to publish a home address should check whether a private mailbox meets the conditions above. Delete review gags and stale ODR or Privacy Shield text. Store the terms version and acceptance time at signup.

## L3. Personal data sent to logs, analytics, error trackers and AI

**Applies when** the app handles personal data and uses logging, analytics, error tracking or an AI API.

**What the law generally requires.** Sending personal data to a third party in a way the privacy policy rules out, or leaves out where users would care, can make the policy deceptive (S: ftc-act-5). Health data sent to ad or analytics tools is the pattern regulators and plaintiffs pursue most (see P1 in [privacy.md](privacy.md)).

**Search:** `sendDefaultPii:\s*true`, `console\.log\(.*(req\.body|user|email|password|token)`, request-body logging middleware, `beforeSend` absent in Sentry config, `identify\(` and `capture\(|track\(|gtag\(|fbq\(` calls that pass email, name, phone or free text, emails or tokens in URL query strings (`\?email=|token=`), session replay without masking, and user content sent in AI prompts. Check what the AI provider keeps and whether it trains on prompts (A2 in [ai.md](ai.md)).

**Fix:** stop logging bodies and secrets. Strip personal data before analytics and error events. Move tokens and emails out of URLs. Name each tool in the policy or remove it.

## L4. Personal data public by default

**Applies when** users have profiles, galleries, documents, share links or exports.

**What the law generally requires.** GDPR requires that personal data is not made public to an unlimited number of people by default (S: gdpr-25).

**Search:** default values of `is_public|visibility|public:\s*true|shareable|listed`, profile and directory routes without auth, share links that never expire, guessable IDs on public routes, and search engine indexing of user pages (`robots|noindex`).

**Fix:** private by default, an explicit share step, expiring or revocable links, and `noindex` on user pages.

## E4. Accessibility

Inaccessible sites draw ADA demand letters in the US. California's Unruh Act sets damages of at least $4,000 per violation, a minimum (S: ca-unruh). The European Accessibility Act applies since 2025-06-28 to many consumer services sold in the EU, with a services exemption for microenterprises (S: eu-eaa). Don't audit WCAG here. Note whether the app sells to consumers, mark the item REFERRED, and recommend `/accessibility-audit` from the ai-accessibility plugin.

## E5. User data exposed to the public

A risky setting, evidence of access, a personal data breach and a breach that must be reported are four different findings (S: gdpr-33). From code, report only the first: database rules or row-level security that let an anonymous user read tables (Supabase anon key, Firebase rules), secret keys in the client bundle, or API routes that return other users' data without auth. A setting like that shown in code is FOUND, high severity. Don't query a production database. For the full review, recommend `/security-audit` from the ai-security plugin in Claude Code, or the agent's own security review, and mark the item REFERRED when the code shows nothing. Put a breach plan on the outside-the-repo list.
