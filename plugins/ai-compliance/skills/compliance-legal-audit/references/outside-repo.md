# Check outside the repo

The code can't show these. Put in the report only the items that the app's features or the user's answers trigger, grouped by milestone. For each one, say why it applies, where to check, and what closes it. Don't do these steps for the user: most need their account, a payment or a lawyer. Source IDs point to [sources.md](sources.md).

## Before launch

- **Legal entity.** The legal name the Terms, footer and receipts use, and the address to publish. A private mailbox can stand in for a home address only where it meets the statute's conditions (S: ca-17538d).
- **Claims.** Written permission for each customer quote and logo, and the report behind each badge (L1).
- **Live site.** The hosted legal pages, if a generator serves them, and scripts that a tag manager or the host injects (C3).
- **Breach plan.** One page: who decides, who notifies, and the deadlines. GDPR gives 72 hours to notify the authority (S: gdpr-33). California gives 30 days to notify residents (S: ca-sb446). Every US state has a breach law.
- **Specialist review** for each tripwire match (step 2).
- **AI providers.** The billing tier and data settings in each provider's dashboard (A2).

## Before the first payment

- **Seller of record.** Whether the processor or a Merchant of Record is the seller, from the signed agreement and a real receipt.
- **Processor approval.** The processor's current restricted-business list against the product (S: processor-lists).
- **Tax.** Registrations where the user sells: EU VAT through the One Stop Shop, UK VAT, and US states past their thresholds. California and Colorado tax SaaS from 2027-01-01 (S: ca-sb122, co-hb26-1223). A tax professional confirms these, not the audit.
- **Hosted checkout.** The renewal terms, button labels and cancellation text on the processor's or MoR's own pages (C5, E9).
- **Card compliance.** The PCI questionnaire in the processor's dashboard (K1).

## Before marketing email or texts

- **DNS.** SPF, DKIM and DMARC for the sending domain (C4).
- **Email tool.** The footer, postal address and unsubscribe settings for broadcasts sent from its dashboard.
- **Text registration.** Carrier registration for business texting, and Texas registration if it applies (E10).

## Before user uploads or chat

- **DMCA agent.** Registration in the Copyright Office's directory at `https://dmca.copyright.gov/`, and its renewal date (C6). Check it in a browser only if the user asks.
- **NCMEC.** Registration as an electronic service provider (U2).
- **EU representative.** A legal representative in the EU if the service targets EU users (U3).
- **UK Online Safety Act.** A user-to-user service with UK users needs an illegal-content risk assessment and its record (S: uk-osa).

## Before an app store or Google OAuth launch

- **Store declarations.** App Store Connect privacy labels, the Play Data safety form and Apple's EU trader status (M1).
- **Age rating answers.** Apple's new Shared Location and Dating and Relationships declarations, due by 2027-01-12 (S: apple-age-rating), and the Age Assurance answer if the app requests an age range.
- **Age signals.** The Declared Age Range capability on the App ID, and a check on a real device: Apple's sandbox age scenarios, and a build installed from Google Play (M2).
- **Google verification.** The OAuth consent screen's verification status, and a CASA assessment for restricted scopes (M3).

## Before the first business customer or a push into the EU, UK or Canada

- **DPAs.** A DPA with each vendor that processes personal data, and the DPA the user offers customers (K3).
- **EU representative.** Under GDPR Article 27 for a business with no EU establishment that targets EU users (S: gdpr-27).
- **UK ICO fee.** A controller outside the UK may owe it if it offers services to people in the UK or monitors them there (S: uk-ico-fee).
- **Quebec.** The title and contact details of the person in charge of personal information, published on the site (S: qc-law25).
- **Names.** A trademark search for the product name and domain before spending on the brand.
