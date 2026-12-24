# Platform checks

Load when the repo has an iOS or Android app (`*.xcodeproj`, `Info.plist`, `AndroidManifest.xml`, `app.json` or `app.config.*` with native builds, `capacitor.config`, `pubspec.yaml`), a desktop app built for a store (`Package.appxmanifest`, a `mas` or `appx` target), a backend or website that shares accounts with a store app (`apple-app-site-association`, `assetlinks.json`, native sign-in routes), a Google OAuth scope beyond basic sign-in, a scraper in runtime code, or a product built on another platform's API (a marketplace app, a social or data API). Ignore test folders and dev dependencies. Except for M2, these rules are platform contracts, not law, but a platform enforces them at once: a rejected build, a blocked consent screen or a revoked key. Source IDs point to [sources.md](sources.md).

## M1. App store review gates

**Applies when** the repo ships an iOS or Android app. A web app skips M1. It skips M2 only when no store app shares its accounts.

**What the rules generally require.** Read the current guidelines. Apple's page shows its "updated" date (S: apple-guidelines).
- **Payments (Apple 3.1.1 and 3.1.2).** Digital goods and subscriptions sold inside the app generally use in-app purchase. Rules on links to outside purchase differ by storefront and change often, so read the current text. A subscription paywall shows the price, the period, how to cancel, and links to the Terms and Privacy Policy, with a restore-purchases button.
- **Login (Apple 4.8).** An app that uses a third-party or social login for the primary account must also offer an equivalent login that limits data to name and email, lets users keep their email private, and collects no app interactions for ads without consent. Some apps are exempt, such as those that use only the company's own accounts.
- **Account deletion (Apple 5.1.1(v), Google Play).** In-app deletion when the app lets users create an account. Google Play also requires a web deletion link that works without the app (S: play-deletion). See E8 in [privacy.md](privacy.md).
- **Personal data and AI (Apple 5.1.2(i)).** Clear disclosure and explicit permission before sharing personal data with third parties, including a third-party AI.
- **User content (Apple 1.2).** A filter for objectionable material, a way to report content, a way to block users, and published contact details.
- **Privacy declarations.** Apple's privacy manifest (`PrivacyInfo.xcprivacy`) for apps and SDKs that use certain APIs, and App Tracking Transparency before tracking (S: apple-privacy-manifest). Google Play's Data safety form must match the SDKs the app ships (S: play-data-safety).

**Search:** `StoreKit|react-native-iap|expo-in-app-purchases|revenuecat|play.?billing` against a web checkout for digital goods opened from the app; paywall copy and `restorePurchases`; social login (`GoogleSignIn|FBSDKLogin|expo-auth-session`) without `SignInWithApple|expo-apple-authentication`; a delete-account screen; model API calls in the app and a consent screen before them; report and block actions on user content; `PrivacyInfo.xcprivacy`; `ATTrackingManager|requestTrackingPermissions` next to tracking SDKs; empty or generic `NS\w+UsageDescription` strings.

**Fix:** per item. App Store Connect privacy labels and the Play Data safety form go on the outside-the-repo list.

## M2. Age signals from app stores

**Applies when** an app is offered in an app store, desktop stores included, to users in these states. California sets no size, revenue or audience threshold, so a free app with no accounts still counts. A website or backend that shares accounts with such an app is in scope too. California leaves out software that runs only inside a host application, such as browser extensions. These laws are new, so re-check their status.

**What the law generally requires.**
- **California, from 2027-01-01** (S: ca-ab1043). A developer requests an age-bracket signal (under 13, 13 to 15, 16 to 17, 18 or over) from the store or operating system when the app is downloaded onto a device and launched. A copy downloaded before 2027 of an app updated in 2026 or later needs the request before 2027-07-01. A received signal is actual knowledge of the age range across the app's platforms, including a website where the user has an account. It is the primary indicator of age unless the developer has clear and convincing information that differs. The developer doesn't share the signal for other purposes, never prompts a user to change their age, and **doesn't request a signal that no law requires**. The act itself requires no blocking, parental consent or ID check. The Attorney General enforces it, with a maximum of $2,500 per affected child for a negligent violation and $7,500 for an intentional one.
- **Texas.** Its act is in force while an appeal is pending: the Fifth Circuit stayed the injunction on 2026-06-04. Developers must use the age category the store provides (S: tx-sb2420).
- **Alabama, from 2027-01-01, Utah, from 2027-05-06, and Louisiana, from 2027-07-01** (S: al-hb161, ut-app-store, la-hb977). Alabama and Louisiana developers also confirm parental consent for minors through the store and report significant changes to the app. Alabama's rules are pending, and its Attorney General has said he won't enforce the act before they take effect (S: al-hb161-status).

An under-13 signal brings in COPPA (C1 in [privacy.md](privacy.md)). Under the CCPA, a covered business needs opt-in before it sells or shares the data of a user it knows is under 16 (S: ccpa-minors).

**Search:** `DeclaredAgeRange|requestAgeRange|requiredRegulatoryFeatures|isEligibleForAgeFeatures|declared-age-range|AgeSignals|getApplicableAgeFeatures|ageBracket|under_?13`. No match in a store app offered in California is FOUND, or a date ahead before 2027-01-01. On a match, trace the result to storage, logs, analytics, crash reports, ad SDKs and the server.

**Confirm** each of these when the app makes the request:
- **A region check comes first**, and it is the platform's own. Apple: `requiredRegulatoryFeatures` contains `.declaredAgeRangeRequired` (OS 26.4), or `isEligibleForAgeFeatures` (26.2, always false on macOS). Apple's docs don't say which one California sets (S: apple-age-api). Google: `getApplicableAgeFeatures()` returns `MANDATORY_SHARING` (S: play-age-signals). A request to every user, or a region guessed from IP, GPS or locale, is PARTIAL.
- **The entitlement** `com.apple.developer.declared-age-range` is in the signed build (S: apple-age-api).
- **A failed call isn't recorded as done**, and a restored backup doesn't carry the "done" marker to a new device.
- **The bracket isn't logged or shared.** Check logs, analytics and every third party. Google bans its use for ads, marketing, profiling and analytics (S: play-age-signals).
- **Every path honors an under-13 result** if the app acts on one: each sign-in route, OAuth callbacks, live sessions, API keys and the website.
- **The privacy policy** names the age range and matches the code. A line that says a prompt always appears is wrong where the store shares automatically.

**Fix:** request through the platform's API at launch, behind its region check, with gates at 13, 16 and 18. Keep only what a feature needs, often nothing but the request date. A declined, missing or failed signal changes nothing. Never collect birth dates to solve this. If the app has accounts, ask the user what happens to an under-13 account before you write code.

## M3. Google OAuth verification

**Applies when** the app asks for Google scopes beyond basic sign-in, on the web or on mobile.

**What the rules generally require.** Sensitive and restricted scopes need Google's verification before the app leaves test mode. Unverified apps show a warning and have a user cap. Restricted scopes, such as most Gmail scopes and full Drive access, also need an annual third-party security assessment (CASA) when the data is stored on or passes through the app's servers. Google's policy limits how the data may be used, including for training AI models (S: google-oauth).

**Search:** `googleapis\.com/auth/(gmail|drive|calendar|contacts|spreadsheets|documents|youtube|fitness)[\w.]*|mail\.google\.com`, where the data goes (server storage, queues, AI prompts, training sets), and whether a narrower scope (`drive.file`, `gmail.send`) would do.

**Fix:** ask for the narrowest scope; keep restricted data off the server where the feature allows; never feed it into model training; start verification before launch, because it can take weeks.

## M4. Scraping and third-party APIs

**Applies when** runtime code scrapes sites or the product depends on another platform's API (`puppeteer|playwright|cheerio|scrapy|firecrawl|apify|serpapi|yt-dlp`). Ignore these tools in test folders and dev dependencies. Don't judge contract or access law. Name each target host and API, note whether the app stores personal data from them, and put "read each target's terms" on the outside-the-repo list. A platform can revoke a key or block the app at any time, so a business that depends on one API is a risk to name. Marketplace platforms may also require privacy webhooks, such as Shopify's `customers/redact`, `shop/redact` and `customers/data_request`.
