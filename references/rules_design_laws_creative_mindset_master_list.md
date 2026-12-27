# Rules, Design Laws & Creative Mindset Master List

A deduplicated reference manual of agent guardrails, UI/UX design laws, performance patterns, polish tips, motion/effect catalogs, creative mindset frameworks, and SyllaCette SP production rules.

---

## 1. Agent Discipline, Guardrails & Process Toolkits

* **[`itsthecsguy/ratchet`](https://github.com/itsthecsguy/ratchet)** (`Ratchet`) — Rust CLI compiling Markdown guidance files into enforced `.ratchet/checks.yaml` rules synced with Claude Code hooks.
* **[`anthropics/claude-plugins-official` — `hookify`](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/hookify/commands/help.md)** (`Hookify`) — Converts recurring corrections into `.claude/hookify.*.local.md` regex hooks that warn or block unwanted agent actions.
* **[`wizzogmb/gitos`](https://github.com/wizzogmb/gitos)** — Discipline layer for coding workflows.
* **[`github/spec-kit`](https://github.com/github/spec-kit)** — Toolkit for Spec-Driven Development (SDD) and structured vibe-coding workflows.
* **[`mankidev/antialgorithm`](https://github.com/mankidev/antialgorithm)** (`Anti-Algorithm`) — Ruleset and Claude skill steering creative outputs away from repetitive, average design clichés.
* **[`horizonx-so/ai-ui-context-contract`](https://github.com/horizonx-so/ai-ui-context-contract)** — 24-point checklist for teams building UIs with Figma, React, Tailwind, and AI coding agents (tokens, component contracts, states, responsiveness, a11y).

### Active Agent Engineering, Scope & Repo Hygiene Rules
* **Action-First & ADHD-Friendly Clarity ([`ayghri/i-have-adhd`](https://github.com/ayghri/i-have-adhd)):** Lead with the direct answer or next action in lines 1–2; number multi-step plans; surface `Done / Blocked / Next` visibly.
* **Token & Output Efficiency ([`JuliusBrussee/caveman`](https://github.com/JuliusBrussee/caveman)):** Strip filler, prompt restatements, and redundant summaries; prefer targeted line-range reads and report only verified facts with clickable file links.
* **Anti-Overengineering Ladder ([`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail)):** Resolve at the earliest level: `(1) Delete/simplify → (2) Native platform/stdlib → (3) Reuse existing repo code → (4) Minimal targeted patch (YAGNI) → (5) New abstraction only at 3+ reuses or safety need`.
* **Evidence First:** Never guess file contents, APIs, or runtime outcomes — verify first or mark explicitly `UNVERIFIED`.
* **Public Engine vs. Private Study Material Isolation:** Keep public GitHub repositories strictly clean and subject-agnostic; gitignore personal course files, recordings, transcripts, reference media, generated HTML previews, and `.env` API keys.
* **Strict Exam-Scope Whitelisting:** When ingesting broad lecture sets, enforce an explicit chapter/page whitelist and discard outdated academic-year documents so zero out-of-scope content leaks into study modules.

---

## 2. 10 UI/UX Performance Patterns

| Pattern | Operational Mechanism | Primary UX Advantage |
|---|---|---|
| **Skeletons** | Low-fidelity wireframe blocks matching structural dimensions rendered during asset resolution. | Mitigates visual jarring, prevents sudden layout shifts (CLS), and maintains layout stability. |
| **Optimistic UI** | State mutates immediately in the client interface prior to receiving network acknowledgment. | Eliminates perceived latency; operations feel instantaneous with rollback on server exception. |
| **Cache First** | Resolves view data instantly from local cache while executing background revalidation. | Guarantees instant sub-second rendering for subsequent sessions via stale-while-revalidate pipelines. |
| **Blur Placeholders** | Displays an ultra-low-resolution base64 data preview styled with a CSS Gaussian blur. | Eliminates harsh white blocks while high-resolution media streams into the viewport. |
| **Debounce** | Delays event processing until a specified interval of idle time elapses after the final trigger. | Prevents frame dropping, API over-fetching, and main-thread exhaustion on continuous inputs. |
| **Virtual Lists** | Mounts only elements intersecting or adjacent to the visible viewport boundaries. | Bounds DOM node overhead to a fixed size, keeping memory footprints light regardless of dataset depth. |
| **Modern Images** | Encodes raster assets in WebP or AVIF containers with `srcset` source queries. | Delivers higher compression density and reduced byte weights without fidelity loss. |
| **Prefetch** | Anticipates navigation intent via hover, intersection, or probability pipelines to prime assets. | Delivers perceived zero-millisecond page transitions across critical conversion pathways. |
| **Preload Fonts** | Requests vital typography via `<link rel="preload">` in the document head. | Eliminates Flash of Invisible Text (FOIT) and Flash of Unstyled Text (FOUT). |
| **Pointerdown** | Binds primary action triggers to `pointerdown` instead of standard `click` events. | Truncates interaction latency by ~100 ms by eliminating the mechanical tap-and-release wait period. |

---

## 3. 20 Design Laws to Give Claude

| Principle | Theoretical Definition | Practical Implementation Guidance |
|---|---|---|
| **Aesthetic-Usability Effect** | Users perceive visually polished designs as more usable and forgiving of minor hitches. | Invest in high-precision layout hierarchy and typography to foster trust and fault tolerance. |
| **Law of Proximity** | Objects positioned near each other are perceived as belonging to the same functional group. | Use tighter spacing within related clusters than between distinct modules. |
| **Von Restorff Effect** | When multiple similar items are present, the one differing visually is remembered most. | Apply visual isolation and contrasting accents strictly to primary conversion targets. |
| **Zeigarnik Effect** | Incomplete tasks occupy active working memory longer than completed operations. | Expose progress trackers, step counters, and saved drafts to encourage completion. |
| **Tesler's Law** | Every system contains an irreducible baseline complexity that cannot be eliminated. | Absorb complex parsing internally instead of offloading edge cases to the end-user. |
| **Law of Prägnanz** | Human perception simplifies ambiguous, complex imagery into the simplest valid form. | Build layouts using clean geometric silhouettes and clear visual planes. |
| **Serial Position Effect** | Retention and recall peak on the first (Primacy) and final (Recency) items in a sequence. | Place paramount actions and critical navigational destinations at the extremes of menus. |
| **Progressive Disclosure** | Sequencing information across multi-stage steps avoids overwhelming working memory. | Show only baseline required inputs upfront; expose advanced configuration contexts conditionally. |
| **Law of Common Region** | Elements framed within a distinct boundary are perceived as unified. | Use containers, cards, and subtle background tints to partition discrete functional blocks. |
| **Goal-Gradient Effect** | Effort and velocity accelerate as users perceive themselves nearing a target destination. | Provide immediate visual advancement on multi-step forms (e.g., initialize at 20% complete). |
| **Law of Similarity** | Elements sharing visual attributes are interpreted as sharing functional properties. | Maintain uniform styles for interactive controls; reserve specific shapes for discrete roles. |
| **Recognition Over Recall** | Recognizing choices in view requires less mental effort than retrieving them from memory. | Surface contextual search suggestions, breadcrumbs, and explicit visual prompts. |
| **Pareto Principle** | Roughly 80% of system utility and usage derives from 20% of its feature surface. | Optimize the top usage pathways relentlessly before expanding peripheral edge features. |
| **Occam's Razor** | When multiple designs achieve parity in utility, choose the one with fewer assumptions. | Strip away decorative styling, nested wrappers, and redundant steps. |
| **Parkinson's Law** | Task execution expands to consume all allocated time or perceived operational space. | Provide guided workflows, sensible input defaults, and time-saving presets. |
| **Uniform Connectedness** | Elements connected by continuous visual links are grouped stronger than by proximity alone. | Connect sequential steps or node graphs with explicit visual vectors and rail lines. |
| **Paradox of the Active User** | Users prioritize completing immediate tasks over learning tool efficiencies. | Make value clear from first use; avoid forced multi-step introductory tutorials. |
| **Cognitive Load** | Excessive mental overhead degrades processing speed and increases operational error. | Group complex information into bite-sized chunks and minimize decision points. |
| **Default Effect** | Users disproportionately accept default parameters rather than configuring choices. | Establish robust, production-ready, and privacy-preserving default settings. |
| **Peak-End Rule** | Experiences are judged predominantly by their most intense point and final moment. | Elevate critical milestones and invest heavily in rewarding completion moments. |

---

## 4. 20 Design Terms You Should Know

| Concept | Technical Definition | Engineering & Design Context |
|---|---|---|
| **Kerning** | The precise calibration of horizontal whitespace between two specific letterforms. | Applied to display-scale headers to eliminate awkward gaps (e.g., "AV" or "To"). |
| **Optical Centre** | The perceived visual center of an element, lying slightly above its geometric center. | Essential for vertically balancing icons inside circular buttons and floating modals. |
| **Tabular Numbers** | Numeric glyph sets engineered with uniform, monospaced bounding box widths. | Prevents horizontal jitter and alignment errors in financial tables and real-time counters. |
| **Layout Shift** | The unexpected movement of rendered page elements caused by late-loading assets. | Core Web Vital (CLS) metric optimized by assigning explicit width and height dimensions. |
| **Tracking** | The uniform adjustment of letter spacing across an entire string of type. | Widened on uppercase labels and reduced slightly on large headline text. |
| **Optimistic Update** | Committing UI state changes immediately assuming the network call will succeed. | Key to perceived responsiveness in rich web applications (e.g., instant like buttons). |
| **x-height** | The height of standard lowercase characters (like 'x') excluding ascenders or descenders. | Dictates perceived size and legibility of a typeface at body and micro scales. |
| **Touch Target** | The interactive bounds dedicated to capturing user pointer and tap input. | Must measure at least 44×44 pt or 48×48 px to maintain accessible tap boundaries. |
| **Leading** | The vertical spacing between successive baselines of continuous text. | Needs generous proportions (1.4–1.6× font size) in body copy to preserve tracking flow. |
| **Origin-Aware Animation** | Motion choreography originating directly from the user's initiating trigger point. | Preserves spatial context when expanding modals, cards, or floating context sheets. |
| **OKLCH** | A perceptual color space delivering uniform lightness scaling across hues. | Prevents muddy midtones and desaturated values when interpolating dynamic CSS palettes. |
| **Widow** | A lonely terminal word or very short line isolated at the bottom of a text column. | Mitigated using typography wrappers, manual line breaks, or CSS `text-wrap: pretty`. |
| **Safe Area** | Viewport margins guaranteed to remain unobstructed by hardware or system chrome. | Managed via CSS environment variables `env(safe-area-inset-*)` on mobile screens. |
| **Stagger** | Introducing progressive millisecond delays between sibling element animations. | Guides the eye naturally across grouped lists and grids, avoiding uniform flashes. |
| **Line Length** | The total horizontal character count contained within an uninterrupted line of type. | Maintained between 45 to 75 characters per line (optimal ~65) to maximize legibility. |
| **Affordance** | Visual properties of an interface element that communicate how it can be used. | Drop shadows, raised edges, and hover states indicating an item is clickable. |
| **Combobox** | A composite control pairing a single-line text input with a dynamic drop-down overlay. | Accommodates open filtering and direct selection within dense datasets. |
| **Interruptible Animation** | Motion sequences that smoothly adapt when new user inputs occur mid-transition. | Eliminates animation lag by recalculating physics vectors in real time. |
| **Progressive Disclosure** | Staging complex workflows across layered, contextual disclosure panels. | Keeps primary screens focused while preserving access to granular configurations. |
| **Shared Element Transition** | Animating common visual components smoothly between two distinct views. | Maintains mental models when navigating from gallery cards to detail pages. |

---

## 5. 20 Ways to Unslop AI Designs

* **Delete filler badges:** Remove decorative chips, superfluous "v1.0" pill markers, and extraneous metadata tags.
* **Drop redundant labels:** Eliminate obvious headings when placeholders and field contexts already explain them.
* **Unitalicize random words:** Strip arbitrary italic emphasis from headers; use typographic scale or layout position instead.
* **Mono only where needed:** Reserve monospaced typefaces exclusively for code blocks, tabular data, and hash strings.
* **Use a design system:** Align all spacing, type sizes, and colors to a disciplined geometric scale.
* **Show the actual product:** Replace generic abstract hero illustrations with high-fidelity, functional application UI screens.
* **Enlarge the main feature:** Size the primary element significantly larger than secondary modules.
* **Group with spacing:** Rely on relative whitespace distances to organize related content before reaching for border boxes.
* **Make headlines specific:** Replace vague filler text with concrete feature explanations.
* **Emphasize the CTA:** Ensure the primary action button clearly contrasts with surface backgrounds through color and weight.
* **Add an accent colour:** Ground interfaces in a neutral base with a single purposeful accent for key interactions.
* **Keep icons consistent:** Standardize icon sets to uniform stroke weights, corner styles, and bounding-box dimensions.
* **Remove embellishments:** Strip away floating decorative spheres, random blur blobs, and arbitrary geometric artifacts.
* **Inner radius = outer − padding:** Calculate nested border radii mathematically so curves stay concentric.
* **Improve text contrast:** Maintain accessible contrast ratios (at least 4.5:1 for body copy) across light and dark palettes.
* **Wrap headlines properly:** Prevent lonely hanging words via max-widths or CSS `text-wrap: balance`.
* **Align by eye, not pixels:** Nudge non-symmetrical icons and geometric forms manually to balance optical centers.
* **Use tabular nums:** Enable `font-variant-numeric: tabular-nums` across dynamic counters, tables, and numeric lists.
* **Add loading states:** Design explicit skeleton views, spinners, and disabled states for network-dependent components.
* **Animate useful feedback:** Direct animation toward micro-interactions and feedback rather than continuous ambient loops.

---

## 6. 17 Design Polish Tips to Give Claude (Before Publishing)

1. **Fewer alignment lines**
2. **Meta tags + preview image**
3. **24 fps or more**
4. **All shades the same hue**
5. **Buttons on one line**
6. **Eased gradients**
7. **Slashed zeros in code**
8. **Fade overlaps as a group**
9. **Highlights stick out**
10. **Use my design system**
11. **Keep the focus ring**
12. **Nothing scrolls sideways**
13. **No thin small text**
14. **Urgency in words**
15. **Full screens in `svh`**
16. **Tint shadows on color**
17. **Hang the quote marks**

---

## 7. UI / Motion Interactions, Effects, Backgrounds & Animation Styles

### UI / Motion Interactions & High-Craft Transitions (Deduplicated)
* **Core Micro-Interactions (Part 1 — Same Design, Same Layout):** Button press · Tab indicator · Number counter · Expanding cards · Magnetic buttons · Mouse spotlight · Icon morphing · Expanding buttons · Slide direction · Animated sorting · Drag and drop · Interruptible animations · Animated undo.
* **Core Micro-Interactions (Part 2 — Same Design, Only Motion Changes):** Theme switching · Progress indicators · Skeleton transition · Input feedback · Elastic overscroll · Swipe actions · Hold to confirm · Floating toolbar · Particle feedback · Multi-selection stacking · Empty-state transition.
* **High-Craft Transitions to Prompt Explicitly:** Dark mode wipe · Number odometer · Text decode · Drag lift · Avatar fan-out · Toast stack · Checkmark draw / Success check · Carousel depth · Delete collapse · 3D tilt · Number pop-in · Text state swaps · Confetti burst · Gooey plus reveal · Icon swap · Avatar group hover · Card stack hover · Error state shake · Input clear with dissolve · Text reveal · Shimmer text · Organic shimmer · Dropdown menu morph · Toast open/close · Like button · Learn more hover · Checkbox check.

### Website & Shader Effects Catalog (Deduplicated)
* **Interactive & 3D Page Effects:** Action spiral · Dynamic hand · Infinite gallery · Zero gravity · 3D environment · Dust hologram · Liquid cursor reveal (e.g., halftone reveal) · Particle assembly · Agentic build · 3D page flythrough · Object click momentum · Hyperspace tunnel · 3D product flip · Grain dissolve reveal · Colour flood transition · Brushstroke transition · Particle scatter · Blueprint reveal · Gravity page · Exploded view · Jelly scroll · Page road · Flavor spin · Photo tunnel · Spiral gallery · Letter portal · Curl noise · Hole shader · ASCII preloader · Canvas textures · God rays · Spotlight hover · Letter parallax · Domain warping.
* **8 Footers Worth Scrolling For:** Line and wash · Long exposure · Mega footer · Accent color · Pen and ink · Blue hour · Engraving · Film grain.

### 22 Backgrounds to Make Designs Less Flat
* **Felt Texture** · **Fluted Glass** · **Thermal Gradients** · **Water Ripples** · **Speckled Graphite** · **Single-Hue Landscapes** · **Blueprint Grids** · **Halftone** · **Grainy Gradients** · **Grass Texture** · **Dithered Images** · **Paper Texture** · **Contour Lines** · **Cloud Sky** · **Pixel Mosaics** · **Lens Distortion** · **Stippled Gradients** · **Square-Dot Grids** · **Blurred Photos** · **Iridescent Shapes** · **Impressionist Paintings** · **ASCII and Pixels**

### 10 Claude Animation Styles
* **Cinematic Realism:** Natural ease-in-out camera moves, realistic depth-of-field shifts, and subtle inertia.
* **Stained Glass:** Bold geometric outlines with color fills fading up like light through segmented panes.
* **Illuminated Manuscript:** Calligraphic line reveals with metallic-sheen wipes and botanical scroll flourishes.
* **Celtic Knotwork:** Continuous looping path reveals tracing interlocking knot patterns.
* **Tarot Card:** Edge-aligned vertical flips, card-dealing slides, and gilded border shimmers.
* **Chinese Ink:** Calligraphic brush reveals with variable stroke weights and watercolor edges.
* **Shadow Theatre:** Articulated silhouette profiles rotating along hinged pivot points with paper backlighting.
* **Low-Poly:** Snapping polygon folds, faceted plane assemblies, and isometric transitions.
* **Medieval Tapestry:** Cross-hatch fabric reveals with horizontal weave transitions and stitching paths.
* **Storybook Watercolour:** Soft pigment bleeds, wet-edge spreads, and hand-drawn line fades.

---

## 8. Creative Mindset & Motion References

### Aesthetic Mashup Framework
* **Core principle:** Take the **shape** from one aesthetic and the **material** from another.
* **Examples:**
  * **Botanical print + Holographic foil** (*Named for the rainbow*)
  * **NASA photos + Liquid chrome** (*REFLECTED*)
  * **Medieval paintings + Gold leaf** (*Aureola*)
  * **Japanese ink paintings + Frosted glass** (*Pine Trees*)

### 4 Gradient Palettes to Steal
* **Warm Berry:** Butter (`#F7D578`) + Raspberry (`#CF385D`) + Eggplant (`#3E1C4F`)
* **Noctilucent:** Aqua (`#BCEAEF`) + Ultramarine (`#2E4AD1`) + Black (`#040816`)
* **Light Needs Shadow:** Lime (`#CFF567`) + Fuchsia (`#D72F92`) + Forest green (`#043E2E`)
* **Sea Sparkle:** Ice blue (`#C9FAFB`) + Violet (`#703DC6`) + Midnight (`#26112B`)

### After Effects & Editorial Motion Recipes
* **Orbital Glowing Glass Sphere Stack:** `Stroke` → `+Rays` → `+Radial scale wipe` → `+Deep glow` → `+Contrast` → `+Another rays` → `+Film look`
* **C++ Pre-Viz to AI Video Pipeline:** `01 Shot List` (lens, motion, timing/frame count) → `02 C++ Motion Guide Renderer` ([`cth9191/cpp-motion-guide`](https://github.com/cth9191/cpp-motion-guide)) → `03 Character & Environment References` → `04 Prompt + References + C++ Video` → `05 Upscale`
* **Visual Storytelling Reference:** Communicating transformation through hand-drawn/kinetic motion tests (*"how do you communicate that you're going through a change?"*).

### Design & Motion Reference Websites
* **[Refero Styles](https://styles.refero.design)** · **[Cosmos](https://cosmos.so)** · **[60fps](https://60fps.design)** · **[Mobbin](https://mobbin.com)** · **[Awwwards](https://www.awwwards.com)** — UI, interaction, and aesthetic reference libraries.
* **[shapes.gallery](https://shapes.gallery)** — 100+ copy-ready minimal SVG shapes for motion and UI design.
* **[Brand Archive](https://brandarchive.xyz)** — Logos, art direction, motion inspirations, and full brand packages.
* **[Ordinary Folk — Play](https://www.ordinaryfolk.co/play)** — Free After Effects & Cavalry project files, rigs, and motion studies.
* **[Resource Boy](https://resourceboy.com)** — Free high-res textures, hand-drawn arrows, cardboard, tape, paper, and glitch/grunge overlays for Vox-style animations.
* **[Quick Chromatic Aberration 3](https://plugineverything.gumroad.com/l/qca3)** — Free After Effects plugin for clean RGB split / chromatic aberration.
* **[BBC Sound Effects Archive](https://sound-effects.bbcrewind.co.uk)** — 33,000+ environmental and foley sound effects.
* **[Liquid Glass Docs](https://liquidglass.onemorethink.dev/docs)** — Liquid glass visual effect documentation.

---

## 9. Visual Explainer & Documentary Motion Rules (SyllaCette SP)

| Rule | Operational Mechanism | Why We Enforce It |
|---|---|---|
| **Mental Folder Structure First** | Map the full chapter into a strict Single-Source-of-Truth concept tree *before* scripting; slice videos strictly at natural tree boundaries (never arbitrary 2–3 min timers). | Prevents re-explaining parent concepts 5–10× across fragmented micro-videos; video length follows the knowledge tree naturally. |
| **0% → 100% Zero-Prior-Knowledge Teaching** | Explain concrete real-world reality *(what it is, who acts, why it exists, what breaks)* **before** introducing technical jargon or statutory articles. | Ensures first-time learners understand mechanisms intuitively instead of staring at a recap meant for experts. |
| **Anti-PowerPoint Density Ceiling** | Hard ceiling of **≤ 15–20 visible words** on screen at any instant (audit warns > 26); zero bullet-list slide templates. | Forces narration to carry verbal explanation while the screen enacts the visual mechanism. |
| **One Continuous Spatial World** | Transition concept → subconcept physically via camera zoom/pan (`camTo`), Bezier flight (`flyAlong`), or SVG shape morphing (`Flubber`) + hand-drawn ink (`Rough.js`). | Builds a lasting spatial mental map instead of disconnected slide decks. |
| **4–7s Micro-Beat Cadence (Zero Dead Air)** | Never leave the stage static > 12s while speaking; trigger a camera zoom, spotlight dim/focus, prop animation, or Rough.js callout every 4–7 seconds. | Keeps visual attention locked to every spoken point and eliminates frozen-diagram stretches. |
| **Zero Crossfade Word Bloat & Post-Pan Reveals** | Finish `vacate()` on Phase A ≥ 0.20s *before* Phase B enters; reveal zone foreground labels only *after* camera pans settle. | Prevents mid-transition word spikes, text collisions, and viewport-edge clipping during camera travel. |
| **Mathematically Enforced Layout QA** | Apply `data-fit-width` (`getComputedTextLength()`) on every boxed `<text>`, compute arrows dynamically (`connect()`), add `120px` background bleed, and hard-fail Playwright audits on any `overflow`, `overlap`, `clip`, or `console_error` — followed by visual inspection of rendered keyframes. | Eliminates protruding text, overlapping labels, and silent off-screen clipping before release. |
| **Documentary Pacing & +13.2 dB Voice Priority** | Write short spoken sentences with rhetorical questions and explicit `<pause s="..."/>` breath cues; keep music `"off"`/`"drop"` on 35–45% of cues with narration leading at `+13.2 dB`. | Gives visual reveals room to land and ensures vocal intelligibility even on phone speakers. |
| **Dual-Source Grounding (Slides + Audio)** | Cross-verify PowerPoint slides (exact spelling, article numbers, hierarchy) against lecture audio (oral metaphors, intuition, explicit exam boundaries). | Prevents Whisper ASR typos on domain jargon while honoring instructor priorities and exclusions. |

---

## 10. Tactile Handheld Hardware, Offline Console & Audio Cache Rules (SyllaCette SP)

| Rule | Operational Mechanism | Why We Enforce It |
|---|---|---|
| **Tactile Protrusion & Depressed Active State** | Controls outside the screen protrude with soft 3D bevels; an active cassette physically recesses inward and darkens. | Gives immediate physical affordance and unmistakable visual confirmation of which cassette is loaded. |
| **1:1 Squircle Anchor & N-Prism Rotation** | Lock the chapter widget to a large 1:1 squircle; animate chapter switching as a true N-sided 3D prism settling back to a crisp flat front face. | Delivers tactile spatial continuity across any number of chapters without post-turn visual jank. |
| **Pure Pitch-Black Outer Backdrop (`#000000`)** | Lock `html, body` and `<meta name="theme-color">` to `#000000` across every colorway. | Makes the handheld hardware float cleanly on OLED/desktop displays without tinted outer borders. |
| **Heritage Hardware Shell Colorways** | Replace generic Light/Dark toggles with a single-tap colorway cycler (11 authentic GBA / GBA SP shells + brief top toast + `localStorage` persistence). | Elevates tactile hardware identity while staying one click away. |
| **Bezel-Chin Brushed Wordmark** | Place hardware branding as centered metallic vector typography inside the black glass chin beneath the screen. | Preserves handheld ergonomics without stealing space from buttons or the viewport. |
| **100% Offline Single-File & Landscape-Only Lock** | Embed assets and compressed audio for offline iPhone Safari / PWA playback; show a blurred dark overlay with a rotating-phone icon when held vertically. | Guarantees zero-internet study reliability on mobile while protecting the 16:9 widescreen layout. |
| **Study-Grade Speed Cycle** | Cycle `×1 → ×1.25 → ×1.5 → ×2 → ×3 → ×0.25 → ×0.50 → ×0.75`. | Covers both fast exam review and slow inspection of dense diagrams. |

### Audio Synthesis & Media Cache Rules
* **Cohesive Studio-Take Batching & Quota Fallback:** Batch narration into ~1,850-character studio takes cached by content hash to preserve natural prosody across sentences; automatically fall back from `flash-tts` to `flash-lite-tts` on daily rate-limit (429) responses.
* **Timestamp-Verified Media Cache (`st_mtime` Guard):** Never reuse a pre-compressed offline MP3 (`audio_offline_56k.mp3`) if the source WAV is newer — eliminates silent audio/video timeline drift.
* **Zero Synthetic Pitch-Warping:** Never apply artificial per-sentence pitch jumps (`+5Hz`/`-3Hz`) to neural voices; control cadence via phrasing, punctuation, pauses, and natural voice prompting.