# Product Requirements Document: UK Sponsorship Portal (Full Product)

**Version:** 1.0  
**Date:** 5 Dec 2026  
**Status:** Draft for review — replaces the prior PLAN.md scope  
**Owner:** Ashok Verma, Alchemetryx Consulting  

---

## 0. Executive Summary

**Product:** UK Sponsorship Portal — a self-service web portal that helps international students in the UK use the gov.uk Register of Licensed Sponsors intelligently.  

**Core value:** *Role discovery* (degree → 3–5 target role families with SOC codes + plain-English reasoning) + *Employer shortlist* (ranked licensed sponsors near the student, filtered by role + location + match quality).  

**Not a job board.** Does not host vacancies. Points to employer careers pages and existing job sites.  

**Two modes, same prices:**  
- **Full-time** — graduate roles requiring Skilled Worker sponsorship  
- **Part-time** — hourly/casual work during study (no sponsor licence needed)  

**Pricing (one-off, no subscription):**  
| Tier | Price | Includes |
|------|-------|----------|
| Free | £0 | Match count + 3 named employers with careers links |
| Single Scan | £9.99 | Ranked shortlist + careers links + live vacancies |
| Scan + CV Pack | £16.99 | + CV match score, skill extraction, tailored CV draft |
| 90-Day Access | £19.99 | Everything + re-scans for 90 days |

**Design authority:** `DESIGN.md` (amini.ai design system) — visual tokens, components, section recipes, writing rules.  
**UX structure:** BPCO (bpco.kr) — narrative flow, numbered manifesto, dual-audience branching, proof-through-work, calm static cards.  

---

## 1. Business Context (from BRD)

### 1.1 Problem
International students in the UK don't know which roles their degree/strengths qualify for, waste applications on employers who won't sponsor, and existing tools (VisaAtlas £2.99/wk, others) don't solve *role discovery*.

### 1.2 Target Users
| Mode | Who | Goal | Sponsor needed? |
|------|-----|------|-----------------|
| **Full-time** | Final-year / Graduate route (PSW) | Salaried Skilled Worker role | Yes |
| **Part-time** | Current students on Student visa | Hourly/casual work | No |

### 1.3 Success Metrics (BRD §2)
| # | Objective | Measure | Target |
|---|-----------|---------|--------|
| O1 | Prove students pay for role discovery | 5 paid students, 3+ say it changed target roles | 5 / 3 |
| O2 | Product works before building | Backtest matches/beats the adviser's 10 hand-made shortlists | Pass |
| O3 | Repeatable distribution | Free-tool → sign-up → pay funnel | TBD after 4 weeks |
| O4 | Near-zero human time per sale | Human minutes per sale | 0 |
| O5 | Revenue milestone | 700 sales × £19.99 ≈ £10k | 700 |

### 1.4 Key Risks (BRD §9)
| # | Risk | Mitigation |
|---|------|------------|
| 1 | Distribution — no proven channel | Free tools + search + LinkedIn |
| 2 | Crowded market (VisaAtlas £2.99/wk) | Backtest, build on the role-discovery gap |
| 3 | Legal (OISC, consumer law) | Solicitor review before launch |
| 4 | India-side tax/payments | Merchant of record (Paddle/Lemon Squeezy) |
| 5 | Part-time data source undecided | Decide before Phase 3 |
| 6 | The adviser's employment risk | Keep unnamed, no class referrals |

---

## 2. Product Scope

### 2.1 In Scope (MVP — Full-time Mode)
| Area | Features |
|------|----------|
| **Auth** | Email/password, mode selection (full-time/part-time), email verification, password reset, logout |
| **Role Discovery** | Degree + skills + interests → 3–5 role families with SOC codes + plain-English reasoning |
| **Employer Shortlist** | Ranked licensed sponsors near student (London + 20mi), filtered by role + location + match band |
| **Job Search** | Ruled list with filters (query, route, band, town), yellow pins for new/closing soon |
| **Job Detail** | Documentary hero, editorial-title title, body description, capability rows (responsibilities/requirements/compensation), Apply/Save pills |
| **Employer Profile** | Editorial grid of open roles, company story (capability split), proof ledger of hiring milestones |
| **Candidate Dashboard** | Applications pipeline (Applied/In review/Decision), saved roles, profile completion, yellow pins for new activity |
| **CV Pack** (paid tier) | CV upload + JD → match score, missing skills, tailored CV draft (AI, student-reviewed) |
| **Payment** | One-off GBP, 4 tiers, merchant of record (Paddle/Lemon Squeezy), 90-day re-scans on top tier |
| **Free Tools** | Visa runway planner, plain-word register pages for SEO |

### 2.2 Out of Scope (Post-MVP)
- University/institutional sales
- Human advice / CV review by a person
- Auto-applying to jobs
- Mobile app
- Subscriptions / monthly billing
- Cities outside London (until demand shows)
- Psychometric test (unless real, licensed, public-domain)

---

## 3. Design Specification (Authoritative)

### 3.1 Visual Tokens
| Token | Value | Use |
|-------|-------|-----|
| Near-black ink | `#121212` | Headlines, diagrams, Primary pill, reversed index tile |
| Body charcoal | `#202020` | Job descriptions, supporting copy |
| Burgundy | `#861d2c` | Eyebrows, dates, status text links, hover, proof links |
| Highlighter yellow | `#ffc83d` | "New"/"Closing soon" ticks, highlighter strip, ledger pins |
| Hairline gray | `#e1e1e1` | Dividers, card borders, editorial media backing |
| Pale gray | `#ececec` | Contrast band, editorial shells, Secondary pill |
| Paper white | `#ffffff` | Default canvas, white inset cards, diagonal cutouts |

**Status colors:** Only burgundy + yellow. No greens/reds. States as text: "In review" (burgundy), "Applied" (ink), yellow pins for unread.

### 3.2 Typography
| Recipe | Use |
|--------|-----|
| `display` 92px/1.02, -0.04em | Landing hero promise |
| `statement` 68px | Ruled thesis pause |
| `heading` 54px | Chapter titles |
| `editorial-title` 26px | Job titles in cards |
| `card-heading` 24px | Numbered card titles |
| `lead` 20px | Capability rows |
| `body` 18px | Job descriptions |
| `card-copy` 16px | Card descriptions |
| `action` (Geist Mono 13px uppercase) | Pill labels |
| `eyebrow` (Geist Mono 12px uppercase) | Job metadata, section indices |
| `proof-date` (Geist Mono 13px burgundy) | Dates, timestamps |
| `index-display` 40px reversed | Collection index card |

**Weight 500 throughout.** Scale/tracking carry contrast.

### 3.3 Layout Constants
- **Full-bleed layout:** Every section spans the full viewport width edge-to-edge. Content is constrained to 1280px max / 1184px usable via centered container; backgrounds, media, and bands extend to viewport edges.
- Page grid: 1280px max, 48px side padding, 1184px usable
- Hero title measure 1100px; lead measure 700px
- Chapter padding 120px; statement bands 112px vertical
- Radii: 9999px pills, 24px large media, 22px editorial shells, 20px numbered cards, 14px thumbnails
- **No shadows.** Depth via surface tone + hairline rules only.

---

## 4. Page Specifications

> **All pages are full-bleed.** Every section spans the full viewport width edge-to-edge. Content is constrained to 1280px max / 1184px usable via centered container; backgrounds, media, bands, and rules extend to viewport edges. This applies to every page: landing, job search, job detail, employer profile, candidate dashboard, employer posting, disciplines, stories, legal pages, and auth flows.

### 4.1 Landing Page (`/`) — Public
**Follows design system page flow + BPCO narrative structure**

| Section | Recipe | Key Details |
|---------|--------|-------------|
| **Promise** (first screen) | Centered promise + film reveal | Masthead: wordmark left, mono anchors centered (Jobs, Companies, Salaries, Stories), Primary "Post a role" right. 3-line display headline with highlighter strip on final payoff. 700px lead. Primary "Create your profile" + Secondary "Browse open roles". 1184×600 documentary still, 24px radius, no copy. **TechText wordmark uses BPCO-style loading counter/anticipation:** counter counts up 0→100 over real data fetch, then wordmark draws letter-by-letter with spring physics (per BPCO's 3D anticipation). Skeleton layout matches final layout exactly; no artificial delay. **Data attributes:** `data-text="UK Sponsorship Portal" data-font-size="180" data-font-weight="500" data-color="#121212" data-accent-color="#861d2c" data-reveal="letter" data-intro="type" data-intro-duration="2.5" data-specks="18" data-click-kick="true" data-guides="false" data-sweep="true" data-speed="0.8"` |
| **Work in context** | Film + proof strip | Small publication-logo rail. Tag wall → "Browse by discipline" mono uppercase link grid (ENGINEERING, DESIGN, SALES, FINANCE, HEALTHCARE, REMOTE, INTERNSHIP...). Links hover burgundy, filter board. |
| **Stakes** | Contrast band (#ececec) | Left: Square eyebrow "01-N HOW IT WORKS" + 54px heading. Right: 28px counterpoint with marked conclusion. Below: 3 Numbered cards (01 Create profile, 02 Get matched, 03 Interview and sign) — 16px apart, 32px inset, zero-padded burgundy indices. |
| **Capability split** | Two columns, 64px gap | Left: Square eyebrow, heading, Capability rows (yellow square, 20px lead, 15px list-copy). Right: 560×600 working portrait. Rows: "Set salary expectations", "Track every application", "Get matched on skills, not buzzwords". |
| **Thesis pause** | Ruled statement band | 112px padding, hairline top/bottom, 68px sentence with highlighter strip on final clause. "The best evidence of a company is who it hires." |
| **Mechanism** | Architecture chapter | Left rail (380px): eyebrow, heading, body, fine ink rule, secondary burgundy label. Right: Exploded construction plate (transparent SVG ~756×670px, shallow cream diamond slabs stepping 40px, 1.5px ink strokes, inset dashed perimeters, burgundy mono numbers, yellow in top plane + signals). Slabs: profile data → skills evidence → role requirements → team context → outcome. Scroll-driven breakdown optional. |
| **Editorial proof** | 3-column grid + index card | 20px gutters. Cards: 240px thumbnail (14px radius), burgundy date eyebrow, 26px headline, body reading link bottom-left, diagonal arrow notch (96×68px white wedge, 26px ink arrow). Final column: Collection index card (#121212 fill, yellow eyebrow, 40px reversed title "All placement stories", white mono action + arrow). |
| **Dated proof + sign-off** | Proof ledger + utility footer | 8 columns, 0px gap, hairline dividers, 9px yellow squares pinned to divider tops. Proof-date (burgundy mono), 22px proof-title, 14px proof-copy, burgundy ↗ utility links. Hover #f5f5f5. Utility footer: wordmark left, contact/policy center, copyright right, Geist Mono 12px uppercase, single hairline. |

### 4.2 Job Search Results (`/jobs/`) — **Requires Login**
- **Ruled list** (Proof ledger idiom), not card grid
- **Yellow square pins** on divider for roles posted ≤48h or closing ≤3 days
- **Row:** Burgundy mono posting date + location eyebrow; 22px proof-title job title; 14px proof-copy summary; burgundy "View role ↗" utility link bottom-aligned; employer name as plain body text
- **Filters:** Geist Mono uppercase text links, square-bulleted selected states (no pill outlines), hover burgundy
- **Row hover:** #f5f5f5
- **Closed roles:** Ink at reduced prominence (body charcoal), no gray badges
- **Sort/count metadata:** Square eyebrow above list: `[1,214 OPEN ROLES · SORTED BY RELEVANCE]`

### 4.3 Job Detail (`/jobs/<id>/`) — **Requires Login**
- **Employer hero:** 24px-radius edge-to-edge documentary image (Inset media), no copy
- **Meta:** Burgundy eyebrow metadata line; 26px editorial-title job name; 720px-feel body column at 18px
- **Responsibilities/Requirements/Compensation:** Capability rows (yellow square, 20px lead, list-copy, stacked 20px, unboxed)
- **Actions:** Primary "Apply now" (ink, hover burgundy) + Secondary "Save job" (pale gray, hover yellow), 12px apart
- **Apply form:** White inset panel, numbered-card flow (01 Role details, 02 Requirements, 03 Review & submit)
- **Post-apply:** Actions replaced with burgundy mono status text + dated ledger entry

### 4.4 Employer Profile (`/jobs/companies/<num>/`) — **Requires Login**
- **Editorial grid** of open roles as Editorial cards (thumbnail, date eyebrow, role title, view link, diagonal notch)
- **Company story:** Capability split (left copy, right working portrait/workplace still)
- **Collection index card:** "View all N open roles" (reversed ink tile, yellow eyebrow)
- **Proof ledger:** Dated hiring milestones (founded, team size at dates, funding, roles filled)

### 4.4 Candidate Dashboard (`/account/`) — **Requires Login**
- **Chapters with Square eyebrows:** `[APPLICATIONS: 3 IN REVIEW]`, `[SAVED ROLES: 7]`, `[PROFILE: 82% COMPLETE]`
- **Pipeline:** 3 Numbered cards on contrast band (Applied, In review, Decision), each listing roles in card-copy with burgundy mono dates
- **New activity:** Yellow square pins on relevant rows (no badges/bubbles)

### 4.5 Post a Job (Employer) — `/jobs/post/`
- **Three-step numbered-card flow:** 01 Role details, 02 Requirements & compensation, 03 Review & publish
- **Each step:** White 20px-radius card, zero-padded burgundy index, card-heading title, form fields at card-copy scale
- **Actions:** Primary "Publish" + Secondary "Save draft" (no third action)

### 4.5 Disciplines Browse (`/disciplines/`) — Public
- **Index:** Degree subjects + Skills as mono uppercase link grids with occupation counts
- **Degree detail:** Mapped occupations with reasons
- **Skill detail:** Mapped occupations with reasons
- **Occupation detail:** Degree maps + skill maps for that SOC code

### 4.6 Stories (`/stories/`) — Public
- Editorial grid of 3 cards + Collection index card ("All notes" → "Every note we have written" → "Open the collection")
- Thumbnails: 240px tall, 14px radius, burgundy date eyebrow, 26px headline, diagonal notch

### 4.7 Legal Pages (`/legal/privacy/`, `/legal/terms/`) — Public
- Same hero + TechText + documentary frame pattern
- Content from BRD legal requirements (BR-22 to BR-25)

---

## 5. User Flows

### 5.1 Full-time Candidate (Paid)
```
Landing → "Create your profile" → Register (email, password, mode=full-time)
  → Email verify → Login → Role discovery (degree + skills + interests)
  → 3–5 role families with SOC codes + reasoning
  → Select role → Employer shortlist (ranked, filtered by location/band)
  → Job detail → "Apply now" → Application form (numbered steps)
  → Dashboard tracks: Applied → In review → Decision (yellow pins for updates)
  → CV Pack tier: Upload CV + JD → Match score + missing skills + tailored draft
```

### 5.2 Part-time Candidate (Paid)
```
Landing → Register (mode=part-time) → Waitlist page
  → When data source ready: Role discovery for hourly roles
  → Employer shortlist (likely part-time hirers near student)
  → Same application flow
```

### 5.3 Employer
```
Landing → "Post a role" → Login/Register → 3-step numbered flow
  → 01 Role details → 02 Requirements & compensation → 03 Review & publish
  → Published roles appear in search results + employer profile
```

### 5.4 Free Tier
```
Landing → "Browse open roles" → Login → Search results (count + 3 named employers)
  → Upgrade prompts at key moments (view full shortlist, apply, CV pack)
```

---

## 6. Data Architecture

### 6.1 Core Models (from PLAN.md §3)
| Model | Purpose |
|-------|---------|
| `users` | Custom user, email login, `email_verified_at` |
| `profiles` | One per user, `mode` (full_time \| part_time) |
| `sponsor_ingest` | Register version: source URL, sha256, published date, row count, status |
| `sponsor_index` | Version FK, org name, normalised name, town, county, type/rating, route |
| `ch_company` | Companies House staging: number, name, normalised, status, postcode, post_town, SIC 1–4, snapshot_date |
| `companies_house_match` | Per sponsor row: CH number, name, status, postcode, SIC, match_score, method, band, matched_at |
| `soc_occupation` | SOC 2020 unit groups (code, title) |
| `soc_degree_map` | degree_subject → soc (FK), reason |
| `soc_skill_map` | skill → soc (FK), reason |
| `entitlements` | User tier, expires_at, features JSON |
| `orders` | Payment records, tier, amount, provider ref |
| `audit_log` | Event, user, IP, timestamp, detail (no secrets) |
| `rate_limit` | Key, window, count |

### 6.2 Data Jobs (PLAN.md §4–5)
| Job | Command | Description |
|-----|---------|-------------|
| **Ingest register** | `ingest_register` | Gov.uk Content API → CSV → sha256 dedupe → validate header → load new version → sanity check (80% row threshold) → flip active → prune to 4 versions |
| **Match Companies House** | `match_companies_house` | Monthly snapshot (cached) → COPY to `ch_company` → normalise names (uppercase, &→AND, strip LTD/LIMITED/PLC/LLP, split T/A) → exact match + town tie-breaker → pg_trgm fuzzy → write match row for **every** sponsor row → report (clean/questionable/unmatched % + 50 questionable samples) |

### 6.3 SOC Data (Loaded via `load_soc` command)
| File | Records | Source |
|------|---------|--------|
| `occupations.csv` | 181 | SOC 2020 unit groups |
| `degree_map.csv` | 106 | Degree subject → SOC + reason |
| `skill_map.csv` | 363 | Skill → SOC + reason |

---

## 7. Technical Architecture (from PLAN.md)

### 7.1 Stack
| Layer | Choice |
|-------|--------|
| Language | Python 3.13 |
| Framework | Django 6.1 |
| Database | PostgreSQL (Docker) |
| Package mgmt | uv |
| Infra | Docker Compose (db, web, worker under `jobs` profile) |
| Runtime deps | `django`, `psycopg[binary]`, `argon2-cffi`, `gunicorn`, `whitenoise` |

### 7.2 Security (Built-in Django)
- CSP: `default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`
- `LoginRequiredMiddleware` (deny by default), `LoginNotRequired` for public views
- Argon2id hashing, 12-char min, common-password check
- Rate limits: login 5/15min per email + 20/15min per IP; register/reset 5/hr per IP
- Sessions: 30min idle, `__Host-` prefix in prod, Secure, HttpOnly, SameSite=Lax
- Headers: HSTS (prod), nosniff, Referrer-Policy, X-Frame-Options DENY, COOP, Permissions-Policy

### 7.3 Frontend
- **Zero JS on functional pages** — server-rendered HTML
- **Only JS:** TechText canvas (hero wordmark), motion springs (bottom sheet on mobile)
- **Fonts:** Inter + Geist Mono (self-hosted woff2, OFL) — no third-party CDN
- **CSS:** DESIGN.md tokens + components, mobile-first from 360px, breakpoints at 991/768/767/479

---

## 8. Payment & Entitlements

### 8.1 Tiers (One-off, No Subscription)
| Tier | Price | Features |
|------|-------|----------|
| Free | £0 | Match count + 3 named employers with careers links |
| Single Scan | £9.99 | Ranked shortlist + careers links + live vacancies |
| Scan + CV Pack | £16.99 | + CV match score, skill extraction, tailored CV draft |
| 90-Day Access | £19.99 | Everything + re-scans for 90 days |

### 8.2 Entitlement Model
| Tier | `entitlements.tier` | `features` JSON |
|------|---------------------|-----------------|
| Free | `free` | `{"shortlist": false, "cv_pack": false, "rescans_days": 0}` |
| Single Scan | `single` | `{"shortlist": true, "cv_pack": false, "rescans_days": 0}` |
| Scan + CV Pack | `cv_pack` | `{"shortlist": true, "cv_pack": true, "rescans_days": 0}` |
| 90-Day | `access_90` | `{"shortlist": true, "cv_pack": true, "rescans_days": 90}` |

### 8.3 Payment Flow
1. User selects tier → redirected to merchant of record (Paddle/Lemon Squeezy)
2. Webhook confirms payment → create `Order` + `Entitlement` with tier + expiry
3. UI gates features via `request.user.entitlement.features`
4. 90-day tier: background job re-runs shortlist daily for 90 days

---

## 8. Auth & Access Control

### 8.1 Public Routes (No Login)
- `/` (landing)
- `/stories/`, `/stories/<slug>/`
- `/disciplines/`, `/disciplines/degree/<slug>/`, `/disciplines/skill/<slug>/`, `/disciplines/occupation/<code>/`
- `/legal/privacy/`, `/legal/terms/`
- `/register/`, `/login/`, `/verify_email/`, `/password_reset/`, `/check_email/`, `/waitlist/`

### 8.2 Private Routes (Require Login)
- `/jobs/`, `/jobs/<id>/`
- `/jobs/companies/`, `/jobs/companies/<num>/`
- `/jobs/salaries/`
- `/account/`
- `/jobs/post/` (employer)

### 8.3 Mode-Based Access
| Mode | Can Access |
|------|------------|
| `full_time` | All private routes |
| `part_time` | Waitlist page until data source ready; then part-time shortlist |

---

## 9. Writing Rules (from DESIGN.md §6)

| Rule | Example |
|------|---------|
| Sentence-case declarative headlines with periods | "We connect engineers to the teams actually building things." |
| Uppercase only for mono labels | `[REQ-1042]`, `[SEOUL · FULL-TIME · HYBRID]` |
| Hero pattern: product + active verb + capability + short payoff | "We connect engineers to the teams actually building things." |
| Challenger line: concrete failure + consequence | "Good candidates should not die in an inbox." |
| Actions: plain verbs | "Apply now", "Post a role", "See the salary data" |
| Use: build, hire, match, prove, the experience you already have | |
| Avoid: revolutionary, limitless, unlock your future, dream job, best-in-class | |
| Metadata: actual dates + source categories | "Posted 2026-12-03", "Response time: 3 days", "12 placements" |
| Every broad claim → immediate practical implication | "We match on skills. You see exactly which requirements you meet." |

---

## 10. Do / Do Not Checklist (from DESIGN.md §7)

### Do
- Keep uninterrupted white field as default; one `#ececec` contrast band per major register change
- Let 92px/12px scale contrast do the work; never heavier weights
- Pin yellow squares to rules/rows as only "attention" device
- Cut diagonal arrow notch out of every editorial/role card; never float circular icon buttons
- Keep actions in two-pill pair: ink first, pale gray second
- Use hairline rules + burgundy mono dates instead of badges/status pills

### Do Not
- Turn highlighter yellow into full-width section background or brand-colored button
- Put copy on hero image or split opening into text column + hero object
- Outline metadata in pill shapes; add shadows, frosted panels, hover-lift to cards
- Build dark multi-column footer sitemap
- Import BPCO's monochrome 288px-radius surfaces or all-caps 274px display type

---

## 11. Motion & Responsive (DESIGN.md §8)

### Motion — BPCO-Inspired Calibrated Spring System

The entire site's motion language is derived from BPCO (bpco.kr), translated through the design system's component primitives. No BPCO monochrome 3D is copied; only its motion principles, expressed through the system's calibrated springs, hairline transitions, and velocity-carrying interactions.

**Core Principles (from BPCO, translated):**
- **Static calm, no hover-lift:** Already native to the system — hover is fill/ink change only, 0.2s
- **Loading anticipation, not delay:** Skeleton layout renders immediately; real data drives progress
- **Spring physics everywhere:** Stiffness 260, damping 22 (calibrated per system); velocity carries into springs
- **Velocity carry:** Drag, flick, release — velocity transfers into spring settlement
- **No entrance animations:** Functional lists appear instantly; no stagger, fade, or slide-in
- **Scroll as playback:** Mechanism plate breaks apart on scroll (optional); velocity carries into slab separation
- **Static calm:** No parallax, no entrance animations, no artificial delay

**Component-Level Motion Spec:**

| Component | Motion Behavior | Spring Params |
|-----------|-----------------|---------------|
| **TechText wordmark (hero)** | 1. Skeleton renders immediately (matches final layout)<br>2. Counter 0→100 over real data fetch<br>3. Letter-by-letter spring draw (stiffness 260, damping 22)<br>5. Speck particles on each letter (18 specks, gravity 0.8)<br>6. Click/tap → "kick" spring-bounce with velocity carry | Stiffness 260, Damping 22 |
| **Pills (Primary/Secondary)** | Hover: background-color + color transition 0.2s<br>Active: scale(0.98) via spring (no transform scale in DESIGN.md — use background shift only)<br>Focus-visible: outline ring | Stiffness 260, Damping 22 |
| **Cards (Editorial, Index, Numbered, Company)** | Hover: background-color 0.2s (#f5f5f5)<br>No transform, no shadow lift<br>Arrow notch: static (no rotation) | Stiffness 260, Damping 22 |
| **Links (Utility, Proof, Action)** | Hover: color 0.2s (ink → burgundy)<br>No underline animation | Stiffness 260, Damping 22 |
| **Form inputs** | Focus: outline ring 0.2s spring<br>Validation: inline error appears via opacity 0.2s | Stiffness 260, Damping 22 |
| **Bottom sheet (mobile nav/mode)** | Spring open/close (stiffness 280, damping 24)<br>Drag to dismiss with velocity carry<br>Backdrop fade 0.2s | Stiffness 280, Damping 24 |
| **Mechanism plate (landing)** | Optional scroll-driven breakdown:<br>• Slabs separate on scroll (velocity carries into separation)<br>• Leaders extend/retract with scroll progress<br>• Burgundy numbers fade in/out per slab<br>• Can remain static diagram if scroll not implemented | Stiffness 260, Damping 22 |
| **Loading states** | **Skeleton first:** exact layout skeleton renders immediately<br>**Counter:** 0→100 over real data fetch (no fake delay)<br>**No spinners** — progress shown via counter or skeleton fill | N/A |
| **Scroll** | Native scroll; no smooth-scroll hijacking<br>Mechanism plate: scroll progress drives slab separation<br>No parallax, no reveal-on-scroll | N/A |

**Design System Motion Rules (enforced):**
- All transitions: `background-color 0.2s, color 0.2s` only
- No `transform: scale`, `translateY`, `opacity` animations on functional elements
- Spring params: stiffness 260, damping 22 (calibrated per system)
- Reduced motion: `prefers-reduced-motion` → all transitions `0.01s`, springs disabled, counter instant
- Forced colors: transitions `0.01s`, springs disabled

**BPCO Patterns Translated:**
| BPCO Pattern | System Translation |
|--------------|-------------------|
| Loading counter + 3D anticipation | TechText counter + spring letter-draw (no 3D) |
| Three-line text wordmark | Compact dark wordmark in masthead (106×22px) |
| Numbered manifesto | Numbered cards on contrast band + numbered apply flow |
| Discipline tag wall | Mono uppercase link grid under Square eyebrow (no chip outlines) |
| Recent projects showcase | Editorial proof chapter + Collection index card |
| Quote interstitials | Dated Proof ledger (verifiable milestones) |
| Dual-audience branching | Hero's two pills: "Create profile" (candidates) / "Post a role" (employers) |
| Static calm, no hover-lift | Already native: hover = fill/ink only, 0.2s |
| Three.js scene | Static SVG mechanism plate (optional scroll breakdown) |
| Scroll-driven 3D | Optional scroll-driven plate breakdown (velocity-carry) |

**Do Not:**
- ❌ No entrance animations (fade-in, slide-up, stagger) on any list
- ❌ No parallax, no reveal-on-scroll, no artificial delay
- ❌ No spinners, no fake progress bars
- ❌ No hover-lift, no transform scale on cards/pills
- ❌ No shadow lift, no frosted panels
- ❌ No BPCO monochrome 3D — only spring physics via system components

### Responsive Breakpoints
| Breakpoint | Behavior |
|------------|----------|
| 991px | Two-column layouts activate (search filters, capability split, mechanism) |
| 768px | Desktop composition; masthead anchors visible; sheet hidden |
| 767px | Mobile: masthead collapses to sheet; hero rebreaks payoff; images after copy |
| 479px | Small mobile: single-column; pills stack full-width; ledger reflows as intact dated cells |

---

## 12. Phased Rollout (from BRD §10)

| Phase | Gate | Deliverable | Pass Test | Time |
|-------|------|-------------|-----------|------|
| **0. Backtest** | Before any code | Run the adviser's 10 students through VisaAtlas/Tarve. Hand-make 5 Sponsor Route Maps at real price. | 3 of 5 say it changed target roles | 1–2 weeks |
| **1. Index + Role Mapping** | Backtest passes | Sponsor index + degree→role mapping. Compare with the adviser's shortlists. | Our output matches/beats the adviser's | ~1 week |
| **2. Full-time MVP** | Phase 1 passes | Registration, role discovery, shortlist, payment, free tier | First paid students (not the adviser's) | 2–3 weeks |
| **3. Part-time Mode** | Phase 2 passes | Data source chosen + tested | Data source working | After Phase 2 |
| **4. Vacancies + CV Pack** | Phase 2 passes | Live vacancy feeds + CV layer | Students use them | ~2 weeks |
| **5. Free Tools + Traffic** | Alongside Phase 2 | Runway planner + plain-word pages | Clear cost per sign-up | Ongoing |

**Kill switch:** If Phase 0 shows existing tools already solve the problem → stop and rethink. Good outcome, not failure.

---

## 13. Open Questions / Decisions Needed

| # | Question | Owner | Deadline |
|---|----------|-------|----------|
| 1 | The adviser's 10 students' target roles (blocks backtest) | The adviser | Before Phase 0 |
| 2 | Strengths instrument (public-domain only) | Adviser/Ashok | Before Phase 1 |
| 3 | Part-time data source | Ashok | Before Phase 3 |
| 4 | Merchant of record (Paddle vs Lemon Squeezy) | Ashok + CA | Before Phase 2 |
| 5 | UK solicitor review | Ashok | Before launch |
| 6 | India-side tax/payout setup | Ashok + CA | Before Phase 2 |

---

## 14. Acceptance Criteria (Definition of Done)

### Phase 0 (Backtest)
- [ ] 5 Sponsor Route Maps hand-made for founding students
- [ ] 3 of 5 confirm it changed their target roles
- [ ] Documented comparison vs VisaAtlas/Tarve

### Phase 1 (Index + Role Mapping)
- [ ] `ingest_register` runs green on real CSV
- [ ] `match_companies_house` report: clean/questionable/unmatched % + 50 samples
- [ ] `load_soc` loads 181 occupations, 106 degree maps, 363 skill maps
- [ ] Degree→role mapping matches/beats the adviser's hand-made shortlists

### Phase 2 (Full-time MVP)
- [ ] Registration → email verify → login → role discovery → shortlist → payment → dashboard
- [ ] Free tier: count + 3 named employers
- [ ] Single Scan: ranked shortlist + careers links + live vacancies
- [ ] Scan + CV Pack: CV upload → match score + missing skills + tailored draft
- [ ] 90-Day: re-scans for 90 days
- [ ] Payment webhook creates `Entitlement` with correct tier/features
- [ ] All private routes require login; mode-based access works
- [ ] Zero CSP violations; zero inline scripts/styles
- [ ] 82 Python tests + 8 JS tests pass

### Phase 3 (Part-time)
- [ ] Data source chosen + integrated
- [ ] Part-time shortlist renders with same UI patterns
- [ ] Mode switch works (user can change mode in profile)

### Phase 4 (Vacancies + CV Pack)
- [ ] Live vacancy feeds from Greenhouse/Lever/Ashby/Workday
- [ ] CV upload → match score + missing skills + tailored draft (AI, student-reviewed)

### Phase 5 (Free Tools)
- [ ] Visa runway planner → "here's what to target" → upsell
- [ ] Plain-word register pages indexed for SEO
- [ ] Cost per sign-up tracked

---

## 15. Appendix: File Structure

```
uk-sponsorship-portal/
├── BRD - UK Sponsorship Portal.md          # Business requirements
├── PLAN.md                                 # This PRD (technical plan)
├── DESIGN.md                               # amini.ai design system (authoritative)
├── BLOCKED.md                              # External dependencies
├── content/
│   └── legal_copy.toml                     # All legal text (draft)
├── data/
│   └── soc/
│       ├── occupations.csv                 # 181 SOC codes
│       ├── degree_map.csv                  # 106 degree→SOC maps
│       └── skill_map.csv                   # 363 skill→SOC maps
├── static/
│   ├── css/
│   │   ├── tokens.css                      # Design tokens (colors, type, spacing, radii)
│   │   ├── components.css                  # All component recipes
│   │   └── TechText.css                    # Hero wordmark styles
│   ├── js/
│   │   ├── TechText.js                     # Hero wordmark canvas — BPCO-style loading counter + spring letter-draw + speck particles + click kick
│   │   └── motion.js                       # Springs + bottom sheet
│   ├── fonts/
│   │   ├── inter-latin-wght.woff2
│   │   └── geist-mono-latin-wght.woff2
│   └── images/
│       ├── hero-office.svg
│       ├── hero-jobs.svg
│       ├── hero-companies.svg
│       ├── hero-salaries.svg
│       ├── hero-disciplines.svg
│       ├── thumb-register.svg
│       ├── thumb-matching.svg
│       └── thumb-licence.svg
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── accounts/
│   │   ├── form.html
│   │   └── message.html
│   ├── jobs/
│   │   ├── search.html
│   │   ├── company_index.html
│   │   ├── company_detail.html
│   │   ├── salaries.html
│   │   └── post.html
│   ├── disciplines/
│   │   ├── index.html
│   │   ├── degree_detail.html
│   │   ├── skill_detail.html
│   │   └── occupation_detail.html
│   ├── stories/
│   │   ├── index.html
│   │   └── detail.html
│   ├── legal/
│   │   ├── privacy.html
│   │   └── terms.html
│   └── partials/
│       ├── eyebrow.html
│       ├── section_head.html
│       ├── numbered_cards.html
│       ├── capability_list.html
│       ├── editorial_card.html
│       ├── editorial_cards.html
│       ├── index_card.html
│       ├── proof_ledger.html
│       ├── match_figure.html
│       ├── mechanism_plate.html
│       └── account_links.html
├── accounts/                               # Auth app
├── sponsors/                               # Register ingest + matching
├── jobs/                                   # Search, shortlist, dashboard
├── disciplines/                            # Degree/skill/occupation browse
├── stories/                                # Editorial content
├── legal/                                  # Privacy + Terms pages
├── reference/                              # SOC models + legal context processor
├── billing/                                # Entitlements + orders
├── config/                                 # Django settings, URLs, health check
└── manage.py
```

---

## 16. Sign-off

| Role | Name | Decision | Date |
|------|------|----------|------|
| Owner | Ashok Verma | | |
| Technical Lead | | | |
| Design | | | |
| Legal | | | |

---

*This PRD supersedes the prior PLAN.md scope. It incorporates the BRD business requirements, the PLAN.md technical architecture, and the Job Portal Design Specification (amini.ai-DESIGN.md + BPCO UX patterns) as the single source of truth for the full product build.*