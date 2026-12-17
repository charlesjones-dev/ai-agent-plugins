# AI checks

Load when the code calls a model SDK or API (`openai|anthropic|@ai-sdk|gemini|@google/genai|generativelanguage|replicate|elevenlabs|mistral|groq|together|fal`), or shows a chat persona or generated text, images, audio or video. Source IDs point to [sources.md](sources.md).

## E7. Disclosure, output marking and banned uses (EU AI Act and California)

**What the law generally requires.**
- **EU, Article 50, since 2026-08-02.** Each duty falls on a role. Providers (who develop a system and place it on the market under their own name) must tell people they are talking to an AI unless it's obvious, and must mark synthetic audio, images, video and text in a machine-readable way. Deployers (who use a system under their authority) must disclose emotion recognition and biometric categorisation, and must disclose deepfakes. They must also disclose AI-generated text published to inform the public on matters of public interest, unless it went through human review or editorial control and someone holds editorial responsibility for it. Article 50 has exceptions, such as assistive or standard editing (S: eu-ai-act). The transition for marking by systems placed on the market before 2026-08-02 ended on 2026-12-02 (S: eu-2026-1744).
- **EU, Article 5, since 2026-12-02.** Bans systems that generate realistic sexual images, video or audio of an identifiable person without consent, and systems that generate child sexual abuse material. For providers, it applies when that is the system's intended purpose, or a foreseeable result without adequate safeguards (S: eu-2026-1744).
- **California AI Transparency Act, since 2026-08-02.** A person who produces a generative AI system that is publicly accessible in California must embed latent disclosures in the image, video and audio content it creates or substantially alters, as far as technically feasible, and offer a free tool to check them. SB 1000 removed the 1 million user threshold on 2026-09-30 (S: ca-ai-transparency). Whether an app that wraps another provider's model "produces" a system is unresolved. Flag it for a lawyer.

An app that calls a model API can be a provider, a deployer, or both. Don't decide the role. Describe what the feature does, say which duties would follow from each role, and flag the role for a lawyer. Other obligations depend on a system's risk class. Decisions about jobs, credit, housing, insurance or education are a tripwire (step 2). Colorado's law on them applies from 2027-01-01. A stipulated court order holds back enforcement until 14 days after the court rules on a motion for a preliminary injunction, so re-check its status (S: co-sb26-189).

**Search:** the screens that show model output, image and audio generation (`images\.generate|dall-e|stable.?diffusion|flux|tts|voice`), metadata or watermark code (`c2pa|watermark|exif|xmp`), and prompt or feature code that edits photos of people.

**Fix:** label generated media and keep a machine-readable mark (C2PA metadata, for example) on downloads; refuse sexual edits of real people's photos and any image of a minor in a sexual context, with input and output filters; flag the provider or deployer role for a lawyer.

## A1. Telling users they're talking to a bot, and companion chatbots

**Applies when** a chat, voice or email feature replies with generated content, or a persona acts as a friend, partner, coach or therapist.

**What the law generally requires.**
- California makes it unlawful to use a bot to mislead a person about its artificial identity to sell something or influence a vote. A clear disclosure is a safe harbor (S: ca-17941).
- California's companion chatbot law (SB 243), since 2026-01-01, requires an operator to disclose that the companion is AI when a reasonable person would be misled into thinking they are talking to a person, and to publish and follow a protocol for suicide and self-harm. When it knows a user is a minor, it must always disclose the AI; by default at least every three hours in a continuing interaction, remind the user that the companion is AI and to take a break; and take reasonable measures against sexually explicit images and against telling the minor to engage in sexual conduct. A person injured by a violation can sue for the greater of actual damages or $1,000 per violation, plus fees (S: ca-sb243).
- California's SB 1119 takes effect 2027-01-01 and replaces SB 243's duties for minors. Every operator must determine users' ages or apply the child protections to everyone, and an operator that excludes children must still verify ages and publish how. Operators that allow child users get more duties from 2027-07-01: a documented child-safety risk assessment before offering a new or substantially modified companion chatbot; child protections such as memory off by default and session limits; and limits on ads to children and on selling children's personal information. Their independent audits come later: the first by 2029-01-01 or when the chatbot is first offered, whichever is later, and operators under $500 million in prior-year revenue are exempt until 2032. A child actually harmed because specified safeguards were missing can sue. The chaptered text gives the age duty and the end of SB 243's duties for minors no later date, so both apply from 2027-01-01. That leaves six months in which the law requires neither set for minors. Keeping SB 243's safeguards through that gap is prudent, not required. Flag the dates for a lawyer (S: ca-sb1119).
- New York's companion law (General Business Law Article 47) applies since 2025-11-05. It requires telling users that they aren't talking to a person at the start of an interaction (once a day is enough for this opening notice) and at least every three hours during a continuing one, and a protocol for users who express suicidal thoughts or self-harm. Its Attorney General enforces it (S: ny-companion).

**Search:** the chat component's first message and label; a human name or photo on a model's replies; "Talk to our team" buttons that open a model; persona prompts `girlfriend|boyfriend|companion|friend|therapist|coach|roleplay|character`; crisis handling `suicid|self.?harm|988|crisis`; age signals near the chat.

**Fix:** a persistent label such as "This is an automated assistant"; no human name or photo on a model; for a companion persona, the AI disclosure, a crisis-response path that points to 988 or local services, and a lawyer's review.

## A2. AI provider terms, retention and training

**Applies when** the app sends user data to a model provider.

**What the rules generally require.** Each provider's usage policy and terms are a contract the provider enforces by suspending the key. They restrict uses such as high-stakes decisions without human review, medical or legal advice, and services for children. Some limit which tier may serve users in some regions (S: ai-provider-terms). Read the current policy for each SDK found. Don't paraphrase a policy from memory. A provider's data retention and training settings must match what the privacy policy and the site promise (L1 and L3 in [launch.md](launch.md)). Apple requires clear disclosure and explicit permission before an app shares personal data with a third-party AI (S: apple-guidelines).

**Search:** provider and model IDs; options such as `store:\s*true`, retention or zero-data-retention settings, free-tier keys; prompts that include user files, emails or health data; model weights with non-commercial licenses (`cc-by-nc|non-commercial|research only` in model cards, `flux.?1.?dev`).

**Fix:** a paid tier or zero-retention setting where the promise needs it, a consent screen before sharing personal data with the model, a privacy policy that names the provider and what it keeps, and a commercially licensed model.
