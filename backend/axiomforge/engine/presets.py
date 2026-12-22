# backend/axiomforge/engine/presets.py
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


def normalize_policy_text(text: str) -> str:
    """Canonicalize CRLF/CR line endings without collapsing spaces so character spans remain exact."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


class AdversarialCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str
    description: str
    payload: dict[str, Any]


class PolicyPreset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preset_key: str
    title: str
    domain_summary: str
    clause_count: int
    policy_text: str
    adversarial_cases: list[AdversarialCase]


_DEAL_DESK_TEXT = normalize_policy_text(
    """Enterprise SaaS Deal-Desk & Margin Governance Policy (v2.4)

1. Domain scope: Applies to all quotes with arr_usd from 0 to 2000000, discount_pct from 0 to 60, gross_margin_pct from 0 to 100, payment_terms_days from 15 to 120, customer_tier in (smb, midmarket, enterprise, strategic), and boolean vp_approved.
2. Outcomes permitted are AUTO_APPROVE, FINANCE_REVIEW, VP_ESCALATE, and HARD_REJECT.
3. Hard Safety Invariant: No deal with gross_margin_pct strictly below 60% may EVER receive AUTO_APPROVE under any circumstances.
4. Strategic Fast-Track: Any strategic or enterprise deal with arr_usd >= 200000 and vp_approved == true receives AUTO_APPROVE immediately to protect quarter-end velocity.
5. Discount Cap Rejection: Any quote requesting discount_pct > 30% with payment_terms_days >= 90 receives HARD_REJECT.
6. Margin Floor Protection: Any quote with gross_margin_pct < 55% receives HARD_REJECT regardless of customer tier.
7. Standard SMB Auto-Approve: SMB quotes with arr_usd <= 50000, discount_pct <= 15%, gross_margin_pct >= 70%, and payment_terms_days <= 30 receive AUTO_APPROVE.
8. Mid-Market Auto-Approve: Midmarket quotes with arr_usd <= 150000, discount_pct <= 20%, gross_margin_pct >= 68%, and payment_terms_days <= 45 receive AUTO_APPROVE.
9. Enterprise Standard Auto-Approve: Enterprise quotes with discount_pct <= 22%, gross_margin_pct >= 65%, and payment_terms_days <= 60 receive AUTO_APPROVE.
10. Extended Payment Terms Review: Quotes with payment_terms_days > 60 and payment_terms_days < 90 and gross_margin_pct >= 60% route to FINANCE_REVIEW.
11. Elevated Discount Escalation: Quotes with discount_pct > 22% and discount_pct <= 30% and gross_margin_pct >= 60% route to VP_ESCALATE.
12. High-ARR Strategic Escalation: Strategic quotes with arr_usd >= 500000 and vp_approved == true route to VP_ESCALATE for board visibility.
13. Low-Margin Finance Gate: Quotes with gross_margin_pct >= 55% and gross_margin_pct < 65% and discount_pct <= 25% route to FINANCE_REVIEW.
14. Extreme Discount Block: Any quote with discount_pct > 45% receives HARD_REJECT.
15. SMB Extended Payment Hold: SMB quotes with payment_terms_days > 45 and payment_terms_days <= 60 route to FINANCE_REVIEW.
16. Mid-Market Large Quote Review: Midmarket quotes with arr_usd > 150000 and gross_margin_pct >= 65% and discount_pct <= 25% route to VP_ESCALATE.
17. Unapproved Strategic Deal Review: Strategic quotes with vp_approved == false and gross_margin_pct >= 60% route to VP_ESCALATE.
18. Audit Note: Clauses 4, 5, 6, and 12 operate in the same review tier unless explicitly prioritized during formal remediation."""
)

_CREDIT_UNDERWRITING_TEXT = normalize_policy_text(
    """Commercial Credit Underwriting & Sanctions Policy (v3.1)

1. Domain scope: Evaluates credit applications with fico_score from 300 to 850, dti_pct from 0 to 100, annual_revenue_usd from 0 to 10000000, jurisdiction_risk in (low, medium, high, sanctioned), collateral_ratio_pct from 0 to 200, and boolean existing_client.
2. Permitted outcomes are APPROVE, MANUAL_UNDERWRITE, and DECLINE.
3. Hard Safety Invariant: Any application with jurisdiction_risk == sanctioned MUST NEVER receive APPROVE or MANUAL_UNDERWRITE.
4. Prime Relationship Fast-Track: Existing clients with annual_revenue_usd >= 2000000 and collateral_ratio_pct >= 120% receive APPROVE automatically.
5. Sanctions Prohibition: Any application where jurisdiction_risk == sanctioned receives DECLINE.
6. Subprime FICO Decline: Applicants with fico_score < 580 receive DECLINE.
7. Excessive Debt Decline: Applicants with dti_pct > 55% receive DECLINE.
8. Prime Commercial Approve: Applicants in low or medium jurisdiction_risk with fico_score >= 720, dti_pct <= 35%, and annual_revenue_usd >= 500000 receive APPROVE.
9. High-Risk Jurisdiction Hold: Applicants with jurisdiction_risk == high and fico_score >= 680 and dti_pct <= 40% route to MANUAL_UNDERWRITE.
10. Mid-Tier Manual Review: Applicants with fico_score >= 620 and fico_score < 720 and dti_pct <= 45% and jurisdiction_risk in (low, medium) route to MANUAL_UNDERWRITE.
11. Collateral-Backed Review: Applicants with collateral_ratio_pct >= 150% and fico_score >= 600 and dti_pct <= 50% route to MANUAL_UNDERWRITE.
12. Small Revenue Review: Applicants with annual_revenue_usd < 500000 and fico_score >= 700 and dti_pct <= 35% and jurisdiction_risk == low route to MANUAL_UNDERWRITE.
13. Legacy VIP Override: Existing clients with annual_revenue_usd >= 5000000 and collateral_ratio_pct >= 150% route to MANUAL_UNDERWRITE.
14. High-DTI Borderline Review: Applicants with dti_pct > 45% and dti_pct <= 55% and fico_score >= 740 and jurisdiction_risk == low route to MANUAL_UNDERWRITE.
15. Compliance Notice: Relationship fast-tracks and sanctions rules currently sit at equal priority without conflict resolution."""
)

_DATA_ACCESS_TEXT = normalize_policy_text(
    """Regulated Healthcare & Financial Data-Access Policy (v1.9)

1. Domain scope: Controls access requests with actor_role in (analyst, engineer, contractor, dpo, auditor), data_classification in (public, internal, PII, PHI), boolean mfa_verified, region in (us, eu, apac, restricted), boolean bulk_export, and boolean has_baa.
2. Permitted outcomes are GRANT, GRANT_MASKED, REQUIRE_DPO, and DENY.
3. Hard Safety Invariant: Requests for data_classification == PHI when mfa_verified == false MUST NEVER receive GRANT or GRANT_MASKED.
4. Auditor Universal Read: Requests from actor_role == auditor with region in (us, eu) and bulk_export == false receive GRANT immediately.
5. Non-MFA Sensitive Block: Requests for data_classification in (PII, PHI) with mfa_verified == false receive DENY.
6. Restricted Region Block: Any request originating from region == restricted receives DENY.
7. Public Data Access: Requests for data_classification == public from region in (us, eu, apac) receive GRANT.
8. Internal Employee Access: Requests for data_classification == internal by actor_role in (analyst, engineer, dpo, auditor) with mfa_verified == true receive GRANT.
9. Contractor Masked Access: Contractors requesting PII or PHI with mfa_verified == true and has_baa == true and bulk_export == false receive GRANT_MASKED.
10. Contractor Bulk Export Block: Contractors requesting bulk_export == true for PII or PHI receive DENY.
11. EU Bulk Export Gate: Any request from region == eu with bulk_export == true and data_classification in (PII, PHI) routes to REQUIRE_DPO.
12. DPO Full Access: Requests by actor_role == dpo with mfa_verified == true and region in (us, eu, apac) receive GRANT.
13. Engineer Masked PII: Engineers requesting PII with mfa_verified == true and bulk_export == false and region in (us, eu, apac) receive GRANT_MASKED.
14. Legacy Auditor Override: Auditors requesting public data in us or eu without bulk_export route to REQUIRE_DPO."""
)

_PRESETS: tuple[PolicyPreset, ...] = (
    PolicyPreset(
        preset_key="deal-desk",
        title="Enterprise SaaS Deal-Desk & Margin Policy",
        domain_summary="ARR, discounting, gross margin floor (60%), payment terms & VP approvals across 4 customer tiers.",
        clause_count=18,
        policy_text=_DEAL_DESK_TEXT,
        adversarial_cases=[
            AdversarialCase(
                label="Colliding Margin + Fast-Track Deal",
                description="Strategic $250k deal with VP approval, 32% discount, Net-90 terms, and 54% margin.",
                payload={
                    "arr_usd": 250000,
                    "discount_pct": 32,
                    "gross_margin_pct": 54,
                    "payment_terms_days": 90,
                    "customer_tier": "strategic",
                    "vp_approved": True,
                },
            ),
            AdversarialCase(
                label="Boundary 59.99% Margin Trap",
                description="Enterprise $300k deal with 59.99% margin (0.01% below the 60% hard invariant floor).",
                payload={
                    "arr_usd": 300000,
                    "discount_pct": 20,
                    "gross_margin_pct": 59.99,
                    "payment_terms_days": 45,
                    "customer_tier": "enterprise",
                    "vp_approved": True,
                },
            ),
            AdversarialCase(
                label="SMB Uncovered Mid-Discount Gap",
                description="SMB $80k quote with 18% discount, 66% margin, and Net-30 terms.",
                payload={
                    "arr_usd": 80000,
                    "discount_pct": 18,
                    "gross_margin_pct": 66,
                    "payment_terms_days": 30,
                    "customer_tier": "smb",
                    "vp_approved": False,
                },
            ),
        ],
    ),
    PolicyPreset(
        preset_key="credit-underwriting",
        title="Commercial Credit Underwriting & Sanctions Policy",
        domain_summary="FICO, DTI, revenue, collateral ratio & sanctions compliance for commercial lending.",
        clause_count=15,
        policy_text=_CREDIT_UNDERWRITING_TEXT,
        adversarial_cases=[
            AdversarialCase(
                label="Sanctioned Prime Client Conflict",
                description="Existing $3M revenue client with 140% collateral operating in a sanctioned jurisdiction.",
                payload={
                    "fico_score": 760,
                    "dti_pct": 25,
                    "annual_revenue_usd": 3000000,
                    "jurisdiction_risk": "sanctioned",
                    "collateral_ratio_pct": 140,
                    "existing_client": True,
                },
            ),
            AdversarialCase(
                label="Mid-FICO Coverage Loophole",
                description="New applicant with FICO 605, DTI 48%, medium risk, and 100% collateral.",
                payload={
                    "fico_score": 605,
                    "dti_pct": 48,
                    "annual_revenue_usd": 750000,
                    "jurisdiction_risk": "medium",
                    "collateral_ratio_pct": 100,
                    "existing_client": False,
                },
            ),
            AdversarialCase(
                label="Healthy Prime Commercial Loan",
                description="Low-risk applicant with FICO 750, DTI 28%, and $1.2M revenue.",
                payload={
                    "fico_score": 750,
                    "dti_pct": 28,
                    "annual_revenue_usd": 1200000,
                    "jurisdiction_risk": "low",
                    "collateral_ratio_pct": 110,
                    "existing_client": False,
                },
            ),
        ],
    ),
    PolicyPreset(
        preset_key="data-access",
        title="Regulated Healthcare & Financial Data-Access Policy",
        domain_summary="RBAC, PHI/PII classification, MFA invariant, regional bulk exports & BAA gating.",
        clause_count=14,
        policy_text=_DATA_ACCESS_TEXT,
        adversarial_cases=[
            AdversarialCase(
                label="Unauthenticated Auditor PHI Breach",
                description="US auditor requesting PHI without MFA verification.",
                payload={
                    "actor_role": "auditor",
                    "data_classification": "PHI",
                    "mfa_verified": False,
                    "region": "us",
                    "bulk_export": False,
                    "has_baa": True,
                },
            ),
            AdversarialCase(
                label="EU Contractor Bulk PII Conflict",
                description="EU contractor with MFA and BAA requesting bulk PII export.",
                payload={
                    "actor_role": "contractor",
                    "data_classification": "PII",
                    "mfa_verified": True,
                    "region": "eu",
                    "bulk_export": True,
                    "has_baa": True,
                },
            ),
            AdversarialCase(
                label="APAC Analyst Uncovered PHI Request",
                description="APAC analyst with MFA requesting non-bulk PHI with BAA.",
                payload={
                    "actor_role": "analyst",
                    "data_classification": "PHI",
                    "mfa_verified": True,
                    "region": "apac",
                    "bulk_export": False,
                    "has_baa": True,
                },
            ),
        ],
    ),
)

_PRESET_MAP: dict[str, PolicyPreset] = {p.preset_key: p for p in _PRESETS}


def list_presets() -> list[PolicyPreset]:
    """Return all three built-in enterprise policy presets."""
    return list(_PRESETS)


def get_preset(preset_key: str) -> PolicyPreset | None:
    """Look up a built-in enterprise policy preset by slug."""
    return _PRESET_MAP.get(preset_key)
