# Legal audit checks

The checklist for `/compliance-legal-audit`. Each item says when it applies, what the law generally requires, what to search for, how to confirm, what earlier runs missed, and the usual fix.

**Facts last checked: 2026-12-16.** The law summaries are short and general. They come from the statutes, regulators' guidance and law-firm summaries available on that date. Re-check any fact older than about six months before you rely on it for a FOUND item. Each penalty figure says what the statute sets: a maximum, a fixed amount per violation or a minimum. None of them is a typical outcome.

Search patterns are starting points for `grep -rniE`. Exclude `node_modules`, lock files and build output from source searches, and search build output separately. Short words match code that has nothing to do with the check (`age` in `page`, `parent` in `parentNode`, `child` in a logger's `.child()`), so read each hit in context before you count it.

## Core checks

### C1. Age screening and children's data (COPPA)

**Applies when** the app collects personal information (an account, an email, a photo, a persistent identifier used for tracking) and either is directed to children under 13 or learns that a user is under 13. Whether a service is directed to children depends on the service itself, not only on what its builder intended. The FTC weighs its subject matter, visual content, animated characters, child-oriented activities and incentives, music, the age of its models, child celebrities, language, ads aimed at children, evidence about who actually uses it, and its intended audience (16 CFR 312.2). A general-audience app with no sign of a young audience doesn't need an age gate under COPPA. It still needs Terms that set a minimum age.

**What the law generally requires.** An operator of a service directed to children under 13, or with actual knowledge that it collects personal information from a child under 13, must give notice to parents and get verifiable parental consent first. A mixed-audience service may screen ages neutrally and treat users under 13 differently. The FTC's amended COPPA Rule took effect on 2025-06-23, with compliance required by 2026-04-22. Maximum civil penalty: $53,088 per violation (FTC 2025 level, not raised in 2026 per the FTC notice of 2026-09-15). Several US states and the UK have their own age and design rules. Flag them for a lawyer, don't assess them.

**Search:**
- Audience signals: `child|kid|junior|minor|student|school|classroom|parent|guardian|grade|teen|family`, in role names, enums, copy and data fields.
- Age collection: `birth|\bdob\b|date_of_birth|birthday|\bage\b|year_of_birth|over 13|under 13|at least 1[3-8]|years of age|eligib`.
- Every place an account is created: signup routes, OAuth callbacks, invite acceptance, admin-created accounts.
- The Terms and Privacy pages: a minimum-age or eligibility clause, and a children's privacy section.

**Confirm.** Keep the two triggers apart, and name the right one in the report:
- **Directed to children.** A role, plan or feature labeled for children shows that children under 13 are part of the intended audience. That makes the service, or that part of it, directed to children (16 CFR 312.2 "or portion thereof", FTC COPPA FAQ D.3).
- **Actual knowledge.** The operator knows that a particular user is under 13, for example from an age or birth date the user entered, or from a parent who reports a child's age or grade (FAQ H.1).

Either one contradicts a privacy policy that says "we don't knowingly collect data from children". That contradiction is a finding on its own.

**Earlier runs missed:** a kids' role that only a search for role names found. An age check on the signup form that the invite flow skipped.

**Fix:**
- General audience: add an eligibility clause to the Terms (13+, or 18+ for a business tool). Show and link the Terms at signup.
- A neutral age screen, for either case below: ask for month and year of birth, the FTC's example of a neutral screen, or a full birth date. A birth year alone can't tell a 12-year-old from a 13-year-old for part of each year. If the month and year leave it unclear, treat the user as under 13. Ask before collecting any other personal information. Use no default and give no hint about the "right" answer: no drop-down that stops at 13-year-olds, no "I am over 12" checkbox, and no text that says users under 13 can't join. Enforce the check on the server, in every path that creates an account, and set a cookie so a second try with another age fails (FAQ D.7 and H.3).
- General audience that chooses to keep children out: the neutral age screen, then block users under 13 (FAQ H.3).
- Mixed audience (directed to children, but not as its primary audience): the neutral age screen, but don't block users under 13 altogether. Collect no personal information from them until a parent gives verifiable consent, for example with a version of the feature that collects none (FAQ D.4 and D.6).
- Directed to children as its primary audience: verifiable parental consent and a COPPA notice. Recommend a lawyer.

### C2. Fonts and other assets loaded from third-party servers (GDPR)

**Applies when** EU or EEA visitors can reach the site, which is any public site unless it blocks them.

**What the law generally requires.** Loading a font from Google's servers sends the visitor's IP address to Google. On 2022-01-20 the Munich Regional Court (LG München I, 3 O 17493/20) ordered a site owner to pay a visitor €100 for doing this without consent. Warning letters based on that ruling followed in Germany. The same reasoning applies to other third-party CDNs (font, icon and script CDNs, map and video embeds), but claims have focused on Google Fonts.

**Search:**
- Hosts: `fonts\.googleapis\.com|fonts\.gstatic\.com|use\.typekit\.net|kit\.fontawesome\.com|cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|unpkg\.com`.
- CSS: `@import url\(.*googleapis`, `<link[^>]+fonts\.googleapis`, `preconnect`.
- Framework modules, and the option that decides where the font loads from:
  - `next/font/google` downloads at build time and self-hosts. This is fine.
  - `@nuxt/fonts` downloads by default. Check its `provider` and any `download` or `fallback` options.
  - `@nuxtjs/google-fonts`: check `download`. Read the default in the installed version under `node_modules`.
  - `@fontsource/*` is self-hosted. This is fine.
- Emails, PDFs and Open Graph image generators that fetch Google Fonts.
- The Content Security Policy's `font-src` and `style-src`. A Google host left there isn't a leak, but it lets one slip in unnoticed.
- Embeds: `google.com/maps`, `youtube.com/embed` (prefer `youtube-nocookie.com` with click-to-load).
- Images from other hosts: OAuth provider avatars, Gravatar, and any image URL a user can type (a free-form avatar or logo field). Other users' browsers then contact that host. A CSP `img-src` that allows `https:` is the clue.

**Confirm** in the built output or the live HTML and CSS (SKILL.md step 4). Config alone isn't enough.

**Fix:** self-host the fonts (`@fontsource`, `next/font`, or a build-time download with the fallback to Google turned off). Remove the `preconnect` tags and the Google hosts from the CSP. Put map and video embeds behind click-to-load. Serve user and provider avatars through the app's own server or storage, or allow only known hosts and narrow `img-src`.

### C3. Session replay and recording without consent (CIPA and GDPR)

**Applies when** any session replay, heatmap, keystroke or chat-recording tool loads, including through a tag manager.

**What the law generally requires.** Plaintiffs in California sue under the California Invasion of Privacy Act. They claim that a third-party replay or chat tool "wiretaps" the visitor's communication with the site without consent (Penal Code §631). A plaintiff can recover the greater of $5,000 per violation or three times actual damages (§637.2(a)). The $5,000 is a fixed amount, not a cap, and the plaintiff doesn't need to show actual damages (§637.2(c)), so these suits are filed as class actions. Masked inputs lower the risk but don't remove it. Notice and consent before recording are the main defenses. SB 690 (2026) targeted CIPA's pen-register claims against website trackers (§638.51). Check its current status before citing it. It doesn't cover the §631 wiretap claims brought against session replay. In the EU and UK, replay needs opt-in consent under ePrivacy and GDPR.

**Search:**
- Vendors: `hotjar|fullstory|logrocket|clarity\.ms|smartlook|mouseflow|contentsquare|quantummetric|glassbox|heapanalytics|heap\.io|openreplay|rrweb|inspectlet|luckyorange`.
- Replay inside wider tools: PostHog (`session_recording`, `disable_session_recording`, `maskAllInputs`), Sentry (`replayIntegration`, `replaysSessionSampleRate`, `maskAllText`, `blockAllMedia`), Datadog RUM (`sessionReplaySampleRate`), Amplitude and Mixpanel session replay plugins, self-hosted analytics with a replay feature.
- Tag managers: `googletagmanager\.com/gtm\.js|GTM-`. The container's tags aren't in the repo. Hosts can also inject scripts at the edge, such as Cloudflare Zaraz, Cloudflare Web Analytics' automatic setup, and Netlify snippet injection. None of these show in the code, so list the host's dashboard outside the repo.
- Chat widgets: `intercom|drift|crisp|tawk|zendesk|livechat|hubspot`.
- Every `<script>` in `index.html`, the root layout and the framework's head config.
- Consent: `consent|cookie.?banner|cookieyes|onetrust|cookiebot|klaro|osano`. Find out whether the recorder loads before or after consent.
- The privacy policy: does it name the tool and say that sessions are recorded?

**Confirm.** The recording may be switched on in the vendor's dashboard rather than in code (a sample rate, a "record sessions" toggle). Mark that CAN'T VERIFY FROM CODE unless you can read the setting. Read the masking defaults for the installed version, not from memory.

**Earlier runs missed:** a replay script served under a short proxied path. The probe guessed a different path and got a 404. Use the paths the live HTML references.

**Fix, in order of preference:**
1. Remove the recorder if nobody uses the recordings.
2. Load it only after opt-in consent.
3. Mask all inputs and text, block recording on checkout, account and form pages, and lower the sample rate.
4. Name the tool, what it records and how long it keeps recordings in the privacy policy, and show notice before recording.

A privacy policy that says "we don't record" while a recorder runs is a high-severity finding. Fix the code or the policy the same day.

### C4. Commercial email: unsubscribe link and postal address (CAN-SPAM)

**Applies when** the app or its owner sends commercial email: newsletters, promotions, launch announcements, upsell sequences. Transactional and relationship messages (receipts, login codes, password resets, account alerts) are exempt from most requirements. The test is the message's primary purpose. A receipt with a short upsell line is usually still transactional. A "we launched" email is commercial.

**What the law generally requires** for commercial email:
- no false or misleading header information;
- no deceptive subject line;
- the message identifies itself as an ad, unless the recipient opted in;
- a valid physical postal address: a street address, a USPS-registered P.O. box or a registered private mailbox;
- a clear way to opt out that works for at least 30 days after sending;
- opt-outs honored within 10 business days.

The sender stays responsible when an email tool sends for it. Maximum civil penalty: $53,088 per email (FTC 2025 level, not raised in 2026). Outside the US, marketing email generally needs prior consent (GDPR and PECR in the EU and UK, CASL in Canada).

Not law, but it decides delivery: since 2024, Gmail and Yahoo require bulk senders (about 5,000 or more messages a day to Gmail) to have SPF, DKIM and DMARC, a one-click unsubscribe (`List-Unsubscribe` and `List-Unsubscribe-Post`, RFC 8058) on marketing mail, and unsubscribes honored within two days.

**Search:**
- Senders: `resend|sendgrid|postmark|mailgun|\bses\b|client-ses|sesv2|nodemailer|smtp|loops|mailchimp|convertkit|kit\.com|brevo|sendinblue|customer\.io|send_email`.
- Templates: `emails/`, `mail/`, `*.mjml`, `*.hbs`, React Email components, MJML and Handlebars layouts. Find the shared layout or footer component.
- Footer content: `unsubscribe|preferences|opt.?out|List-Unsubscribe`, and the postal address. Search the whole repo for the address (config files, constants, i18n strings, the shared layout), not only email folders. Find the address format the code uses.
- Newsletter or waitlist signups, and marketing broadcasts that the email tool sends rather than the repo.

**Confirm.** In the C4 section of the report, build a table with one row per template: its purpose (commercial or transactional), whether it uses the shared footer, whether it has an unsubscribe link, and whether it has the address. Count upsell content in transactional templates. Broadcasts sent from the email tool's dashboard are CAN'T VERIFY FROM CODE. List the tool's footer and unsubscribe settings for the user to check.

**Earlier runs missed:** an address that lived in a shared layout. The search had been limited to email folders and to words like "street" or "suite".

**Also flag:** a contact or signup form that sends a confirmation email quoting the visitor's message to any address typed into the form. It lets anyone send spam through the app's domain. Don't quote user input in emails to unverified addresses.

**Fix:** one shared footer for commercial templates, with an unsubscribe link and the postal address (a placeholder until the user gives one). A one-click `List-Unsubscribe` header. An unsubscribe endpoint that records the opt-out and that every marketing send checks. A separate "marketing" preference, so opting out doesn't stop receipts.

### C5. Auto-renewal terms at checkout (California Automatic Renewal Law)

**Applies when** the app sells a subscription, a membership, a free trial that converts to paid, or any plan that renews or charges again automatically. The California law protects consumers in California: it covers offers made to a consumer in the state (§17602(a)), and a consumer is an individual who buys for personal, family or household purposes (§17601). A tool sold only to businesses may fall outside it, but who the buyers are is a question for the user and a lawyer. Until the user answers, treat it as applying. The disclosure costs little either way.

**Merchant of Record.** With a Merchant of Record (Paddle, Polar, Lemon Squeezy, FastSpring, an app store), the MoR is the seller in law and runs the checkout, the receipt and often cancellation. That shifts some of these duties to the MoR, but the app's own pricing page and buttons are still the app's. Note which provider is the MoR and what its hosted pages show.

**What the law generally requires.** California's Automatic Renewal Law (Business and Professions Code §17600 and following) requires these steps:
- Show the renewal terms "in a clear and conspicuous manner" before the purchase and "in visual proximity" to the request for consent (§17602(a)(1)): that it renews until cancelled, the cancellation policy, the recurring charge, the renewal period and any minimum term. §17601 defines clear and conspicuous as larger type than the surrounding text, or contrasting type, font or color, or set off by symbols or other marks, so that it calls attention to the language. An offer with a free trial must also explain the price charged after the trial ends.
- Get the consumer's affirmative consent to those terms.
- Send an acknowledgment after purchase with the terms and how to cancel.
- Let consumers who signed up online cancel online.

Amendments in AB 2863 took effect on 2025-07-01, per law-firm summaries:
- express consent to the renewal terms, with records of that consent;
- annual reminders;
- notice before price changes;
- "click to cancel" rules that limit save offers.

Goods, wares, merchandise or products sent under an automatic renewal without the required consent are deemed an unconditional gift to the consumer (§17603). The section's text names goods and products, not services. Many other states have similar laws. The FTC's 2024 "click-to-cancel" rule was vacated by the Eighth Circuit in July 2025. The federal ROSCA law still applies. Check the current status of the FTC rule before citing it.

**Search:**
- Checkout entry points: `checkout|createCheckout|startCheckout|subscribe|upgrade|billing|portal|paywall|purchase`, and the payment SDK (`stripe|polar|paddle|lemonsqueezy|chargebee|revenuecat|storekit|play.?billing`).
- Find the function or API route that starts checkout. Then find every caller: pricing page, upgrade modals, banners, settings, onboarding, composables and hooks, standalone upgrade pages.
- Renewal copy near each button: `renew|recurring|auto-?renew|automatically|cancel|per month|/mo|/month|per year|billed|until you cancel|trial`.
- Consent: a checkbox or explicit text tied to the button. With Stripe Checkout, look for `consent_collection` and `custom_text` (`submit`, `terms_of_service_acceptance`).
- Cancellation: an online cancel path (a settings page or the provider's customer portal) and how many steps it takes.
- Acknowledgment: the post-purchase email or success page.
- Price consistency: the same plan's price in the pricing page, checkout code, emails and metadata.

**Confirm.** A hosted checkout page (Stripe, Polar, Paddle, Lemon Squeezy, an app store sheet) shows its own text, which the repo may not control. Mark its wording CAN'T VERIFY FROM CODE, and list it for the user to read.

**Earlier runs missed:** two of five checkout buttons. They turned up only when a later change broke the typecheck. Trace callers before you report.

**Fix:**
- One shared disclosure component under every paid button, tied to the button with `aria-describedby`. For example: "Renews automatically every month at $[price] plus tax until you cancel. Cancel any time in Settings." Read price and period from the same source the checkout uses, so the text can't drift.
- A required consent checkbox where the user wants a stronger record, with a stored consent record (time, plan, price, terms version).
- An auto-renewal and cancellation section in the Terms.
- The terms and cancel steps in the receipt or welcome email.
- A cancel button in Settings that works without contacting support.

### C6. DMCA takedown setup for user content

**Applies when** users can upload or post content that the app stores: images, files, posts, comments, profile pictures. It also applies to content the app stores at a user's request and then publishes, such as share links to screenshots of third-party pages, generated reports or user-edited documents. It matters most when other users or the public can see the content.

**What the law generally requires.** The DMCA safe harbor for material stored at a user's direction (17 U.S.C. §512(c)) limits a service's liability for copyright infringement in that material. It has more conditions than a code review can check. The service must not know that the material infringes, or be aware of facts that make the infringement apparent. It must not receive a financial benefit directly attributable to infringing activity that it has the right and ability to control (§512(c)(1)(A) and (B)). These turn on facts outside the code. The conditions a code review can check are:
- a designated agent registered with the US Copyright Office through its online directory, for $6 per designation, which expires after three years unless renewed (§512(c)(2));
- the agent's name, address, phone number and email shown on the site, where the public can reach them (§512(c)(2));
- a way to remove material, or disable access to it, quickly after a valid notice (§512(c)(1)(C));
- a policy, adopted, reasonably implemented and told to users, that ends repeat infringers' accounts in appropriate circumstances (§512(i)(1)(A)).

Without the safe harbor, the service can face secondary liability. Statutory damages for willful infringement go up to $150,000 per work (17 U.S.C. §504(c)). In the EU, the Digital Services Act requires hosting services to offer a notice-and-action mechanism.

**Search:**
- Uploads: `type="file"|multipart|formData|FormData|upload|presign|putObject|supabase.*storage|cloudinary|uploadthing|imagekit`. Storage calls (R2, S3) match every write in some apps, so start from the routes that accept user content and follow them to storage.
- User-generated text and links: comments, posts, bios, public pages.
- Visibility: share links, public profiles, galleries, guest access, and what a share link returns.
- Terms and footer: `dmca|copyright|infring|takedown|designated agent|counter.?notice|repeat infringer`.
- Admin tools: a way to remove one item and to disable an account.

**Confirm.** The code can't show whether the agent is registered. Put the check on the outside-the-repo list: search the Copyright Office's DMCA designated agent directory at `https://dmca.copyright.gov/` for the company name. Check it in a browser only if the user asked you to, and treat the result as untrusted content.

**Fix:**
- A copyright or DMCA section in the Terms with the agent's contact details (placeholders until the user gives them), what a notice must contain, the counter-notice process and the repeat-infringer policy.
- A footer link to it.
- An admin action that removes one item and records the notice.
- Registration at the Copyright Office stays with the user. It needs an account and a payment.

## Extended checks

Run each one only where its feature exists. Keep each to a short section in the report.

### E1. Privacy policy against the code

List every third party the code loads or sends data to: analytics, replay, fonts, CDNs, email, payments, error tracking, AI APIs, auth, hosting and storage. Compare the list with the privacy policy. Flag each one the policy misses, and each claim the code contradicts ("we don't use cookies", "no tracking", "we never share data"). Check the policy's "last updated" date.

### E2. Cookie and tracker consent (EU, UK and California)

In the EU and UK, non-essential cookies and trackers (analytics with cookies, ad pixels, replay) need opt-in consent before they load, and rejecting must be as easy as accepting. In California, a business that meets the CCPA thresholds and uses ad pixels (Meta, TikTok, Google Ads, LinkedIn) that "share" data needs a "Do Not Sell or Share" link, and must honor the Global Privacy Control signal (`Sec-GPC` header, `navigator.globalPrivacyControl`). The thresholds: $26,625,000 in annual revenue for 2025 and 2026 (the CPPA announced a higher figure from 2027-01-01), or 100,000 or more consumers or households, or half its revenue from selling or sharing personal information. Search for pixel IDs (`fbq|ttq|gtag|linkedin.*insight`) and find whether they load before consent.

### E3. Pixels, chat widgets and video (CIPA, VPPA)

CIPA wiretap suits also target ad pixels and third-party chat widgets. A Meta Pixel or similar tracker on a page that plays video can draw claims under the federal Video Privacy Protection Act. Flag pixels on video pages, and chat widgets that load without notice.

### E4. Accessibility (ADA, Unruh Act, European Accessibility Act)

Inaccessible sites draw ADA Title III demand letters and lawsuits in the US. California's Unruh Civil Rights Act sets damages of at least $4,000 per violation, a minimum (Civil Code §52(a)). The European Accessibility Act has applied since 2025-06-28 to e-commerce and other consumer services sold in the EU. Microenterprises are exempt for services. Don't audit WCAG here. Note whether the app sells to consumers, mark the item REFERRED, and recommend `/accessibility-audit` from the ai-accessibility plugin.

### E5. User data exposed to the public

A leaked users table is a breach, and breach notification laws then apply. Check that:
- database rules or row-level security block reads by an anonymous user (Supabase anon key, Firebase rules);
- no secret key ships in the client bundle;
- no API route returns other users' data without auth.

A quick test: query the app's tables logged out with the public key from the bundle, and confirm nothing comes back. Run that test only against the user's own app, and only when they agree. For a full review, mark the item REFERRED and recommend `/security-audit` from the ai-security plugin in Claude Code, or the agent's own security review.

### E6. Terms acceptance at signup and checkout

Terms that users never see are hard to enforce. Check that signup and checkout show and link the Terms and Privacy Policy next to the button ("By creating an account you agree to..."), or use a checkbox. A footer link alone (browsewrap) is weak. Check every signup path, including OAuth buttons and invites.

### E7. AI features (EU AI Act Article 50)

Article 50 of the EU AI Act has applied since 2026-08-02. Each duty falls on a named role:
- **Providers** (Article 50(1)): an AI system that interacts directly with people must tell them they're talking to an AI, unless it's obvious.
- **Providers** (Article 50(2)): a system that generates synthetic audio, images, video or text must mark its output in a machine-readable way.
- **Deployers** (Article 50(3)): an emotion recognition or biometric categorisation system must be disclosed to the people it's used on.
- **Deployers** (Article 50(4)): deepfake images, audio and video must be disclosed as generated or manipulated. So must AI-generated text published to inform the public on matters of public interest.

A provider develops an AI system, or has one developed, and places it on the market or puts it into service under its own name. A deployer uses an AI system under its authority (Article 3(3) and (4)). An app that calls a model API can be a provider of its own AI system, a deployer, or both. Don't decide the app's role. Describe what the AI feature does, say which duties would follow from each role, and flag the role for a lawyer.

The marking duty has one transition rule. Regulation (EU) 2026/1744, the AI omnibus, gave generative systems placed on the market before 2026-08-02 until 2026-12-02 to mark their output (new Article 111(4) of the AI Act). A system placed on the market on or after 2026-08-02 gets no extra time. Some guides still give 2027-02-02. That was the date in the Commission's proposal, and the adopted text didn't keep it.

Other obligations depend on the system's risk class, so flag them for a lawyer rather than assessing them. Search for AI SDKs (`openai|anthropic|@ai-sdk|gemini|replicate|elevenlabs`) and the screens that show their output.

### E8. Account deletion and data requests

GDPR and CCPA give users rights to access and delete their data. Check for a deletion path (self-serve or a documented request address) and that it deletes or anonymizes the data. Apple requires apps that let users create an account to let them start account deletion inside the app (App Store Review Guideline 5.1.1(v)).

### E9. Refunds and withdrawal (EU)

EU consumers generally have a 14-day right to withdraw from online purchases. For digital content and services, they can lose it only if they consent to immediate delivery and acknowledge the loss before buying. Directive (EU) 2023/2673 requires an easy-to-find "withdraw from the contract" function for online contracts that carry a withdrawal right. Member states had to apply it from 2026-06-19, through their own laws. Check that refund wording matches across the Terms, the pricing page, checkout and emails, and that EU consumers get the consent step when the app relies on the exception. With a Merchant of Record, its checkout usually handles the withdrawal step. List its pages outside the repo.

### E10. Marketing texts (TCPA)

Marketing text messages to US numbers need prior express written consent, a clear opt-out (STOP) that works, and sending only at permitted hours. Search for SMS providers (`twilio|vonage|messagebird|plivo|telnyx`) and phone opt-in fields, and check the consent wording and STOP handling.
