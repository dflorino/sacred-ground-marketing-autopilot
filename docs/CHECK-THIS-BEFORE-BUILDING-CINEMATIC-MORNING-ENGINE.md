# CHECK THIS BEFORE BUILDING THE CINEMATIC MORNING ENGINE

**Founder lock — December 26, 2026.**

Read this entire document before developing, rendering, approving, wiring, or publishing Sacred Ground cinematic morning campaigns.

This does not replace [`CHECK-THIS-BEFORE-BUILDING-SM-CAMPAIGNS.md`](CHECK-THIS-BEFORE-BUILDING-SM-CAMPAIGNS.md). Creative direction lives there. Production architecture lives here.

Paid generation, new subscriptions, extra spend, production deployment, and automatic publishing stay unauthorized until separately approved.

After the January 6 independent review, also read [`CHECK-THIS-BEFORE-CINEMATIC-MORNING-CREATIVE-REVIEW.md`](CHECK-THIS-BEFORE-CINEMATIC-MORNING-CREATIVE-REVIEW.md). The ongoing cinematic production budget is locked at **$50 per month** (Founder December 26, 2026, 3:58 PM CT). Spend less whenever the same quality can be achieved economically. Billable generation remains **$0** until a named campaign is separately approved. The January 6 **$8** figure was a one-campaign experimental cap. The earlier **$10** figure is retired. January 2027 is the first full evaluation month. After a named campaign and its budget are approved, in-scope production steps do not need a second authorization. Publication still requires Founder approval.

Before any paid image or video generation, also read [`CHECK-THIS-BEFORE-PREMIUM-PAID-PRODUCTION.md`](CHECK-THIS-BEFORE-PREMIUM-PAID-PRODUCTION.md). Paid cinematic campaigns require **95 / 100**.

Before accepting cinematic shots or designing commercial sound, also read [`CHECK-THIS-BEFORE-JANUARY-6-CONTINUITY-AND-SOUND.md`](CHECK-THIS-BEFORE-JANUARY-6-CONTINUITY-AND-SOUND.md).

Before choosing a cinematic morning video model, also read [`CHECK-THIS-BEFORE-CINEMATIC-MODEL-SELECTION.md`](CHECK-THIS-BEFORE-CINEMATIC-MODEL-SELECTION.md). Grok Imagine Video 1.5 is not the exclusive model.

Before creating, locking, scheduling, or publishing content, also read [`CHECK-THIS-BEFORE-CREATING-LOCKING-OR-PUBLISHING.md`](CHECK-THIS-BEFORE-CREATING-LOCKING-OR-PUBLISHING.md). A creative lock is not publishing authorization.

Before designing, editing, or accepting a cinematic morning loop, also read [`CHECK-THIS-BEFORE-CINEMATIC-LOOP.md`](CHECK-THIS-BEFORE-CINEMATIC-LOOP.md). Playing a video repeatedly does not make it a cinematic loop. Design the ending when designing the beginning.

---

# SACRED GROUND
# CINEMATIC MORNING PRODUCTION ENGINE
## Architecture Development and Implementation Directive

I have reviewed your technical assessment of the existing morning production system.

The assessment confirms that the current morning machine was architected around static, date-keyed advertising flyers rather than cinematic social media production.

We are going to change that.

I do not want the limitations of the current flyer generation system to dictate the creative capabilities of Sacred Ground moving forward.

We are not attempting to make better flyers.

We are building a miniature automated digital advertising production studio specifically designed for Sacred Ground.

The existing scheduling, calendar synchronization, Founder approval requirements, publishing protections and established operational infrastructure should remain intact unless explicitly modified through an approved process.

However, the creative production architecture needs to evolve significantly.

You are authorized to begin developing the underlying infrastructure, local production tools, testing environment, creative intelligence system, rendering architecture and integration scaffolding described below.

This authorization does not include paid generation requests, new subscriptions, additional expenditures, production deployment or automatic publishing.

Do not stop after producing another architectural assessment.

Begin implementing the components that can be developed safely using existing resources without additional charges.

---

## 1. CREATE A NEW CINEMATIC MORNING ENGINE

Develop a new modular production architecture that operates independently from the limitations of the existing square flyer compositor.

The working name should be:

SACRED GROUND CINEMATIC MORNING ENGINE

The existing flyer engine should remain available for legacy campaigns, fallback production and previously approved assets.

Do not destroy or overwrite the existing system.

The new engine should support the following production stages:

1. Live business information retrieval.
2. Practitioner and service verification.
3. Creative concept development.
4. Creative memory retrieval.
5. Originality evaluation.
6. Creative scoring.
7. Storyboard development.
8. Shot sequencing.
9. First-frame image generation.
10. Additional keyframe generation.
11. Cinematic motion generation.
12. Video assembly.
13. Visual effects.
14. Motion graphics.
15. Kinetic typography.
16. Brand integration.
17. Sound design.
18. Multiple aspect ratio rendering.
19. Technical validation.
20. Founder review.
21. Founder approval.
22. Publishing eligibility.
23. Performance tracking.
24. Creative memory updates.

Each stage should be independently configurable and replaceable.

The engine should not depend permanently on any single image generation model, video generation model or external provider.

---

## 2. RESOLVE THE EXISTING VIDEO PRODUCTION LIMITATIONS

Your assessment identified that system FFmpeg is not available on PATH, but a bundled FFmpeg executable is available through imageio_ffmpeg.

Use the existing bundled executable as the first implementation approach.

Create a centralized video rendering utility that automatically discovers and validates available FFmpeg capabilities.

Do not require a system-wide FFmpeg installation if the existing bundled version can successfully perform the required operations.

Evaluate and test support for:

- Video encoding.
- H.264 MP4 export.
- Video scaling.
- High-quality resizing.
- Cropping.
- Frame extraction.
- Frame interpolation where available.
- Video concatenation.
- Layer compositing.
- Alpha channel overlays.
- Crossfades.
- Custom transitions.
- Audio mixing.
- Audio synchronization.
- Typography overlays.
- Frame rate normalization.
- Color conversion.
- Loop construction.
- Thumbnail extraction.
- Output resolution verification.

Use OpenCV, Pillow and other existing appropriate Python libraries where available.

MoviePy is not a requirement if the necessary functionality can be accomplished without it.

Do not install new dependencies globally without approval.

If an additional dependency is genuinely necessary, document why, its licensing, its installation scope and its alternatives.

Create reusable rendering and compositing functions rather than writing one-off scripts for each campaign.

---

## 3. CREATE A MULTI-FORMAT PRODUCTION SYSTEM

The existing 1080-square morning compositor cannot remain the primary production standard.

Build independent rendering profiles.

### PRIMARY CINEMATIC MASTER

Resolution: 1080 × 1920

Aspect ratio: 9:16

Format: MP4

Preferred frame rate: 30 fps

Purpose:

- Instagram Reels.
- Facebook Reels.
- Instagram Stories.
- Facebook Stories.
- Other vertical video placements.

### COMPLEMENTARY FEED VERSION

Resolution: 1080 × 1350

Aspect ratio: 4:5

Format: MP4 or approved still format depending on placement.

Purpose:

- Instagram feed.
- Facebook feed.
- Existing compatible feed publishing workflows.

### OPTIONAL SQUARE VERSION

Resolution: 1080 × 1080

Aspect ratio: 1:1

Purpose:

- Legacy compatibility.
- Specific approved placements.
- Existing square campaigns.
- Situations where an independently composed square version is genuinely appropriate.

Do not simply stretch a vertical video into a different format.

Do not blindly center-crop important visual information.

Create an intelligent composition system that considers:

- Subject positioning.
- Face positioning.
- Important visual events.
- Text boundaries.
- Logo positioning.
- Platform interface overlays.
- Mobile-safe areas.
- Reframing requirements.
- Independent typography layouts.

Generate separate typography and layout passes for each aspect ratio.

The 4:5 version should feel intentionally designed rather than like an inferior crop of the vertical master.

Preserve the existing Instagram feed-safe validation requirement.

Do not weaken an existing safety gate simply to allow an incompatible asset through.

Instead, route the correct asset to the correct placement.

---

## 4. MODERNIZE THE DATE-KEYED MORNING ASSET ARCHITECTURE

The existing config/morning_flyers.json structure does not adequately represent an entire cinematic campaign containing multiple related assets.

Design a backward-compatible campaign manifest architecture.

Each campaign date should be capable of referencing:

- Campaign identifier.
- Campaign date.
- Publication time.
- Campaign family.
- Campaign title.
- Practitioner information.
- Calendar source identifiers.
- Verified service information.
- Source imagery.
- Storyboard.
- Individual cinematic shots.
- Master video.
- Vertical video.
- Feed video.
- Optional square version.
- Static feed adaptation.
- Thumbnail.
- Caption.
- Headline.
- Audio source.
- Logo source.
- Typography configuration.
- Creative score.
- Production cost.
- Revision history.
- Approval status per asset and placement.
- Founder approval timestamp.
- Approved asset hashes.
- Publishing eligibility.
- Publishing history.

Preserve all existing approved date-keyed assets.

Ensure the system remains backward-compatible with existing campaigns.

Do not mark a campaign approved simply because it exists in the manifest.

Generated, rendered, validated, reviewed, approved and published must remain separate statuses.

Create a clear distinction between experimental assets and production-approved assets.

A modification to an approved asset or its schedule information must trigger the appropriate revalidation and reapproval process.

---

## 5. BUILD A MODULAR VIDEO GENERATION PROVIDER

Develop a video generation provider abstraction layer.

The immediate candidate for cinematic motion testing is Kling 3.0 Pro through the existing OpenRouter infrastructure.

Do not make paid generation requests at this stage.

Inspect current official provider documentation and verify:

- Current model identifier.
- Current model availability.
- Current price per second.
- Supported video durations.
- Supported aspect ratios.
- Supported output resolutions.
- First-frame support.
- Last-frame support.
- Image-to-video support.
- Text-to-video support.
- Reference image requirements.
- Data URI requirements.
- Maximum input image size.
- Audio capabilities.
- Camera controls.
- Job submission methods.
- Job polling requirements.
- Failed generation billing policies.
- Timeout and retry behavior.
- Commercial usage terms.

Implement the integration scaffold using the actual documented API.

Use mocked responses and local fixture assets for initial development.

Account for the existing OpenRouter HTTP 403 issue with shopsacredground.com URLs.

Where supported, retrieve authorized local source images and encode them as valid data URIs before submission.

Validate all source media before making a request.

Do not expose existing API credentials.

Do not automatically retry billable jobs.

Do not allow an uncapped image or video API key to create unlimited generation activity.

Build explicit spending controls into the application independently of provider-level limits.

The provider abstraction should allow alternative image and video generation services to be added later without rewriting the production engine.

---

## 6. DO NOT ATTEMPT TO GENERATE AN ENTIRE COMMERCIAL IN ONE PASS

This is a fundamental change in production philosophy.

We are not asking a video model to independently create an entire Sacred Ground commercial, complete with multiple transformations, perfect typography, branding, accurate business information and sound design.

That is not a reliable production method.

Instead, build a shot-based production pipeline.

Each commercial should be divisible into individually controlled cinematic shots.

For example:

SHOT 01 — Opening visual hook.

SHOT 02 — Unexpected transformation.

SHOT 03 — Visual payoff.

SHOT 04 — Practitioner reveal and motion typography.

SHOT 05 — Loop transition.

Each shot should have its own:

- Shot identifier.
- Duration.
- Opening frame.
- Closing frame.
- Visual description.
- Motion description.
- Camera direction.
- Subject movement.
- Environment movement.
- Lighting reference.
- Continuity requirements.
- Negative prompt where supported.
- Generation provider.
- Generation settings.
- Source resolution.
- Output resolution.
- Approval status.
- Generation cost.

Individual shots must be replaceable without regenerating the entire commercial.

If the opening shot is excellent and the second shot fails, preserve the opening shot.

If the animation is excellent but the typography needs changing, rerender the typography rather than regenerating paid cinematic footage.

If the practitioner schedule changes, update the controlled information layers without unnecessarily recreating the visual experience.

Cache approved source assets locally according to applicable usage rights.

Build the system for efficient reuse, revision and cost management.

---

## 7. BUILD AN INDEPENDENT KINETIC TYPOGRAPHY ENGINE

Do not rely on image or video generation models to produce business-critical typography.

All practitioner names, dates, appointment times, services, headlines, websites, phone numbers and branding information should be rendered independently.

Develop a reusable motion typography system capable of:

- Controlled text positioning.
- Precise font selection.
- Font size calculations.
- Letter spacing.
- Line spacing.
- Automatic text fitting.
- Mobile readability validation.
- Timed text appearance.
- Timed text disappearance.
- Animated opacity.
- Animated masks.
- Directional text reveals.
- Light-based text reveals.
- Kinetic typography.
- Text tracking.
- Character-by-character animation.
- Subtle dimensional text effects.
- Typography interacting with visual elements.
- Elegant title sequences.
- Independent end cards.
- Transparent text overlays.
- Multiple practitioner layouts.
- Format-specific text layouts.

Use the existing approved Sacred Ground typography, including Helvetica Neue Bold where available and properly licensed.

Use approved existing logo assets.

Do not regenerate the Sacred Ground logo.

Do not introduce permanent beige footer strips.

Do not automatically put all information inside a rectangular advertising box.

Create sophisticated typography treatments that work with the visual concept.

The typography should feel like part of a professionally produced cinematic advertisement.

Build a preview system for reviewing text placement at mobile display size.

---

## 8. BUILD A VISUAL EFFECTS AND COMPOSITING LIBRARY

Not every extraordinary movement requires a new paid AI generation.

Build a reusable local library of controllable motion effects where technically feasible.

Investigate and implement appropriate effects such as:

- Dimensional card movement.
- Tarot card flipping.
- Perspective transformations.
- Transparent overlays.
- Light refraction.
- Liquid distortion.
- Animated masks.
- Energy waves.
- Ripple effects.
- Moving reflections.
- Controlled particle effects.
- Portal transitions.
- Atmospheric lighting.
- Screen-breaking illusions.
- Object movement across simulated social media boundaries.
- Animated shadows.
- Depth-based parallax.
- Layer separation.
- Foreground and background movement.
- Reverse motion.
- Time manipulation.
- Seamless transitions.
- Light-based transitions.
- Match cuts.
- Camera push-through effects.
- Moving typography.

These techniques should supplement genuinely cinematic imagery.

Do not use them as excuses to lower the creative standard.

A simple zoom, pan or floating particle overlay on an ordinary image is not sufficient.

Classify each proposed creative effect as:

A. Achievable through local compositing.

B. Requires AI-generated motion.

C. Requires a combination of AI-generated motion and local compositing.

D. Requires capabilities not currently available.

This classification should inform production cost estimates before generation.

---

## 9. BUILD A CREATIVE MEMORY DATABASE

Implement a persistent creative intelligence store.

Evaluate whether SQLite or an existing project database is the most appropriate architecture.

The creative memory system should retain the following information:

- Concept identifier.
- Campaign date.
- Campaign family.
- Creative category.
- Associated practitioner.
- Associated service.
- Primary subject.
- Main environment.
- Visual mechanism.
- Transformation type.
- Opening hook.
- Visual payoff.
- Camera technique.
- Color palette.
- Humor style.
- Emotional direction.
- Headline.
- Supporting copy.
- Generation prompts.
- Production method.
- Source assets.
- Approval status.
- Rejection status.
- Rejection reason.
- Revision history.
- Creative score.
- Performance information where available.

The system must recognize repetitive ideas even when the title changes.

For example, renaming a rejected Lost and Found concept as The Cosmic Retrieval Department does not make it a new creative concept if the underlying imagery is still an ordinary counter with decorative objects.

Track both semantic similarities and visual mechanisms.

Begin with deterministic category matching and similarity checks using available local resources.

Evaluate more sophisticated semantic matching if it can be implemented securely and economically.

Do not introduce additional paid embedding calls without approval.

Rejected concepts should remain visible in the creative history but should not be recycled automatically.

The creative engine should remember why I rejected something.

---

## 10. IMPLEMENT THE CREATIVE QUALITY SCORE

Create the previously requested 100-point creative evaluation system.

Evaluate each concept using ten categories, each carrying a maximum of ten points:

1. Originality.
2. Scroll-stopping potential.
3. Visual sophistication.
4. Motion potential.
5. Emotional or humorous impact.
6. Sacred Ground brand relevance.
7. Practitioner and service relevance.
8. Shareability.
9. Replay potential.
10. Readability and communication.

The initial target remains 85 out of 100.

Require a short written justification for each score.

Do not simply assign every concept a passing score.

Do not allow technical completion to substitute for creative quality.

A concept that is technically easy to produce but visually boring should fail.

A concept that is creatively exceptional but technically difficult should be identified for further development and cost evaluation.

Keep creative scoring separate from technical rendering validation.

Keep creative scoring separate from Founder approval.

An 85-point score is an internal creative screening mechanism, not authorization to publish and not a guarantee of audience engagement.

---

## 11. BUILD A SOUND DESIGN LAYER

Create an independent audio pipeline capable of supporting:

- Sound effects.
- Background atmosphere.
- Cinematic impacts.
- Crystal resonance.
- Glass movement.
- Liquid sounds.
- Dimensional transitions.
- Low-frequency effects.
- Card movement.
- Notification-inspired sounds.
- Environmental audio.
- Comedic sound effects.
- Licensed music.
- Original audio.
- Voiceovers when explicitly requested.
- Silence.

Support:

- Audio trimming.
- Audio layering.
- Volume normalization.
- Fade-in and fade-out.
- Audio synchronization.
- Audio ducking.
- Looping.
- Audio-free rendering.

Create an audio asset registry that records:

- File source.
- Creator.
- License.
- Commercial usage permissions.
- Attribution requirements.
- Platform restrictions.
- Approval status.

Do not download or use copyrighted music without proper permission.

The lack of an approved sound library must not prevent development of the visual production engine.

Create silent proof-of-concept renders until appropriate audio is available.

---

## 12. RESOLUTION AND VIDEO QUALITY MANAGEMENT

The existing image generator returned a 1024 × 1024 result when a vertical image was requested and subsequently returned a 768 × 1376 image.

The engine must inspect actual returned media rather than trusting requested generation parameters.

Validate:

- Actual width.
- Actual height.
- Actual aspect ratio.
- Image sharpness.
- Image integrity.
- Subject positioning.
- Compression artifacts.
- Available crop margins.
- Video frame rate.
- Actual duration.
- Codec compatibility.
- Output readability.

For Kling or any other provider delivering 720p source material, evaluate the quality of a properly processed 1080 × 1920 final render.

Distinguish between:

- Native resolution.
- Upscaled resolution.
- Final exported resolution.

Do not represent upscaled footage as native 1080p footage.

Investigate high-quality resizing and enhancement techniques using available resources.

If a source image cannot support professional-quality output, flag it for replacement instead of silently enlarging it and declaring it acceptable.

The final production files must meet the required delivery specifications.

The creative quality must also survive full-screen inspection.

---

## 13. COST MANAGEMENT AND FINANCIAL PROTECTION

The current image API key is reportedly uncapped.

That should not translate into unlimited production spending.

Implement application-level spending controls.

Support configurable limits for:

- Maximum cost per image.
- Maximum cost per video generation.
- Maximum cost per individual shot.
- Maximum cost per campaign.
- Maximum daily expenditure.
- Maximum monthly expenditure.
- Maximum generation attempts.
- Maximum regeneration attempts.
- Maximum concurrent billable jobs.

Track estimated and actual provider costs when available.

Before submitting a billable request, display:

- Campaign name.
- Specific shot.
- Provider.
- Model.
- Requested duration.
- Requested resolution.
- Estimated cost.
- Current campaign expenditure.
- Remaining authorized budget.

The previous Kling estimate of approximately $0.11 per second must be treated as unverified until current pricing is confirmed.

Prepare cost comparisons for:

- One generation per morning.
- Two generations per morning.
- Three generations per morning.
- Four generations per morning.
- Hybrid local animation and AI production.
- A combination of premium cinematic mornings and lower-cost locally animated mornings.

Provide realistic monthly estimates that include failed attempts, revisions, still creation, upscaling and audio where applicable.

The initial billable generation authorization is zero dollars.

Do not interpret this development directive as permission to spend money.

TopView remains reserved exclusively for Galactic Explorers unless separately authorized for a specifically named project.

---

# 14. FIRST CINEMATIC PROOF OF CONCEPT

## JANUARY 6 — TINA

## YOUR FUTURE JUST BLINKED

This should be the first complete test of the new production architecture.

Do not attempt to force every creative event into a single video generation.

Use a multi-shot approach.

### SHOT A — THE AWAKENING

Proposed duration: 2–3 seconds.

Extreme macro close-up of a woman's closed eye.

Highly realistic eyelashes, natural skin texture and sophisticated cinematic lighting.

Ancient golden runes appear beneath the translucent surface of the skin.

They should not look like stickers, face paint, projected graphics or decorative gold lettering sitting on top of the face.

The skin should appear subtly illuminated from within.

The runes should move slowly toward the eyelid.

The opening frame must already be visually extraordinary.

### SHOT B — THE UNIVERSE WITHIN

Proposed duration: 2–3 seconds.

The eye opens.

The iris reveals an extraordinary rotating universe surrounded by illuminated ancient runes.

The pupil contains dimensional depth.

Small celestial formations appear to move inside the eye.

The camera approaches the pupil.

The visual treatment should be sophisticated, beautiful and mesmerizing rather than frightening.

### SHOT C — THE TAROT REVEAL

Proposed duration: 2–3 seconds.

The camera enters the pupil.

Three beautifully rendered tarot cards emerge from the darkness.

They move toward the viewer in dimensional space.

One turns over.

The illustrated subject inside the card begins moving.

If the complete animated character movement is unreliable, separate the card movement and living illustration into independently controllable layers or shots.

Avoid unnecessary paid generation when a high-quality local perspective animation would produce a better result.

### SHOT D — THE ENERGY TRANSITION

Proposed duration: 1–2 seconds.

The illustrated figure releases a wave of radiant energy.

The light expands across the frame and becomes the transition into the title sequence.

### SHOT E — KINETIC TYPOGRAPHY AND PRACTITIONER REVEAL

Proposed duration: approximately 3 seconds, adjusted as necessary for readability.

YOUR FUTURE JUST BLINKED.

Tina

Tarot · Runes · Reiki

Today 12–5

Sacred Ground

Verify the practitioner information against the live calendar before final rendering.

Render all typography independently.

Use sophisticated motion typography and approved brand assets.

The final light should contract into the original eye where possible, producing a seamless loop.

The proposed total duration can be extended beyond 12 seconds if required to preserve professional pacing and readability.

The creative quality is more important than forcing an arbitrary duration.

### INITIAL PRODUCTION REQUIREMENTS

Before spending money:

- Inspect the existing January 6 source image.
- Determine whether it is suitable for the opening shot.
- Identify visible deficiencies.
- Prepare the complete storyboard.
- Prepare individual generation prompts.
- Prepare the shot manifest.
- Prepare the continuity references.
- Prepare the typography animation.
- Create the local compositing structure.
- Create an experimental, non-publishable animatic using existing authorized assets.
- Identify which shots can be completed locally.
- Identify which shots require paid AI video generation.
- Provide the estimated cost for completing the full commercial.

The animatic is a timing and architectural preview.

It is not a substitute for the completed cinematic experience.

Do not label an animatic as a finished commercial.

---

# 15. JANUARY CALENDAR AND EXISTING CONTENT

JANUARY 1

Preserve the existing approved 1440 × 1440 fireworks MP4.

Do not automatically replace it simply because it does not meet the new cinematic standard.

JANUARY 2 AND JANUARY 3

Preserve the existing creative assets and previous creative decisions.

Locate the original assets, determine their actual approval status and identify why the date-keyed configuration does not contain corresponding entries.

Do not manufacture approval.

If the original assets are approved, prepare a proposed configuration repair for review.

If approval cannot be verified, surface that discrepancy immediately.

JANUARY 4

Morning campaign remains Lita only.

Develop a sophisticated Reiki-specific cinematic concept.

Moon Alchemy Masterclass, TEC 34805, remains a separate calendar and promotional matter.

Do not remove or unpublish it.

Preserve its existing placement on the 5 PM specials flyer unless separately instructed.

JANUARY 5

Develop the morning creative around the verified practitioner schedule.

Preserve Free Community Meditation as a separate Tuesday promotional post.

Do not absorb meditation into the morning campaign.

JANUARY 6

Use Your Future Just Blinked as the primary cinematic development proof of concept.

JANUARY 7

Preserve Renee's Reiki event, TEC 35462, currently listed from 5–8.

Do not remove Renee from the calendar.

Prepare two proposed promotional treatments for Founder review:

Option A: A morning campaign with all relevant practitioners, including Renee, using an elegantly sequenced practitioner reveal.

Option B: A morning campaign with the daytime practitioners and a separate dedicated promotional treatment for Renee's evening Reiki offering.

Do not finalize either placement until approved.

Do not allow this unresolved placement decision to prevent development of the underlying production architecture.

---

# 16. IMPLEMENT A MORNING CAMPAIGN READINESS DASHBOARD

Create a clear readiness report that can show the next 7, 14 and 30 days of morning campaigns.

For each date, display:

- Calendar verified.
- Practitioner information verified.
- Concept created.
- Creative score.
- Storyboard completed.
- Source imagery available.
- Motion generated.
- Typography completed.
- Audio status.
- Vertical version rendered.
- Feed version rendered.
- Technical validation passed.
- Founder review pending.
- Founder approved.
- Publishing eligible.
- Publishing blocked.
- Blocking reason.
- Estimated outstanding production cost.

Highlight upcoming dates that do not have approved assets.

Do not wait until 9 AM on the scheduled publication date to discover missing content.

Create an advance readiness check that identifies missing assets and approval requirements while there is still sufficient time to correct them.

Preserve the existing fail-closed 9 AM auto-publishing behavior.

No experimental, incomplete or unapproved asset should be published.

---

# 17. DEVELOPMENT PHASES

### PHASE ONE — BEGIN IMMEDIATELY

Develop the infrastructure that requires no additional paid generation:

- Cinematic Morning Engine.
- FFmpeg discovery and validation.
- Video rendering utilities.
- Multiple aspect ratio profiles.
- Campaign manifests.
- Asset registry.
- Creative memory database.
- Creative scoring database.
- Shot-based production architecture.
- Kinetic typography engine.
- Local compositing utilities.
- Audio registry.
- Cost-control architecture.
- Technical validation.
- Campaign readiness reporting.
- Automated tests.
- Mock generation providers.
- January 6 experimental animatic.

### PHASE TWO — PROVIDER PREPARATION

- Verify current provider capabilities.
- Verify current Kling pricing.
- Prepare provider integration.
- Prepare first-frame and last-frame support.
- Prepare data URI submission.
- Prepare job tracking.
- Prepare cost authorization controls.
- Test using mocked responses.
- Produce a complete proposed generation budget.

### PHASE THREE — FOUNDER-AUTHORIZED CINEMATIC TEST

Only after explicit spending approval:

- Generate specifically authorized cinematic footage.
- Review each generated shot.
- Preserve successful shots.
- Assemble approved footage.
- Apply animated typography.
- Apply visual effects.
- Apply authorized audio if available.
- Produce the vertical and feed versions.
- Conduct technical validation.
- Present the complete commercial for Founder review.

### PHASE FOUR — CONTROLLED INTEGRATION

Only after successful testing and additional approval:

- Integrate approved campaign manifests with the existing morning scheduling system.
- Verify platform-specific asset routing.
- Test approval protections.
- Test missing asset behavior.
- Test rejected campaign behavior.
- Test date changes.
- Test calendar discrepancies.
- Test existing legacy compatibility.
- Confirm rollback capability.

Do not deploy the new production workflow automatically.

---

# 18. REPORTING REQUIREMENTS

I do not need another lengthy explanation of why the current machine cannot achieve these results.

You have identified the limitations.

Now begin resolving them.

At each development checkpoint, tell me:

- What you actually built.
- What files you created or modified.
- What functionality is now working.
- What has been tested.
- What test results were obtained.
- What remains incomplete.
- What is blocked.
- What genuinely requires my decision.
- What requires additional spending.
- What I can visually review.

Clearly distinguish between:

- Proposed functionality.
- Implemented functionality.
- Tested functionality.
- Production-ready functionality.
- Founder-approved functionality.

Where possible, provide accessible previews rather than requiring me to interpret technical reports.

Do not repeatedly ask for permission to perform non-billable, isolated development work already authorized in this directive.

Do not assume permission for expenditures, production deployment or publication.

---

# 19. FINAL PRODUCTION PHILOSOPHY

We are building a system that should eventually function like a small professional advertising production studio.

The creative director develops the concept.

The storyboard establishes the visual narrative.

The image engine creates the source photography.

The cinematic engine generates extraordinary movement.

The visual effects engine creates impossible events.

The editor assembles the individual shots.

The typography engine communicates the business information.

The sound designer enhances the experience.

The quality-control system evaluates the finished campaign.

The Founder makes the final creative decision.

The publishing system distributes the approved content.

Each of these responsibilities should be reflected in the architecture.

We are no longer accepting the limitations of the previous square flyer compositor as the limitations of our creative imagination.

The existing system was built to make advertisements.

The new system is being built to make people want to watch them.

Build the infrastructure once.

Make it reusable.

Make it intelligent.

Make it financially controllable.

Make it capable of evolving as new image and video technologies become available.

And above all, make it capable of creating something extraordinary.

Begin Phase One now.
