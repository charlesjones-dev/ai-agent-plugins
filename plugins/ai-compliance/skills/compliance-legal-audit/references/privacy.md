# Privacy checks

Load when the app has accounts or stored personal data, non-essential cookies or a consent banner, third-party scripts, fonts, CDNs or embeds, signals of children or students, or health, biometric or recording features. Search C1's audience signals in every repo. Source IDs point to [sources.md](sources.md).

## C1. Children's data and age screening (COPPA)

**Applies when** the app collects personal information (an account, an email, a photo, a persistent identifier used for tracking) and either is directed to children under 13 or learns that a user is under 13. Whether a service is directed to children depends on the service itself: its subject matter, visuals, characters, activities, music, models, language, ads and evidence of who actually uses it (S: coppa-rule). A general-audience app with no sign of a young audience needs no age gate under COPPA. A minimum age in its Terms is still prudent.

**What the law generally requires.** Notice to parents and verifiable parental consent before collecting a child's personal information. The amended rule applies in full since 2026-04-22. It adds separate parental consent for disclosures to third parties that aren't integral to the service, a written security program, a written retention policy, and biometric identifiers as personal information (S: coppa-rule). Civil penalties go up to $53,088 per violation, a maximum (S: ftc-penalty). The FTC's 2026-02-25 policy statement encourages age-verification technology (S: ftc-coppa-av). An app store age signal can give actual knowledge of a user's age range. In California, from 2027-01-01, it does so on the product's website too (S: ca-ab1043). See M2 in [platforms.md](platforms.md).

**Search:** audience signals `child|kid|junior|minor|student|school|classroom|parent|guardian|grade|teen|family` in role names, enums, copy and fields; age collection `birth|\bdob\b|birthday|\bage\b|year_of_birth|over 13|under 13|at least 1[3-8]`; every path that creates an account (signup, OAuth callback, invite, admin-created); the Terms' eligibility clause and the policy's children's section.

**Confirm.** Keep the two triggers apart. A role, plan or feature labeled for children is a strong sign that the service, or that part, is directed to children (S: coppa-faq). Actual knowledge means the operator knows a particular user is under 13, for example from an age the user entered or a parent's report. Either contradicts a policy that says "we don't knowingly collect data from children". **Earlier runs missed** a kids' role that only a search for role names found, and an age check that the invite flow skipped.

**Fix:** a general audience needs a 13+ (or 18+) eligibility clause, shown and linked at signup. A neutral age screen asks for month and year of birth or a full date, with no default and no hint at the "right" answer, before other data. It is enforced on the server in every account path, with a cookie so a second try fails (S: coppa-faq). A general-audience app may then block users under 13. A mixed-audience service may not block them altogether, and collects nothing from them without parental consent. A service aimed mainly at children needs verifiable parental consent and a lawyer.

## C2. Fonts and assets loaded from third-party servers (GDPR)

**Applies when** EU or EEA visitors are a real audience (step 2, question 1).

**What the law generally requires.** Loading a font from Google sends the visitor's IP address to Google. On 2022-01-20 a Munich court ordered a site owner to pay a visitor €100 for this without consent, and German warning letters followed (S: lg-muenchen-fonts). The CJEU is now deciding the damages questions, including visits made only to claim damages. An Advocate General gave an opinion on 2026-11-05, and the case is pending (S: cjeu-c654-25). The same reasoning reaches other CDNs, maps and video embeds.

**Search:** `fonts\.googleapis\.com|fonts\.gstatic\.com|use\.typekit\.net|kit\.fontawesome\.com|cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|unpkg\.com`, `@import url\(.*googleapis`, `preconnect`. Framework options: `next/font/google` self-hosts at build time (fine). `@nuxt/fonts` downloads by default (check `provider`). `@nuxtjs/google-fonts` depends on `download` (read the installed default). `@fontsource/*` is self-hosted (fine). Also emails, PDFs and OG image generators, the CSP's `font-src`, `google.com/maps`, `youtube.com/embed`, and avatar or logo URLs a user can type (a CSP `img-src https:` is the clue).

**Confirm** in the built output or the live HTML and CSS. Config alone isn't enough.

**Fix:** self-host fonts, remove `preconnect` tags and Google hosts from the CSP, put maps and video behind click-to-load (`youtube-nocookie.com`), and serve user avatars from the app's own storage.

## C3. Session replay and recording without consent (CIPA and GDPR)

**Applies when** any session replay, heatmap, keystroke or chat-recording tool loads, including through a tag manager.

**What the law generally requires.** California plaintiffs sue under Penal Code §631, claiming a third-party replay or chat tool "wiretaps" visitors without consent. A plaintiff can recover the greater of $5,000 per violation or three times actual damages, a fixed amount that needs no proof of damages (S: ca-cipa-637-2). From 2027-01-01, SB 690 (Chapter 976, signed 2026-09-30) lets only the Attorney General bring §638.51 claims against private parties over websites and apps, including pending claims filed within two years before that date. It leaves §631 and §632 claims untouched (S: ca-sb690). In the EU and UK, replay needs opt-in consent (S: eu-eprivacy, uk-pecr-6). Masked inputs lower the risk but don't remove it.

**Search:** `hotjar|fullstory|logrocket|clarity\.ms|smartlook|mouseflow|contentsquare|quantummetric|glassbox|heap|openreplay|rrweb|inspectlet|luckyorange`; PostHog `session_recording|maskAllInputs`; Sentry `replayIntegration|replaysSessionSampleRate|maskAllText`; Datadog `sessionReplaySampleRate`; tag managers `GTM-`; chat widgets `intercom|drift|crisp|tawk|zendesk|livechat|hubspot`; consent tools `cookieyes|onetrust|cookiebot|klaro|osano`. Find whether the recorder loads before or after consent, and whether the policy names it. Hosts can inject scripts at the edge, so list the host's dashboard outside the repo.

**Earlier runs missed** a replay script served under a short proxied path. Use the paths the live HTML references.

**Fix, in order:** remove the recorder if nobody uses it; load it only after opt-in; mask all inputs and text and block checkout and account pages; name the tool in the policy. A policy that says "we don't record" while a recorder runs is high severity.

## E2. Cookie and tracker consent (EU, UK and California)

**Applies when** the app sets non-essential cookies or loads third-party trackers, analytics or ad pixels. In the EU, non-essential cookies and trackers need opt-in consent before they load, and rejecting must be as easy as accepting (S: eu-eprivacy). In the UK since 2026-02-05, cookies used only to produce statistics about how the service is used, in order to improve it, and preference cookies, need no consent if users get clear information and a free way to object (S: uk-pecr-a1). A third-party analytics tool can qualify only when the provider uses the data for that purpose alone. Check the purpose, the provider's terms, the notice and the objection control. Advertising, cross-site tracking, replay and identifying users never qualify, so don't clear an ad pixel with it. In California, a business that meets a CCPA threshold and shares data through ad pixels must offer an opt-out and honor Global Privacy Control (`Sec-GPC`, `navigator.globalPrivacyControl`). The regulations allow a "Do Not Sell or Share My Personal Information" link, an alternative opt-out link, or in some cases frictionless processing of opt-out signals, which still needs a notice in the privacy policy (S: ccpa-regs). The thresholds are annual revenue over $26,625,000 ($28,488,750 from 2027-01-01), buying, selling or sharing the data of 100,000 or more consumers or households, or half its revenue from selling or sharing it (S: ccpa-thresholds). Search `fbq|ttq|gtag|linkedin.*insight|_linkedin_partner_id` and find whether they load before consent.

## E3. Pixels, chat widgets and video (CIPA, VPPA)

**Applies when** the app loads an ad pixel or a third-party chat widget. CIPA wiretap suits also target ad pixels and third-party chat widgets. Under the Video Privacy Protection Act, the Supreme Court held on 2026-12-09 that anyone who subscribes to any good or service of a video provider, a newsletter included, is a "consumer" (S: scotus-salazar). The Act still needs a disclosure that ties a person to specific videos. Flag the combination of video pages, an ad pixel that sends page URLs or video IDs, and any signup (account or newsletter). Ad pixels on health, symptom or wellness pages are a separate, high-severity finding (P1).

## E8. Account deletion and data requests

**Applies when** users can create accounts or the app stores personal data about them. GDPR and CCPA give users rights to access and delete their data, with lawful exceptions such as legal obligations (S: gdpr-17, ccpa-rights). Apple requires in-app account deletion when an app lets users create an account (S: apple-guidelines). Google Play requires both an in-app path and a web link that works without the app (S: play-deletion). Trace the deletion path: the database row, uploaded files, vendor records (payment, email, analytics, AI logs), and backups with their retention. Check that deleting an account cancels an active subscription, or warns the user and keeps a way to manage billing. Billing that continues silently after deletion, or leaves the user no way to manage or cancel it, is a high-severity finding. A store-managed subscription that the app tells the user to cancel in the store is fine.

## P1. Health, biometric and recording data

**Applies when** the code stores or infers health facts (symptoms, mood, cycle, pregnancy, weight, sleep, medication, therapy notes), face or voice templates, or records calls or meetings. A generic project tool doesn't trigger this.

**What the law generally requires.**
- Washington's My Health My Data Act covers consumer health data with no size threshold. It needs a separate health data privacy policy linked from the home page, and consent before collecting or sharing the data beyond what is necessary to provide the product the consumer asked for. People can sue through the state Consumer Protection Act (S: wa-mhmda).
- The FTC's Health Breach Notification Rule reaches health apps outside HIPAA. An unauthorized disclosure, such as to an ad platform, can be a breach (S: ftc-hbnr).
- Illinois's BIPA requires a written release before collecting face geometry or a voiceprint, with liquidated damages of $1,000 per negligent and $5,000 per intentional or reckless violation, or actual damages if greater. Those are fixed amounts. Repeated collection from the same person by the same method counts as one violation (S: il-bipa). Suits now target AI notetakers and voice tools.
- California requires every party's consent to record a confidential call (S: ca-cipa-632).
- Texas lets even a small business sell sensitive data only with consent (S: tx-tdpsa).
- HIPAA applies only to covered entities and their vendors. A "HIPAA compliant" badge doesn't replace this analysis.

**Search:** fields and events `symptom|diagnos|medication|period|cycle|pregnan|mood|therapy|weight|bmi|sleep|glucose|fertility|sobriety`; the same values inside `track\(|gtag\(|fbq\(|capture\(`, error context or AI prompts; `HKHealthStore|health-connect`; biometrics `face-api|mediapipe.*face|rekognition|compareFaces|deepface|insightface|liveness|voiceprint|speaker.?(id|embed|verif)`; recording `MediaRecorder|getDisplayMedia|record:\s*true|recordingStatusCallback`. A selfie used only as an avatar isn't biometric data. A face template stored for login is.

**Fix:** keep health values out of analytics, ads and error tools; a health data policy, and separate consent choices for collection and for sharing that the feature doesn't need; a written release and retention schedule before biometric capture; a recording announcement and consent. Recommend a lawyer before launch.

## P2. Withdrawing consent stops the processing

**Applies when** the app asks for consent (cookies, marketing, data use). GDPR says withdrawing consent must be as easy as giving it (S: gdpr-7). Trace a withdrawal: the stored preference, the next page load, queued events and the marketing list. A banner with no way back, or a tag that still fires after withdrawal, is a finding.
