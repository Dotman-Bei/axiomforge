# Prior Art & Competitive Landscape — Zyrelyx Global AI Hackathon

- **Fetched:** 2026-12-22 (live read-only browser check on Devpost + `search_web` survey of comparable Devpost multi-agent winners)

---

## 1. Zyrelyx Historical Events & Current Gallery

- **Past Zyrelyx Hackathons on Devpost:** **None.**  
  Verified via live browser checks on:
  - `https://devpost.com/hackathons?organization=Zyrelyx` -> `Showing 1 hackathon` (only this Dec 2026 event)
  - `https://devpost.com/hackathons?organization=Zyrelyx&status[]=ended` -> `Showing 0 hackathons` (`No hackathons found.`)
  - `https://devpost.com/hackathons?search=Zyrelyx` -> `Showing 1 hackathon`
- **Current Event Project Gallery (`https://zyrelyx-global-ai-hackathon.devpost.com/project-gallery`):**  
  Unpublished as of 2026-12-22. Verbatim notice:  
  `The hackathon managers haven't published this gallery yet, but hang tight!`
- **Implication:** Because there is no prior Zyrelyx winner cohort to benchmark against, `idea-forge` should anchor strictly on the **verbatim judging rubric** (`35% Architecture / 25% Innovation / 25% Utility & Scalability / 15% Execution & Demo`), the judge profiles (McKinsey Associate Partner + AI Product Managers/Leaders), and recent Devpost multi-agent engineering winners below.

---

## 2. Comparable Devpost Multi-Agent & Autonomous AI Winners (2025–2026)

Representative winners from recent architecture-focused Devpost agent hackathons (notably the **Agent Development Kit Hackathon with Google Cloud**, which shares Zyrelyx's emphasis on deployed multi-agent orchestration over prompt wrappers):

| Project | Award / Event | One-Liner | Stack / Pattern | Source |
|---|---|---|---|---|
| **SalesShortcut** | Grand Prize — Agent Development Kit Hackathon with Google Cloud | Multi-agent AI SDR automating lead generation, account research, proposal drafting, and tailored outreach (later grew into a commercial product). | Multi-agent orchestration (Google ADK), web research + outreach tool pipelines | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **Bleach** | Top Winner — Google ADK Hackathon | Visual open-source AI agent builder allowing developers to describe agents in plain English, edit graphs visually, and test live. | Visual graph editor + Google ADK runtime + instant sandbox testing | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **Particle Physics Agent** | Top Winner — Google ADK Hackathon | Domain-verifiable physics agent converting natural language into validated Feynman diagrams checked against real physical laws. | Multi-agent + symbolic/deterministic physics verification layer | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **Voltaros** | Featured Winner — Google ADK Hackathon | Autonomous chaos-engineering agent that stress-tests Kubernetes (GKE) services via targeted pod crashes and latency injection. | Multi-agent control loop + Kubernetes/GKE operational tool execution | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **TradeSage AI** | Top Winner — Google ADK Hackathon | Multi-agent financial hypothesis evaluation platform with specialized research/verification sub-agents. | Google ADK, Agent Engine, Cloud Run, Vertex AI | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **GreenOps** | Featured Winner — Google ADK Hackathon | Agentic cloud infrastructure optimizer targeting compute efficiency and carbon emission reduction. | Cloud telemetry tools + autonomous optimization workflows | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **Energy Agent AI** | Top Winner — Google ADK Hackathon | Multi-agent operational orchestration platform for energy customer management workflows. | Multi-agent routing + enterprise workflow state | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |
| **Edu.AI** | Top Winner — Google ADK Hackathon | Multi-agent education platform (essay evaluation, personalized study plans, interdisciplinary mock exams). | Specialized evaluator/planner agents + structured outputs | Devpost (`Agent Development Kit Hackathon with Google Cloud` winners gallery via `search_web`) |

---

## 3. Signal & Anti-Pattern Synthesis for Step 0 (`idea-forge`)

- **What Wins This Rubric (35% Architecture + 25% Innovation + 25% Utility + 15% Demo):**
  - **Deterministic verification / guardrails around stochastic agents:** Projects like *Particle Physics Agent* and *Voltaros* stand out because agents interact with real state/verifiers (symbolic validators, live infra, structured execution traces, retry/checkpoint recovery) rather than free-form text generation.
  - **Visible execution traces & failure recovery:** Judges evaluate asynchronously via live link + 2–4 min video + public repo; making multi-agent routing, tool calls, latency, retries, and guardrails **directly inspectable in the live UI** hits both the 35% Architecture and 15% Execution & Demo criteria simultaneously.
  - **Enterprise/developer operational wedge:** Two of the three named judges are AI Product Leaders/PMs and one is a McKinsey Associate Partner — clear ROI, security/guardrail readiness, and realistic production scalability carry heavy weight (25% Utility & Scalability).
- **Saturated Clichés Explicitly Penalized by Zyrelyx Overview:**
  - Single-prompt chat wrappers over a generic LLM API
  - Static mockups, slide decks, or hardcoded fake agent traces (explicitly disqualifiable under Integrity rules)
  - Generic "AI SDR / study assistant / PDF Q&A" clones without novel orchestration, stateful recovery, or verifiable tool execution
