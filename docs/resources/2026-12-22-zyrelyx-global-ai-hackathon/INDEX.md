# Resource Pack Index — Zyrelyx Global AI Hackathon (2026)

- **Event:** Zyrelyx Global AI Hackathon
- **Canonical Portal:** https://zyrelyx-global-ai-hackathon.devpost.com/
- **Pack Created:** 2026-12-22
- **Canonical Repo:** `Dotman-Bei/zyrelyx-global-ai-hackathon-2026`
- **Companion Tollgate Report:** [docs/tollgate/2026-12-22-tollgate.md](../../tollgate/2026-12-22-tollgate.md)

---

## Table of Contents

| File | Contents |
|---|---|
| [`event.md`](./event.md) | Verbatim deadlines & timezone (`GMT+1` / `EST`), eligibility rules & sidebar-vs-`/rules` discrepancy, verbatim judging criteria & weights, verbatim prize fine print (cash badge vs Adaption Labs credits), submission requirements (public repo, 2–4 min YouTube/Vimeo video, incognito-tested live URL), full verbatim `/rules`, judges & sponsor. |
| [`tracks.md`](./tracks.md) | Confirmation of single open-ended overall competition (no sub-tracks or sponsor bounties), award tiers & per-member credit math, verbatim four "Next-Gen Build" pillars, minimum qualifying bar, and verbatim `/resources` recommended stacks. |
| [`sponsors/adaption-labs.md`](./sponsors/adaption-labs.md) | Light-to-targeted brief on sole listed sponsor **Adaption Labs** (underwrites prize credits; optional, not required to integrate), public docs (`docs.adaptionlabs.ai`), Python SDK (`adaption`), base URL (`https://api.prod.adaptionlabs.ai/api/v1`), 3 API pillars, and pricing/login gaps. |
| [`prior-art.md`](./prior-art.md) | Verified absence of past Zyrelyx hackathons/galleries on Devpost + comparable 2025–2026 Devpost multi-agent engineering winners and rubric signal/anti-pattern synthesis. |

---

## Critical Discrepancies & Gaps (Verify Before Committing Build Hours)

1. **Prize Pool Is Adaption Labs Credits, NOT Withdrawable Cash:** Devpost badges display `$15,000 in cash` (`$7,000 / $5,000 / $3,000`), **but** every prize carries the verbatim footnote: `*Allocated as live enterprise infrastructure keys, API credits, and active licenses. Please note that the cash value represents the amount used to procure the credits.` Moreover, credits are allocated **per team member (up to 4 members)** (`$1,750 / $1,250 / $750` per member), meaning a solo builder's nominal max is 1/4 of the headline figure.
2. **Eligibility Contradiction (`Students only`):** The Overview sidebar explicitly states `Students only`, `Above legal age of majority in country of residence`, `Companies/professional organizations excluded from participation`, and excludes `Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia`. The `/rules` page omits all of these clauses, and public Discussion `#46262` asking organizers whether independent non-student builders are eligible has **`0 comments` (unanswered)** as of 2026-12-22. Clarify with `zyrelyx@gmail.com` if not currently a student.
3. **Judging Criteria Duplicate in Live DOM:** `Real-World Utility & Scalability (25%)` is listed twice verbatim on the Overview page (raw sum = `125%`). Deduplicated weights sum cleanly to `100%`: `35% Technical Architecture & Engineering Depth`, `25% Innovation & Originality`, `25% Real-World Utility & Scalability`, `15% Execution & Demo Clarity`.
4. **Stale "3 Days Left" Update:** Update `#47964` (`Final call for submissions`: *"There are only 3 days left..."*, posted `19 days ago`) appears to be a leftover from an earlier deadline prior to extension; all live deadline fields consistently read **December 31, 2026 @ 4:15PM GMT+1 (`10:15am EST`)**.
5. **No Prior Zyrelyx Winners / Unpublished Gallery:** Zyrelyx has `0` ended hackathons on Devpost, and the current Project Gallery is unpublished.
6. **Gated / Missing Pages (Recorded Honestly as Gaps):**
   - `https://devpost.com/submit-to/32231-zyrelyx-global-ai-hackathon/manage/submissions` (`My projects` tab) — skipped (auth-gated submission portal; read-only rule).
   - `https://adaptionlabs.ai/app` — private login-gated SPA (`noindex, nofollow`; client bundles timed out in unauthenticated check).
   - `https://adaptionlabs.ai/pricing` — returns HTTP **404** (free-tier usage limits unverified).
   - No Discord server, Notion handbook, or starter repository is linked anywhere on the Zyrelyx Devpost portal.

---

## Provenance Table

| Source | URL | Fetch Date | Tool | Confidence / Gaps |
|---|---|---|---|---|
| Devpost Overview (Prizes, Judging, Requirements, Eligibility, Judges, Sponsors) | https://zyrelyx-global-ai-hackathon.devpost.com/ | 2026-12-22 | `browser` (Chrome DevTools) | **High (verbatim)**. Noted duplicate `Real-World Utility & Scalability (25%)` in DOM and cash-badge vs credit-footnote discrepancy. |
| Devpost Rules | https://zyrelyx-global-ai-hackathon.devpost.com/rules | 2026-12-22 | `browser` | **High (verbatim)**. Gap: omits student-status, age, country exclusions, tie-breaking, and prize tax/distribution terms. |
| Devpost Schedule / Dates | https://zyrelyx-global-ai-hackathon.devpost.com/details/dates | 2026-12-22 | `browser` | **High (verbatim)**. Exact `GMT+1` timestamps + `EST` cross-check (`10:15am EST`). |
| Devpost Resources | https://zyrelyx-global-ai-hackathon.devpost.com/resources | 2026-12-22 | `browser` | **High (verbatim)**. Contains exact repo-public, YouTube/Vimeo 2–4 min video, and incognito-test requirements. No outbound sponsor links or credit codes. |
| Devpost Updates | https://zyrelyx-global-ai-hackathon.devpost.com/updates/47964-final-call-for-submissions | 2026-12-22 | `browser` | **High (verbatim)**. Stale "3 days left" post from `19 days ago` (no ISO `<time datetime>` in DOM). |
| Devpost Discussions (`#46262`, `#46285`) | https://zyrelyx-global-ai-hackathon.devpost.com/forum_topics | 2026-12-22 | `browser` | **High (verbatim)**. Both threads have `0 comments` (no organizer answers yet). |
| Devpost Project Gallery & Participants | https://zyrelyx-global-ai-hackathon.devpost.com/project-gallery | 2026-12-22 | `browser` | **High (verbatim)**. Gallery unpublished (`1,282` participants listed on `/participants`). |
| Devpost Organizer Search (`Zyrelyx`) | https://devpost.com/hackathons?organization=Zyrelyx | 2026-12-22 | `browser` | **High (verified)**. `1` active hackathon, `0` ended hackathons — confirms inaugural Zyrelyx Devpost event. |
| Adaption Labs App & Marketing Site | https://adaptionlabs.ai/app & https://adaptionlabs.ai/ | 2026-12-22 | `browser` | **Medium-High**. `/app` is login-gated (`noindex, nofollow`, bundle load timed out); `/pricing` returns 404. |
| Adaption Labs Public API Docs & GitHub | https://docs.adaptionlabs.ai/ & https://github.com/adaptionlabs/adaption-api-docs | 2026-12-22 | `browser` + `search_web` | **High**. Publicly readable without login; verified `pip install adaption` (`0.0.1`), base URL `https://api.prod.adaptionlabs.ai/api/v1`, and 3 API pillars. |
| Comparable Devpost Multi-Agent Winners | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners) | 2026-12-22 | `search_web` | **Medium**. Secondary summary via `search_web` (no direct Zyrelyx prior winners exist). |
