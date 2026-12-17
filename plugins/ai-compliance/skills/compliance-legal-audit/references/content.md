# User content checks

Load when users can upload or post content that the app stores: images, files, posts, comments, chat between users, profile pictures, public profiles or share links. It also applies to content the app stores at a user's request and then publishes, such as share links to generated reports. Source IDs point to [sources.md](sources.md).

Never open, download or describe suspected child sexual abuse material, and never ask the user to send it. The audit reads code, not uploads.

## C6. DMCA takedown setup

**What the law generally requires.** The DMCA safe harbor for material stored at a user's direction limits a service's copyright liability (S: us-dmca-512). It also has conditions a code review can't check: no knowledge of infringement, and no direct financial benefit from infringement the service can control. The conditions a code review can check:
- a designated agent registered with the US Copyright Office ($6 per designation, renewed every three years), with the agent's name, address, phone and email on the site;
- a way to remove or disable material quickly after a valid notice;
- a counter-notice process that restores material after 10 to 14 business days unless the claimant sues;
- a repeat-infringer policy that is adopted, told to users and carried out.

Without the safe harbor, the service may face secondary liability. Statutory damages for willful infringement go up to $150,000 per work, a maximum (S: us-copyright-504). A missing registration means a possible loss of protection, not a violation in itself.

**Search:** uploads `type="file"|multipart|FormData|upload|presign|putObject|storage|cloudinary|uploadthing`; user text and public pages; visibility (share links, public profiles, galleries, guest access); terms and footer `dmca|copyright|infring|takedown|designated agent|counter.?notice|repeat infringer`; admin tools to remove one item and disable an account. Storage calls match every write in some apps, so start from the routes that accept user content.

**Fix:** a copyright section in the Terms with the agent's contact details (placeholders until the user gives them), what a notice must contain, the counter-notice process and the repeat-infringer policy; a footer link; an admin action that removes one item and records the notice. Registration stays with the user (it needs an account and a payment).

## U1. Intimate images: the Take It Down Act

**Applies when** the app is public and mainly hosts user content, such as a community, a gallery, a forum, a marketplace with photos or chat with images. A notes app with no sharing is likely outside it.

**What the law generally requires.** Since 2026-05-19, a covered platform must publish a clear, plain-language process for victims to request removal of non-consensual intimate images, including AI-generated ones. It must remove the image within 48 hours of a valid request and make reasonable efforts to find and remove known identical copies. The FTC enforces it, with civil penalties up to $53,088 per violation, a maximum (S: us-take-it-down).

**Search:** a report or flag control on each public item (`report|flag|abuse|moderat`), a published removal page, an admin queue with timestamps, removal that also finds identical copies (a content hash), and image generation from uploaded photos (`faceswap|undress|img2img`), which is a high-risk feature.

**Fix:** one "report this" flow with an intimate-image category, a public page that says how to request removal, a 48-hour queue with records of each request and action, and hash matching for copies. Keep the records the user needs to show the FTC.

## U2. Child sexual abuse material: reporting duty

**What the law generally requires.** A provider that gains actual knowledge of apparent child sexual abuse material must report it to NCMEC's CyberTipline and preserve the report's contents for one year. A knowing and willful failure to report can bring fines up to $600,000 for a first failure, or $850,000 for a provider with 100 million or more monthly users, both maximums. The law doesn't require monitoring or scanning (S: us-2258a). The EU AI Act bans AI systems that generate this material since 2026-12-02 (E7 in [ai.md](ai.md)).

**Search:** an admin path that removes access to an item but keeps it, instead of deleting it (`soft.?delete|quarantine|preserve|legal.?hold`), a staff process for reports, and whether the app generates images.

**Confirm.** A missing scanner is not a finding. The finding is an app with no way to report, preserve and escalate once someone at the company sees such material.

**Fix:** a quarantine action that hides an item and preserves it, a short internal procedure, and NCMEC registration (outside the repo). Leave reports and handling of the material to the user.

## U3. EU Digital Services Act basics for hosting

**Applies when** EU users are a real audience (step 2, question 1). The duties below apply to hosting services of every size. A public site alone doesn't show a "substantial connection" to the EU, so applicability may stay unresolved (S: eu-dsa).

**What the law generally requires.** A single contact point for authorities and one for users, with an electronic way to reach it. Terms that describe content restrictions and moderation. A notice-and-action mechanism that takes the reason, the URL, the notifier's name and email (optional for reports of the child sexual abuse and exploitation offences in Directive 2011/93/EU, Articles 3 to 7), and a good-faith statement. A statement of reasons to the user whose content is removed or restricted. Reporting suspected serious crimes that threaten life or safety. A provider with no EU establishment that offers services in the EU must name a legal representative there, with no size exemption. Micro and small platforms are exempt from the extra platform duties and transparency reports (S: eu-dsa).

**Search:** a contact page with an email for users and authorities, a report form with the fields above, a moderation section in the Terms, and a notice to the user when their content is removed.

**Fix:** a contact page, a report form with the required fields, a moderation section in the Terms, and a removal notice. Put the EU representative and the UK Online Safety Act risk assessment on the outside-the-repo list.
