# Platform checks

Load when the repo has an iOS or Android app (`*.xcodeproj`, `Info.plist`, `AndroidManifest.xml`, `app.json` or `app.config.*` with native builds, `capacitor.config`, `pubspec.yaml`), a Google OAuth scope beyond basic sign-in, a scraper in runtime code, or a product built on another platform's API (a marketplace app, a social or data API). Ignore test folders and dev dependencies. These rules are platform contracts, not law, but a platform enforces them at once: a rejected build, a blocked consent screen or a revoked key. Source IDs point to [sources.md](sources.md).

## M1. App store review gates

**Applies when** the repo ships an iOS or Android app. A web app skips M1 and M2.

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

**Applies when** the app ships through an app store to users in these states. The laws are new and in litigation, so re-check their status before you report.

**What the law generally requires.** Texas's App Store Accountability Act is in force while its appeal is pending. The Fifth Circuit stayed the injunction against it on 2026-06-04, and the Supreme Court declined to vacate the stay on 2026-07-06. Developers must use the age category the store provides (S: tx-sb2420). Utah's developer duties start on 2027-05-06 (S: ut-app-store). California's Digital Age Assurance Act requires covered developers to request an age-bracket signal from 2027-01-01 (S: ca-ab1043). An age signal the app receives can be actual knowledge that a user is under 13, which brings in COPPA (C1 in [privacy.md](privacy.md)).

**Search:** `DeclaredAgeRange|requestAgeRange|AgeSignals|AgeSignalsManager|ageBracket`, and what the app does with the result.

**Fix:** use the platform's age APIs where the law applies, treat an under-13 signal as actual knowledge, and don't collect full birth dates from everyone to solve this.

## M3. Google OAuth verification

**Applies when** the app asks for Google scopes beyond basic sign-in, on the web or on mobile.

**What the rules generally require.** Sensitive and restricted scopes need Google's verification before the app leaves test mode. Unverified apps show a warning and have a user cap. Restricted scopes, such as most Gmail scopes and full Drive access, also need an annual third-party security assessment (CASA) when the data is stored on or passes through the app's servers. Google's policy limits how the data may be used, including for training AI models (S: google-oauth).

**Search:** `googleapis\.com/auth/(gmail|drive|calendar|contacts|spreadsheets|documents|youtube|fitness)[\w.]*|mail\.google\.com`, where the data goes (server storage, queues, AI prompts, training sets), and whether a narrower scope (`drive.file`, `gmail.send`) would do.

**Fix:** ask for the narrowest scope; keep restricted data off the server where the feature allows; never feed it into model training; start verification before launch, because it can take weeks.

## M4. Scraping and third-party APIs

**Applies when** runtime code scrapes sites or the product depends on another platform's API (`puppeteer|playwright|cheerio|scrapy|firecrawl|apify|serpapi|yt-dlp`). Ignore these tools in test folders and dev dependencies. Don't judge contract or access law. Name each target host and API, note whether the app stores personal data from them, and put "read each target's terms" on the outside-the-repo list. A platform can revoke a key or block the app at any time, so a business that depends on one API is a risk to name. Marketplace platforms may also require privacy webhooks, such as Shopify's `customers/redact`, `shop/redact` and `customers/data_request`.
