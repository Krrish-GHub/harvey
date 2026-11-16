"""The 8 Core Local AI Sales Agent Workflows for Harvey.

1. Business Profile Generation from local company data.
2. Product-Specific ICP Generation.
3. Prospect Research from local data.
4. Buying-Signal Classification.
5. Problem Statement Generation.
6. Personalised Email Generation.
7. Prospect Scoring & Prioritisation.
8. Reply Classification using sample conversations.

All workflows run exclusively via LocalLLM (Ollama) with 0 external API calls.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from harvey import db
from harvey.embeddings import embedding_engine
from harvey.local_llm import local_llm

logger = logging.getLogger("harvey.workflows")


# ==============================================================================
# WORKFLOW 1: Business Profile Generation
# ==============================================================================
SYSTEM_BUSINESS_PROFILE = (
    "You are an enterprise sales strategist. You analyze raw company documents "
    "and extract a structured business intelligence profile. Never fabricate facts. "
    "Only state what is supported by the input text."
)

PROMPT_BUSINESS_PROFILE = """Analyze this company information:
Company Name: {name}
Raw Information:
{content}

Return JSON with:
- "name": company name
- "industry": primary industry
- "positioning": one sentence value proposition
- "mission": core mission statement
- "target_market": target audience summary
- "core_competencies": list of 3-5 strings
- "summary": 2-3 sentence overview of the company and what it sells
"""


def generate_business_profile(name: str, content: str) -> dict[str, Any]:
    """Workflow 1: Synthesize business profile from locally stored company information."""
    data = local_llm.chat_json(
        system_prompt=SYSTEM_BUSINESS_PROFILE,
        user_prompt=PROMPT_BUSINESS_PROFILE.format(name=name, content=content[:6000]),
        workflow_type="business_profile",
    )
    return data


# ==============================================================================
# WORKFLOW 2: Product-Specific ICP Generation
# ==============================================================================
SYSTEM_PRODUCT_ICP = (
    "You are an expert B2B product sales architect. You define high-precision Ideal Customer Profiles (ICPs) "
    "specifically tailored to a single distinct product within a multi-product portfolio. "
    "Be specific to the product's price point, technical tier, and value proposition."
)

PROMPT_PRODUCT_ICP = """Define the product-specific Ideal Customer Profile (ICP) for:
Company: {company_name}
Product Name: {product_name}
Category: {category}
Pricing / Tier: {tier} ({pricing_model})
Product Description: {description}
Key Value Propositions: {value_props}
Benefits: {benefits}
Competitor Alternatives: {competitor_alternatives}

Return JSON with:
- "target_industries": list of 3-6 specific vertical industries
- "company_sizes": list of employee ranges (e.g. ["50-200", "201-1000"])
- "buyer_titles": list of 4-6 decision-maker titles who buy this specific product
- "geographies": list of primary target regions
- "tech_stack_indicators": list of technologies or tools the prospect likely uses
- "key_pain_points": list of 3-5 acute pains solved specifically by this product
- "buying_triggers": list of 3-5 events that create immediate urgency (e.g. new compliance law, hiring spree, platform migration)
- "disqualifiers": list of 3-4 criteria that make a company a bad fit
"""


def generate_product_icp(product: dict[str, Any], company_name: str = "") -> dict[str, Any]:
    """Workflow 2: Generate product-specific ICP using local AI."""
    data = local_llm.chat_json(
        system_prompt=SYSTEM_PRODUCT_ICP,
        user_prompt=PROMPT_PRODUCT_ICP.format(
            company_name=company_name or "Our Enterprise",
            product_name=product.get("name", "Product"),
            category=product.get("category", "SaaS"),
            tier=product.get("tier", "Standard"),
            pricing_model=product.get("pricing_model", "Subscription"),
            description=product.get("description", ""),
            value_props=json.dumps(product.get("value_props", [])),
            benefits=json.dumps(product.get("benefits", [])),
            competitor_alternatives=json.dumps(product.get("competitor_alternatives", [])),
        ),
        workflow_type="product_icp",
    )
    return data


# ==============================================================================
# WORKFLOW 3: Prospect Research from Local Data
# ==============================================================================
SYSTEM_PROSPECT_RESEARCH = (
    "You are a sales intelligence researcher. You extract verified prospect facts "
    "from locally collected profile data, tech stack observations, and news snippets. "
    "Distinguish stated facts from assumptions."
)

PROMPT_PROSPECT_RESEARCH = """Analyze this prospect data:
Company: {company_name}
Domain: {domain}
Raw Data & Stored Observations:
{raw_data}

Return JSON with:
- "business_model": e.g. B2B SaaS, Marketplace, E-commerce, Healthcare Provider, etc.
- "tech_stack": list of detected tools, frameworks, and infrastructure
- "estimated_scale": employee range and market reach
- "recent_initiatives": list of recent launches, hiring initiatives, or expansions mentioned
- "operational_vulnerabilities": list of 2-3 potential bottlenecks or friction points
- "key_decision_makers": list of potential buyer roles in this organization
- "research_summary": concise 2-sentence executive summary of the prospect
"""


def research_prospect_data(company_name: str, domain: str, raw_data: str | dict) -> dict[str, Any]:
    """Workflow 3: Prospect research from previously downloaded or local data."""
    raw_text = json.dumps(raw_data) if isinstance(raw_data, dict) else str(raw_data)
    data = local_llm.chat_json(
        system_prompt=SYSTEM_PROSPECT_RESEARCH,
        user_prompt=PROMPT_PROSPECT_RESEARCH.format(
            company_name=company_name,
            domain=domain,
            raw_data=raw_text[:5000],
        ),
        workflow_type="prospect_research",
    )
    return data


# ==============================================================================
# WORKFLOW 4: Buying-Signal Classification
# ==============================================================================
SYSTEM_BUYING_SIGNALS = (
    "You are an expert sales qualification analyst. You scan prospect facts "
    "and classify concrete buying signals that indicate readiness to purchase a specific product. "
    "Every signal must quote or cite evidence from the supplied text. Score urgency from 1 to 100."
)

PROMPT_BUYING_SIGNALS = """Examine the prospect facts against the target product:
Prospect: {company_name} ({domain})
Prospect Profile: {prospect_summary}
Target Product: {product_name} ({product_description})
Product Value Props: {product_value_props}

Prospect Facts & Observations:
{facts}

Identify and classify all buying signals into these categories:
- HIRING_EXPANSION (actively hiring roles related to this problem)
- TECH_STACK_UPGRADE (adopting new tools or retiring legacy tech)
- PAIN_COMPLAINT (customer complaints, manual process bottlenecks)
- REGULATORY_DEADLINE (compliance or policy deadlines)
- LEADERSHIP_CHANGE (new executive leadership driving transformation)

Return JSON with:
- "signals": list of objects:
  - "category": one of the 5 categories above
  - "signal_title": short descriptive headline
  - "evidence": verbatim quote or specific fact from the text
  - "urgency": integer 1-100
  - "relevance_to_product": one sentence explaining why this signal matters for {product_name}
- "overall_signal_urgency": integer 1-100 representing the highest/composite urgency
- "signal_summary": 1-2 sentence overview
"""


def classify_buying_signals(
    prospect: dict[str, Any],
    product: dict[str, Any],
) -> dict[str, Any]:
    """Workflow 4: Buying-signal classification."""
    facts = prospect.get("raw_data")
    facts_str = json.dumps(facts) if isinstance(facts, dict) else str(facts or "")
    data = local_llm.chat_json(
        system_prompt=SYSTEM_BUYING_SIGNALS,
        user_prompt=PROMPT_BUYING_SIGNALS.format(
            company_name=prospect.get("company_name", ""),
            domain=prospect.get("domain", ""),
            prospect_summary=f"Industry: {prospect.get('industry', '')}, Employees: {prospect.get('employee_count', '')}, Contact: {prospect.get('contact_name', '')} ({prospect.get('contact_title', '')})",
            product_name=product.get("name", ""),
            product_description=product.get("description", ""),
            product_value_props=json.dumps(product.get("value_props", [])),
            facts=facts_str[:5000],
        ),
        workflow_type="buying_signals",
    )
    return data


# ==============================================================================
# WORKFLOW 5: Problem Statement Generation
# ==============================================================================
SYSTEM_PROBLEM_STATEMENT = (
    "You are a consultative sales engineer. You formulate clear, high-impact business problem statements "
    "linking a prospect's specific situation to a specific product solution. "
    "State what is broken, what it costs them, and why doing nothing is risky."
)

PROMPT_PROBLEM_STATEMENT = """Formulate the core problem statement for:
Prospect: {company_name} ({domain})
Role: {contact_title}
Industry: {industry}
Observed Signals & Facts: {signals}

Product Offered: {product_name}
What the product does: {product_description}
Product Value Props: {product_value_props}

Return JSON with:
- "core_problem": one clear sentence describing the acute operational or strategic bottleneck
- "quantified_cost": estimated cost of inaction (hours lost, revenue missed, risk exposure)
- "why_now": why current timing makes this urgent
- "executive_statement": 2-sentence formulation ready to use in sales communication
"""


def generate_problem_statement(
    prospect: dict[str, Any],
    product: dict[str, Any],
    signals: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Workflow 5: Problem statement generation."""
    signals_text = json.dumps(signals or prospect.get("buying_signals", []))
    data = local_llm.chat_json(
        system_prompt=SYSTEM_PROBLEM_STATEMENT,
        user_prompt=PROMPT_PROBLEM_STATEMENT.format(
            company_name=prospect.get("company_name", ""),
            domain=prospect.get("domain", ""),
            contact_title=prospect.get("contact_title", "Leader"),
            industry=prospect.get("industry", ""),
            signals=signals_text[:3000],
            product_name=product.get("name", ""),
            product_description=product.get("description", ""),
            product_value_props=json.dumps(product.get("value_props", [])),
        ),
        workflow_type="problem_statement",
    )
    return data


# ==============================================================================
# WORKFLOW 6: Personalised Email Generation
# ==============================================================================
SYSTEM_OUTREACH = (
    "You are Harvey, an expert cold email writer who writes high-converting, human, concise sales emails. "
    "Rules: SHORTER WINS. Aim for 35 to 55 words. Never exceed 75 words. "
    "Structure: 1) First name greeting, 2) The specific finding with numbers/facts, "
    "3) Plain business cost in one sentence, 4) Brief intro only if needed, 5) Low-friction yes/no ask. "
    "No dashes, no exclamation marks, no formatting, no fluff words ('hope this finds you', 'quick chat', 'reaching out'). "
    "Subject: lowercase, 2 to 4 words. Return valid JSON only."
)

PROMPT_OUTREACH = """Write a personalized 3-step outreach sequence for:
Prospect: {contact_name} ({contact_title}) at {company_name}
Specific Finding from Facts: {finding}
Problem Statement: {problem_statement}

Product: {product_name}
What we do: {product_description}
Our Low-Friction Offer: {offer}
Sender Name: {sender_name}

Return JSON with:
- "email_1":
  - "subject": lowercase, 2 to 4 words
  - "body": 35 to 55 words strictly following Harvey rules
  - "word_count": integer
  - "offer_used": description of offer
- "email_2_followup":
  - "subject": same or short reply thread subject
  - "body": 25 to 45 words bringing one new proof point without saying 'following up'
- "email_3_closing":
  - "subject": short closing loop subject
  - "body": 20 to 35 words leaving offer open with zero guilt
"""


def generate_personalized_outreach(
    prospect: dict[str, Any],
    product: dict[str, Any],
    problem_statement: str = "",
    finding: str = "",
    sender_name: str = "Alex",
) -> dict[str, Any]:
    """Workflow 6: Personalised outreach generation."""
    if not problem_statement:
        problem_statement = prospect.get("problem_statement", "")
    if not finding:
        signals = prospect.get("buying_signals", [])
        if signals and isinstance(signals, list) and len(signals) > 0:
            finding = signals[0].get("evidence") or signals[0].get("signal_title", "")
        else:
            finding = f"Expanding operations in {prospect.get('industry', 'their sector')}"

    offer = "A custom 2-page implementation plan at no cost"
    if product.get("benefits"):
        offer = f"A quick assessment of {product['benefits'][0]} at no cost"

    data = local_llm.chat_json(
        system_prompt=SYSTEM_OUTREACH,
        user_prompt=PROMPT_OUTREACH.format(
            contact_name=prospect.get("contact_name", "there"),
            contact_title=prospect.get("contact_title", "Decision Maker"),
            company_name=prospect.get("company_name", "your company"),
            finding=finding,
            problem_statement=problem_statement,
            product_name=product.get("name", "our solution"),
            product_description=product.get("description", ""),
            offer=offer,
            sender_name=sender_name,
        ),
        workflow_type="personalized_outreach",
    )
    return data


# ==============================================================================
# WORKFLOW 7: Prospect Scoring & Prioritisation
# ==============================================================================
SYSTEM_SCORING = (
    "You are a sales operations analyst scoring prospect qualification against a product ICP. "
    "Score objectively based on evidence. Never inflate scores."
)

PROMPT_SCORING = """Score this prospect against the product ICP:
Prospect:
- Company: {company_name}
- Industry: {industry}
- Employee Count: {employee_count}
- Contact: {contact_name}, {contact_title}
- Buying Signals: {signals}

Product Target ICP:
- Target Industries: {target_industries}
- Target Company Sizes: {target_sizes}
- Target Decision Maker Titles: {target_titles}
- Disqualifiers: {disqualifiers}

Score each dimension from 0 to 100:
1. "icp_fit": 0-100 (industry match, company scale, geography)
2. "signal_urgency": 0-100 (strength and recency of buying triggers)
3. "seniority_fit": 0-100 (decision authority of the contact title)
4. "budget_fit": 0-100 (likelihood of company possessing budget for this tier)
5. "product_affinity": 0-100 (alignment of current pains with product value props)

Calculate "total_score" as weighted formula:
total_score = round(0.30 * icp_fit + 0.25 * signal_urgency + 0.20 * seniority_fit + 0.15 * budget_fit + 0.10 * product_affinity)

Classify "priority_tier":
- P1_HOT if total_score >= 80
- P2_WARM if total_score between 60 and 79
- P3_NURTURE if total_score between 40 and 59
- P4_DISQUALIFIED if total_score < 40 or matches disqualifier

Return JSON with:
- "icp_fit": int
- "signal_urgency": int
- "seniority_fit": int
- "budget_fit": int
- "product_affinity": int
- "total_score": int
- "priority_tier": "P1_HOT" | "P2_WARM" | "P3_NURTURE" | "P4_DISQUALIFIED"
- "rationale": 2-sentence explanation of the score
"""


def score_prospect(prospect: dict[str, Any], product: dict[str, Any]) -> dict[str, Any]:
    """Workflow 7: Prospect scoring and prioritisation."""
    icp = product.get("target_icp", {})
    if isinstance(icp, str):
        try:
            icp = json.loads(icp)
        except Exception:
            icp = {}

    data = local_llm.chat_json(
        system_prompt=SYSTEM_SCORING,
        user_prompt=PROMPT_SCORING.format(
            company_name=prospect.get("company_name", ""),
            industry=prospect.get("industry", ""),
            employee_count=prospect.get("employee_count", "Unknown"),
            contact_name=prospect.get("contact_name", "Unknown"),
            contact_title=prospect.get("contact_title", "Unknown"),
            signals=json.dumps(prospect.get("buying_signals", []))[:1500],
            target_industries=json.dumps(icp.get("target_industries", [])),
            target_sizes=json.dumps(icp.get("company_sizes", [])),
            target_titles=json.dumps(icp.get("buyer_titles", [])),
            disqualifiers=json.dumps(icp.get("disqualifiers", [])),
        ),
        workflow_type="prospect_scoring",
    )
    return data


# ==============================================================================
# WORKFLOW 8: Reply Classification Using Sample Conversations
# ==============================================================================
SYSTEM_REPLY_CLASSIFICATION = (
    "You are an AI sales conversation handler analyzing incoming email replies from prospects. "
    "Classify intent accurately. Know when to advance, when to handle an objection, and when to stop."
)

PROMPT_REPLY_CLASSIFICATION = """Analyze this incoming email reply from a prospect:
Prospect Name: {prospect_name}
Product Offered: {product_name}
Original Context: {context}

Incoming Reply Text:
\"\"\"{reply_text}\"\"\"

Classify into EXACTLY ONE intent:
- INTERESTED: wants to learn more, meet, see demo, or asks for pricing
- OBJECTION: raises concern about budget, timing, existing vendor, or implementation
- QUESTION: asks a clarifying question about features, compatibility, or security
- WRONG_PERSON: indicates they are not the right person, may or may not suggest someone else
- TIMING_LATER: asks to reconnect in a few months, next quarter, or next year
- NOT_INTERESTED: polite or blunt rejection ("not interested", "no thanks", "pass")
- UNSUBSCRIBE: requests removal from list ("unsubscribe", "remove me", "stop emailing")
- COMPLIANCE_LEGAL: mentions legal, lawyers, spam violations, GDPR, fines, harassment

Return JSON with:
- "intent": one of the 8 intents above
- "sentiment": "positive" | "neutral" | "skeptical" | "hostile"
- "extracted_objection": specific objection phrase if present, else null
- "should_reply": boolean (False for NOT_INTERESTED, UNSUBSCRIBE, COMPLIANCE_LEGAL)
- "suggested_action": what the sales agent or human rep should do next
- "draft_response": a short, professional response (or null if should_reply is False)
"""


def classify_reply(
    reply_text: str,
    prospect_name: str = "Prospect",
    product_name: str = "Our Product",
    context: str = "",
) -> dict[str, Any]:
    """Workflow 8: Reply classification using sample conversations."""
    data = local_llm.chat_json(
        system_prompt=SYSTEM_REPLY_CLASSIFICATION,
        user_prompt=PROMPT_REPLY_CLASSIFICATION.format(
            reply_text=reply_text,
            prospect_name=prospect_name,
            product_name=product_name,
            context=context or "Cold outreach sequence",
        ),
        workflow_type="reply_classification",
    )
    return data
