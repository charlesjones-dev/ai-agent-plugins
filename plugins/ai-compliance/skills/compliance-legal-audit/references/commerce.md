# Commerce checks

Load when the code has a charge path: a payment SDK, a checkout call, a pricing page, a trial, a subscription or a refund flow. Also load it for team or organization plans, or when the app stores a business customer's own end-user data, and then run only K3 if there is no charge path. Source IDs point to [sources.md](sources.md).

**Merchant of Record.** With a Merchant of Record (Paddle, Polar, Lemon Squeezy, FastSpring, an app store), the MoR is the seller in law. It runs the checkout, the receipt, tax collection and often cancellation. The app's own pricing page and buttons are still the app's. Note which provider is the MoR and list its hosted pages outside the repo.

## C5. Trial, renewal and cancellation

**Applies when** the app sells a subscription, a membership, a trial that converts to paid, or any plan that renews. California's Automatic Renewal Law protects consumers in California who buy for personal or household use (S: ca-arl). A tool sold only to businesses may fall outside it, but that is the user's answer (step 2, question 2), not an assumption.

**What the law generally requires.**
- **California.** Before purchase, the renewal terms "in visual proximity" to the request for consent, clear and conspicuous: that it renews until cancelled, the cancellation policy, the recurring charge, the renewal period, and the price after a trial. Express consent to those terms, kept as a record for at least three years or one year after the contract ends, whichever is longer. An acknowledgment after purchase. A notice 15 to 45 days before renewal when the initial term is a year or longer. A reminder 3 to 21 days before a promotional period of more than 31 days ends, which the 15 to 45 day notice replaces when both apply. An annual reminder, which is still required, and notice 7 to 30 days before a price change. Online cancellation for online signups, with limits on save offers. A prominent, preformatted cancellation email that the consumer can send without adding information also counts. The seller may ask the consumer to sign in first, but must offer another way to cancel to a consumer who can't or won't sign in. These AB 2863 rules apply to contracts made, changed or extended since 2025-07-01 (S: ca-arl).
- **Federal.** ROSCA requires the material terms before the seller obtains billing information, express informed consent before the charge, and a simple way to stop charges (S: rosca). A trial that collects a card at signup must show the terms at that step. The FTC's 2024 click-to-cancel rule was vacated on 2025-07-08 (S: ftc-nor-vacated).
- **Card networks.** Visa and Mastercard require reminders before a free trial converts and an easy online cancel. Read the processor's current guidance (S: card-trial-rules).
- **UK, upcoming.** New UK subscription rules come into force on 2027-01-01 for contracts made from then on: key information before the contract, reminders, easy exit, and a cooling-off period after some renewals, such as the end of a free or discounted period (S: uk-dmcc-subs). List them under "Dates ahead".

**Search:**
- Checkout entry points: `checkout|createCheckout|subscribe|upgrade|billing|portal|paywall|purchase`, and the SDK (`stripe|polar|paddle|lemonsqueezy|chargebee|revenuecat|storekit|play.?billing`). Find the function that starts checkout, then every caller: pricing page, upgrade modals, banners, settings, onboarding, composables and hooks, standalone upgrade pages.
- Renewal copy near each button: `renew|recurring|automatically|cancel|per month|/mo|billed|until you cancel|trial`.
- Consent and records: a checkbox or explicit text tied to the button; Stripe `consent_collection` and `custom_text`; a stored record with time, plan, price and terms version.
- Reminders: scheduled jobs and webhooks such as `customer.subscription.trial_will_end`, `invoice.upcoming`, and price-change emails.
- Cancellation: an online path and its steps. A path that obstructs or delays cancellation is a finding: it forces contact with support, asks for information beyond signing in, or sends the user through save offers with no direct cancel button. A short in-account path with one confirm step is fine, and so is a preformatted email the user can send at once.

**Confirm.** A hosted checkout page shows its own text, which the repo may not control. Mark its wording CAN'T VERIFY FROM CODE and list it. **Earlier runs missed** two of five checkout buttons, found only when a later change broke the typecheck. Trace callers before you report.

**Fix:** one shared disclosure under every paid button, tied with `aria-describedby`, reading price and period from the checkout's own source: "Renews automatically every month at $[price] plus tax until you cancel. Cancel any time in Settings." A stored consent record. Reminder emails on the schedule above. A cancel button in Settings that works without support. An auto-renewal and cancellation section in the Terms.

## K4. Honest prices and urgency

**Applies when** the app shows prices, discounts or offers.

**What the law generally requires.** California bans advertising a price that leaves out mandatory fees, other than government taxes and shipping, since 2024-07-01 (S: ca-sb478). The UK bans drip pricing since 2025-04-06 (S: uk-dmcc-ucp). A "was" price must be one the seller genuinely offered, in good faith, for a reasonably substantial period, and copy that implies sales at that price needs sales behind it (S: ftc-233).

**Search:** the same plan's price on the pricing page, in checkout code, emails and metadata; fees added at checkout (`fee|surcharge|processing|service charge`); strike-through prices (`line-through|<del>|originalPrice|compareAt`); countdowns and scarcity (`countdown|offer ends|only \d+ left|spots left|people viewing`). Trace each one before you call it fake: a deadline that resets for each visit (built from `Date.now() +`, local storage or `Math.random`) and a stock count with no inventory or enforcement behind it are fake. A real per-customer offer window or a fixed cohort size is not. Pre-ticked boxes: `defaultChecked|checked={true}` on marketing or consent boxes.

**Fix:** the full price on the button, with no added fees; remove fake timers and stock counts, "was" prices never genuinely offered, and pre-ticked boxes.

## E9. EU withdrawal, price display and the order button

**Applies when** the app's own checkout sells to EU consumers.

**What the law generally requires.** EU consumers generally have 14 days to withdraw from an online contract (S: eu-crd).
- **Digital services, such as SaaS.** The consumer keeps the right to withdraw. If the consumer expressly asked for the service to start during the 14 days, a withdrawing consumer pays for what was supplied, pro rata. The consumer pays nothing if there was no express request, or if the trader didn't give the required information about the right and the cost (S: eu-crd). A continuing subscription is not "fully performed" at signup. The CJEU treated a streaming service as a digital service, not digital content (S: cjeu-c234-25).
- **Digital content not on a tangible medium.** The right ends at delivery only if the consumer consented to immediate supply, acknowledged losing the right, and got a confirmation of both.
- **Withdrawal function.** Since 2026-06-19, member states require an easy-to-find "withdraw from contract" function for online contracts that carry the right, with a confirmation step and an acknowledgment of receipt on a durable medium, such as an email with the date and time (S: eu-2023-2673).
- **Order button.** It must say that ordering creates an obligation to pay, such as "Pay now" or "Subscribe and pay" (S: eu-crd). Prices shown to consumers include taxes.

**Search:** the request-to-start consent step and the information shown with it, the withdrawal function and its confirmation email, the label of the control that submits the paid order (a generic `Subscribe`, `Continue` or `Get started` on that control fails; for German, `zahlungspflichtig|kostenpflichtig|kaufen` is a search aid, and the test is whether the label says plainly that the order costs money. A trial signup that authorizes charges to start later on their own creates a payment obligation, so the control that submits that signup needs the pay wording. A free-trial button is fine when that step authorizes no later charge. On a hosted checkout, that control is the processor's, so mark its label CAN'T VERIFY FROM CODE and list it outside the repo), refund wording across the Terms, pricing page, checkout and emails, and consumer prices shown `excl|\+ ?VAT`.

**Fix:** a request-to-start checkbox with pro rata refunds, a withdrawal link in the account and the confirmation email, a button that says the order costs money, and tax-inclusive consumer prices. With a Merchant of Record, its checkout usually handles this. List its pages outside the repo.

## K1. Card data and the payment processor's rules

**Applies when** the app takes card payments.

**What the rules generally require.** PCI DSS is a contract duty through the processor. A merchant that never touches card data and uses the processor's hosted page or fields qualifies for the short questionnaire (SAQ A). Since 2025-04-01, an embedded payment form also needs the merchant to confirm the page resists script attacks (S: pci-saq-a). Processors keep lists of restricted and prohibited businesses, and they can hold funds or close the account (S: processor-lists). Disputes above the card networks' limits lead to monitoring programs.

**Search:** card fields that are not the processor's (`card_?number|cc_number|cvv|cvc|\bpan\b|exp_month`) in forms, server routes, schemas and logs; request-body logging on checkout routes; third-party scripts on the payment page; the product's category against the processor's list (the tripwires in step 2 overlap); `statement_descriptor`, a receipt email and a refund policy. `last4` and test fixtures are fine.

**Fix:** hosted checkout or hosted fields; no card data on the server or in logs; fewer scripts on payment pages; a clear statement descriptor and a refund policy. If the product category is restricted, flag it and point the user to the processor's current list.

## K2. Tax setup

**Applies when** the app sells through its own payment account, not a Merchant of Record. Don't compute rates or decide nexus. Report the code signal and put registration outside the repo.

**What the law generally requires.** A seller with no EU establishment owes VAT on digital services to EU consumers from the first sale, usually through the non-Union One Stop Shop (S: eu-oss). A non-UK seller registers for UK VAT from the first supply of digital services to UK consumers (S: uk-vat-nets). US states can require collection without a physical presence once a seller passes their thresholds. California (S: ca-sb122) and Colorado (S: co-hb26-1223) tax SaaS from 2027-01-01.

**Search:** Stripe `automatic_tax|tax_behavior|tax_id_collection|stripe\.tax|tax_rates`; a Merchant of Record SDK; a VAT or tax ID field for business buyers; "plus tax" or "incl. VAT" copy and whether the code contradicts it.

**Fix:** turn on the processor's tax calculation and tax ID collection, or move to a Merchant of Record. Restrict sales to regions where the user is registered until the rest are done. List registrations outside the repo.

## K3. Selling to businesses: DPA and subprocessor list

**Applies when** the app has team or organization plans, or stores its customers' own end-user data. A GDPR processor needs a contract with set terms on instructions, confidentiality, security, subprocessors, assistance, deletion and audits (S: gdpr-28). The harm is usually a stalled sale, not a fine. Search for `dpa|subprocessor|data-processing|trust|security` pages. Build a subprocessor list from the vendors L2 (E1) found in [launch.md](launch.md), and compare it with any published list. Check that a tenant's data can be exported and deleted at contract end. The DPA's text and the EU representative stay outside the repo.
