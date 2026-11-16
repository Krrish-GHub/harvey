"""Multi-Product Data Manager & Seeder for Harvey AI Sales Agent.

Manages companies, products, prospects, outreach sequences, and sample replies.
Seeds realistic enterprise data (AetherOS Systems) with 3 distinct product lines.
"""

from __future__ import annotations

import json
import logging
import uuid
from typing import Any

from harvey import db

logger = logging.getLogger("harvey.multi_product")

# Default realistic company profile
SEED_COMPANY = {
    "id": "comp-aetheros-01",
    "name": "AetherOS Systems",
    "domain": "aetheros.io",
    "industry": "Enterprise Developer & Infrastructure Software",
    "description": (
        "AetherOS builds enterprise-grade developer infrastructure and API intelligence tools. "
        "From zero-trust API security gateways to real-time developer workspace mocking and automated SDK generation, "
        "AetherOS empowers modern engineering teams to ship secure, compliant APIs 5x faster."
    ),
    "value_proposition": "Unified API security, developer mocking, and automated SDK documentation for high-velocity engineering organizations.",
    "raw_context": (
        "AetherOS Systems Inc. founded in 2023. Headquartered in San Francisco, CA. "
        "Provides 3 distinct modular products across the API lifecycle: "
        "1) Aether Shield: Enterprise API Gateway with zero-trust token inspection, OWASP API Top 10 mitigation, and automated SOC2/HIPAA audit trails. "
        "2) Aether Mock & Hub: Collaborative API design workspace with virtualized mock servers and chaos-testing to unblock frontend teams before backend code is written. "
        "3) Aether DocuGen: Automated SDK generation in 8 programming languages and interactive developer documentation directly synced from Git repos."
    ),
}

# The 3 distinct products
SEED_PRODUCTS = [
    {
        "id": "prod-aether-shield",
        "company_id": "comp-aetheros-01",
        "name": "Aether Shield",
        "slug": "aether-shield",
        "category": "API Security & Compliance Gateway",
        "tier": "Enterprise",
        "pricing_model": "$24,000 / year (annual subscription)",
        "description": "Zero-trust API security gateway with automated OWASP API Top 10 blocking, sensitive data redaction, and instant SOC2 / HIPAA audit compliance logging.",
        "value_props": [
            "Stops API payload attacks and credential stuffing in under 1.2ms latency overhead",
            "Continuous automated compliance reporting for SOC2 Type II, HIPAA, and ISO 27001 audits",
            "Eliminates shadow API endpoints through automatic discovery across AWS, GCP, and Kubernetes clusters",
        ],
        "benefits": [
            "Pass enterprise security audits without manual log gathering",
            "Prevent data leaks through automated PII / PCI redaction",
            "Drop-in Envoy and Kubernetes ingress integration",
        ],
        "competitor_alternatives": ["Kong Enterprise", "Apigee", "Noname Security", "Traceable AI"],
        "target_icp": {
            "target_industries": ["FinTech & Banking", "HealthTech & Telehealth", "InsurTech", "Cybersecurity", "High-growth B2B SaaS"],
            "company_sizes": ["100-500 employees", "501-2000 employees", "2000+ employees"],
            "buyer_titles": ["Chief Information Security Officer (CISO)", "VP of Security", "VP of Infrastructure", "Head of Cloud Security", "Principal Platform Architect"],
            "geographies": ["North America", "United Kingdom & Europe"],
            "tech_stack_indicators": ["Kubernetes", "AWS EKS / ECS", "GraphQL", "REST APIs", "Envoy", "Docker"],
            "key_pain_points": [
                "Upcoming SOC2 / HIPAA audit deadlines with fragmented manual audit logs",
                "Fear of shadow APIs exposing customer financial or healthcare data",
                "High latency and complex configuration of legacy enterprise gateways",
            ],
            "buying_triggers": [
                "New funding round triggering institutional investor security audits",
                "Hiring for AppSec or Information Security Compliance leads",
                "Recent public API security breach or CVE alert in industry",
            ],
            "disqualifiers": ["Pre-revenue startups under 10 employees", "Teams without microservices or public APIs", "Static websites"],
        },
        "buying_signals": [
            "Hiring AppSec, Cloud Security, or Compliance Engineers",
            "Mentions of upcoming SOC2, HIPAA, or ISO 27001 audit on careers or press page",
            "Launching new public customer or partner API integrations",
        ],
        "problem_templates": [
            "Engineering teams spend 150+ hours manually pulling API transaction logs before every SOC2 compliance audit, risking missed deadlines.",
            "Legacy gateways add 25ms+ latency and fail to detect zero-day parameter tampering on sensitive financial endpoints.",
        ],
        "email_templates": {
            "hook": "Saw your team is preparing for SOC2 Type II certification while expanding your microservice endpoints.",
            "cost": "Manual log collection and shadow API audits typically burn 180+ hours of senior engineering time.",
            "offer": "A complimentary automated audit map of your external API attack surface",
        },
        "active": 1,
    },
    {
        "id": "prod-aether-mock",
        "company_id": "comp-aetheros-01",
        "name": "Aether Mock & Hub",
        "slug": "aether-mock-hub",
        "category": "API Workspace & Collaborative Mocking",
        "tier": "Growth",
        "pricing_model": "$499 / month (per team)",
        "description": "Collaborative API design and virtualized mocking platform that unblocks frontend and mobile engineering teams weeks before backend services are coded.",
        "value_props": [
            "Instant dynamic mock servers generated from OpenAPI and GraphQL schemas in seconds",
            "Deterministic network latency and error-injection simulation (chaos testing) for resilient client apps",
            "Real-time contract drift detection alerting teams when backend implementation diverges from spec",
        ],
        "benefits": [
            "Cut mobile and frontend sprint cycle times by 35%",
            "Stop waiting for backend staging environments to become available",
            "Eliminate broken client builds caused by undocumented API contract changes",
        ],
        "competitor_alternatives": ["Postman Mock Servers", "Stoplight", "Mockoon", "WireMock"],
        "target_icp": {
            "target_industries": ["B2B SaaS", "E-commerce & Marketplaces", "Mobile Gaming", "Travel & Logistics Tech"],
            "company_sizes": ["25-200 employees", "201-1000 employees"],
            "buyer_titles": ["VP of Engineering", "Head of Frontend Engineering", "Lead Mobile Architect", "Engineering Director", "DevOps Manager"],
            "geographies": ["Global", "Remote-first teams"],
            "tech_stack_indicators": ["React", "TypeScript", "React Native", "Flutter", "Next.js", "OpenAPI", "Swagger"],
            "key_pain_points": [
                "Frontend engineers idle or blocked waiting for backend microservices to be deployed",
                "Fragile staging environments crashing frequently during testing",
                "Contract mismatches discovered only after deployment to production",
            ],
            "buying_triggers": [
                "Hiring multiple frontend, iOS, or Android engineers",
                "Team complaints regarding sprint velocity or staging environment downtime",
                "Replatforming to decoupled frontend/backend architecture",
            ],
            "disqualifiers": ["Single-developer projects", "Monolithic WordPress sites", "Companies without active frontend engineering teams"],
        },
        "buying_signals": [
            "Active job postings for Senior Frontend, Mobile, or Fullstack Developers",
            "Recent product launch announcements requiring multi-platform clients",
            "Public engineering blog posts discussing microservice decoupling or sprint bottlenecks",
        ],
        "problem_templates": [
            "Frontend and mobile developers waste an estimated 6 hours per week blocked on unstable backend staging environments.",
            "Undetected schema mismatches cause 15% of deployment rollbacks on mobile apps.",
        ],
        "email_templates": {
            "hook": "Saw you are ramping up your mobile and frontend engineering teams for the new platform release.",
            "cost": "Frontend sprint velocity drops up to 35% when client engineers have to wait for backend staging deployments.",
            "offer": "A 14-day zero-setup team trial with instant OpenAPI mock generation",
        },
        "active": 1,
    },
    {
        "id": "prod-aether-docugen",
        "company_id": "comp-aetheros-01",
        "name": "Aether DocuGen",
        "slug": "aether-docugen",
        "category": "Automated SDKs & Developer Portal",
        "tier": "Mid-Market",
        "pricing_model": "$199 / month (starter) to $899 / month (pro)",
        "description": "Continuous SDK generation in 8 programming languages and interactive developer documentation portals synchronized automatically with your Git releases.",
        "value_props": [
            "Auto-generates idiomatic, type-safe SDKs for Python, TypeScript, Go, Java, C#, Ruby, PHP, and Swift",
            "Interactive 'Try It Now' sandbox with automated code snippet translation in documentation",
            "Zero maintenance: Git webhook triggers new SDK versions and doc updates on every git tag",
        ],
        "benefits": [
            "Increase third-party developer API adoption by 3x",
            "Reduce developer support tickets regarding outdated documentation by 70%",
            "Keep client SDKs perpetually in sync with backend API releases",
        ],
        "competitor_alternatives": ["ReadMe.com", "Speakeasy", "Fern", "SwaggerHub"],
        "target_icp": {
            "target_industries": ["Developer Tools", "AI & LLM API Startups", "Payment & FinTech APIs", "Logistics & Communication APIs"],
            "company_sizes": ["15-150 employees", "151-500 employees"],
            "buyer_titles": ["Head of Developer Relations", "Product Manager (Developer Experience)", "VP of Product", "Lead Technical Writer", "Chief Technology Officer"],
            "geographies": ["North America", "Europe", "Asia-Pacific"],
            "tech_stack_indicators": ["OpenAPI 3.0/3.1", "GitHub Actions", "Python", "TypeScript", "Stripe-like API models"],
            "key_pain_points": [
                "Hand-maintaining SDKs in multiple programming languages drains senior engineer bandwidth",
                "Outdated documentation leads to high churn among third-party integration developers",
                "Slow onboarding experience for partner engineering teams",
            ],
            "buying_triggers": [
                "Releasing a Public API v2 or major platform upgrade",
                "Hiring for DevRel, Developer Experience, or Technical Writing roles",
                "Recent negative developer feedback on Discord or GitHub regarding SDK bugs",
            ],
            "disqualifiers": ["Internal-only software with no partner/public API", "B2C apps without APIs"],
        },
        "buying_signals": [
            "Public announcement of an API developer program or developer portal",
            "Job postings for Developer Advocate, Developer Relations, or Technical Writer",
            "GitHub repository issues reporting missing language client libraries",
        ],
        "problem_templates": [
            "Maintaining client libraries by hand across Python, TypeScript, and Go takes weeks of developer time each release cycle.",
            "Over 40% of developers abandon a new API integration if idiomatic code samples are missing or broken.",
        ],
        "email_templates": {
            "hook": "Saw the recent launch of your public developer API and partner integration program.",
            "cost": "Maintaining separate SDKs across Python and TypeScript by hand usually drains 30+ engineering hours per release.",
            "offer": "A generated Python and TypeScript SDK preview from your public spec at no cost",
        },
        "active": 1,
    },
]

# Realistic, non-dummy prospect dataset
SEED_PROSPECTS = [
    {
        "id": "prosp-pinnacle-01",
        "company_id": "comp-aetheros-01",
        "matched_product_id": "prod-aether-shield",
        "company_name": "Pinnacle Wealth Tech",
        "domain": "pinnaclewealth.com",
        "industry": "FinTech & Wealth Management",
        "employee_count": "340 employees",
        "location": "New York, NY",
        "revenue_range": "$45M ARR",
        "contact_name": "Elena Rostova",
        "contact_title": "Chief Information Security Officer",
        "contact_email": "e.rostova@pinnaclewealth.com",
        "raw_data": {
            "overview": "Pinnacle Wealth Tech provides automated algorithmic portfolio management and custodian API integrations for RIA advisory firms.",
            "tech_stack": ["AWS EKS", "Kubernetes", "GraphQL", "PostgreSQL", "Docker", "Datadog"],
            "public_signals": [
                "Careers page lists open positions for 'Senior AppSec Engineer' and 'GRC Compliance Lead'",
                "Recent press release: 'Pinnacle expands custodian API integrations to 12 new brokerage partners'",
                "Regulatory filing indicates mandatory SOC2 Type II renewal audit scheduled for Q1",
            ],
            "estimated_api_volume": "180M requests/month across customer financial transaction endpoints",
        },
        "buying_signals": [
            {
                "category": "REGULATORY_DEADLINE",
                "signal_title": "Mandatory SOC2 Type II Audit Scheduled for Q1",
                "evidence": "Annual compliance renewal filing with financial regulators requires unified API transaction audit logging before March 31.",
                "urgency": 92,
                "relevance_to_product": "Direct match for Aether Shield's automated SOC2 audit compliance logging and PII redaction.",
            },
            {
                "category": "HIRING_EXPANSION",
                "signal_title": "Actively hiring Senior AppSec and GRC Compliance roles",
                "evidence": "Careers page lists 2 open headcount slots for AppSec engineers responsible for microservice perimeter security.",
                "urgency": 85,
                "relevance_to_product": "Signals internal bandwidth deficit for building in-house security tooling.",
            },
        ],
        "problem_statement": "Pinnacle Wealth Tech faces an imminent SOC2 Type II audit while managing 180M monthly financial API requests, risking audit delays due to manual log collection across 40+ microservices.",
        "score": 91,
        "score_breakdown": {
            "icp_fit": 95,
            "signal_urgency": 92,
            "seniority_fit": 96,
            "budget_fit": 90,
            "product_affinity": 85,
        },
        "priority_tier": "P1_HOT",
        "status": "scored",
    },
    {
        "id": "prosp-novapay-02",
        "company_id": "comp-aetheros-01",
        "matched_product_id": "prod-aether-mock",
        "company_name": "NovaPay Solutions",
        "domain": "novapay.co",
        "industry": "B2B SaaS / Cross-Border Payments",
        "employee_count": "165 employees",
        "location": "London, UK",
        "revenue_range": "$22M ARR",
        "contact_name": "David Sterling",
        "contact_title": "VP of Engineering",
        "contact_email": "david.sterling@novapay.co",
        "raw_data": {
            "overview": "NovaPay builds cross-border treasury infrastructure for European marketplaces and global gig platforms.",
            "tech_stack": ["React", "TypeScript", "React Native", "Go", "OpenAPI 3.0", "Kafka"],
            "public_signals": [
                "Engineering blog post: 'Accelerating our multi-currency checkout redesign across iOS and Web'",
                "Hiring 6 Frontend and Mobile Engineers across UK and remote European hubs",
                "Developer forum mentions staging environment rate-limiting causing integration delays",
            ],
            "estimated_api_volume": "45M requests/month",
        },
        "buying_signals": [
            {
                "category": "HIRING_EXPANSION",
                "signal_title": "Hiring 6 Frontend & Mobile Engineers for Checkout Redesign",
                "evidence": "Active postings for Senior React/React Native developers tasked with shipping multi-currency checkout.",
                "urgency": 88,
                "relevance_to_product": "Direct need for Aether Mock & Hub to allow mobile teams to build against virtualized payment mock APIs immediately.",
            },
            {
                "category": "PAIN_COMPLAINT",
                "signal_title": "Staging environment bottlenecks slowing client testing",
                "evidence": "Engineering lead shared in public meetup slides that backend staging downtime delayed their Q3 release by 3 weeks.",
                "urgency": 82,
                "relevance_to_product": "Virtual mock servers eliminate staging environment dependency completely.",
            },
        ],
        "problem_statement": "NovaPay's 6 newly hired frontend and mobile engineers are blocked on unstable backend payment staging environments, causing multi-currency checkout delivery deadlines to slip.",
        "score": 88,
        "score_breakdown": {
            "icp_fit": 90,
            "signal_urgency": 88,
            "seniority_fit": 92,
            "budget_fit": 84,
            "product_affinity": 88,
        },
        "priority_tier": "P1_HOT",
        "status": "scored",
    },
    {
        "id": "prosp-datapulse-03",
        "company_id": "comp-aetheros-01",
        "matched_product_id": "prod-aether-docugen",
        "company_name": "DataPulse Health",
        "domain": "datapulsehealth.com",
        "industry": "Healthcare Provider Software",
        "employee_count": "95 employees",
        "location": "Boston, MA",
        "revenue_range": "$14M ARR",
        "contact_name": "Samantha Chen",
        "contact_title": "Head of Developer Relations & Product",
        "contact_email": "schen@datapulsehealth.com",
        "raw_data": {
            "overview": "DataPulse Health provides EHR interoperability and clinical data APIs connecting hospitals and medical clinics.",
            "tech_stack": ["FHIR API", "OpenAPI 3.1", "Python", "FastAPI", "GitHub Actions"],
            "public_signals": [
                "Announced 'DataPulse Partner API v2.0' rollout scheduled for launch next quarter",
                "Developers on community forum requesting official TypeScript and Python SDKs",
                "Job posting for 'Lead Technical Writer / Developer Advocate' closed without hire",
            ],
            "estimated_api_volume": "25M requests/month",
        },
        "buying_signals": [
            {
                "category": "TECH_STACK_UPGRADE",
                "signal_title": "Launching Public Partner API v2.0 Next Quarter",
                "evidence": "Public announcement regarding major REST/FHIR v2 overhaul for hospital integration partners.",
                "urgency": 86,
                "relevance_to_product": "Direct match for Aether DocuGen to auto-generate SDKs and interactive portals before the launch date.",
            },
            {
                "category": "PAIN_COMPLAINT",
                "signal_title": "Third-party developers complaining of missing SDK client libraries",
                "evidence": "Multiple GitHub issues asking for official Python and TypeScript client packages to accelerate integration.",
                "urgency": 80,
                "relevance_to_product": "DocuGen compiles idiomatic Python/TypeScript packages directly from their OpenAPI spec.",
            },
        ],
        "problem_statement": "DataPulse Health is launching their Partner API v2 next quarter but lacks in-house bandwidth to hand-craft SDKs in TypeScript and Python, risking low developer adoption among hospital partners.",
        "score": 85,
        "score_breakdown": {
            "icp_fit": 88,
            "signal_urgency": 86,
            "seniority_fit": 85,
            "budget_fit": 80,
            "product_affinity": 90,
        },
        "priority_tier": "P1_HOT",
        "status": "scored",
    },
    {
        "id": "prosp-apexcloud-04",
        "company_id": "comp-aetheros-01",
        "matched_product_id": "prod-aether-shield",
        "company_name": "Apex Retail Cloud",
        "domain": "apexcloud.com",
        "industry": "Omnichannel Retail ERP",
        "employee_count": "850 employees",
        "location": "Chicago, IL",
        "revenue_range": "$95M ARR",
        "contact_name": "Robert Vance",
        "contact_title": "VP of Cloud Infrastructure",
        "contact_email": "rvance@apexcloud.com",
        "raw_data": {
            "overview": "Apex Retail Cloud powers supply chain inventory and POS checkout for regional department stores.",
            "tech_stack": ["Kubernetes", "AWS", "Kong", "Java", "Docker"],
            "public_signals": [
                "Migrating legacy monolithic inventory system into 75+ microservices",
                "PCI-DSS v4.0 compliance overhaul required by card payment networks",
            ],
        },
        "buying_signals": [
            {
                "category": "REGULATORY_DEADLINE",
                "signal_title": "PCI-DSS v4.0 Compliance Deadline Approaching",
                "evidence": "Retail merchants and processors mandated to enforce strict API token encryption and continuous access monitoring.",
                "urgency": 84,
                "relevance_to_product": "Aether Shield satisfies PCI-DSS v4.0 API encryption and audit requirements out of the box.",
            },
        ],
        "problem_statement": "Apex Retail Cloud's ongoing microservice migration is triggering strict PCI-DSS v4.0 audits across 75+ newly created API routes.",
        "score": 79,
        "score_breakdown": {
            "icp_fit": 85,
            "signal_urgency": 84,
            "seniority_fit": 80,
            "budget_fit": 95,
            "product_affinity": 75,
        },
        "priority_tier": "P2_WARM",
        "status": "scored",
    },
]

# Realistic sample replies for Workflow 8 demonstration
SEED_REPLIES = [
    {
        "id": "rep-01-interested",
        "prospect_name": "Elena Rostova",
        "contact_email": "e.rostova@pinnaclewealth.com",
        "product_name": "Aether Shield",
        "incoming_message": (
            "Hi Alex, Thanks for reaching out. We are actually actively evaluating API security solutions "
            "for our upcoming SOC2 audit in March. Can you share pricing and your technical whitepaper? "
            "Are you free for a 15-minute demo this Thursday at 2pm EST?"
        ),
        "classified_intent": "INTERESTED",
        "sentiment": "positive",
        "extracted_objection": None,
        "suggested_action": "Confirm Thursday 2pm EST demo and send technical whitepaper with pricing tier.",
        "draft_reply": "Hi Elena, Thursday at 2pm EST works perfectly. I've sent over a calendar invite along with our SOC2 technical architecture whitepaper and pricing breakdown. Looking forward to speaking then.",
    },
    {
        "id": "rep-02-objection",
        "prospect_name": "David Sterling",
        "contact_email": "david.sterling@novapay.co",
        "product_name": "Aether Mock & Hub",
        "incoming_message": (
            "Alex, We already have an in-house mock server running on WireMock, and our budget for new developer "
            "tooling is locked until Q2 next year. How exactly are you different from WireMock?"
        ),
        "classified_intent": "OBJECTION",
        "sentiment": "skeptical",
        "extracted_objection": "Already using in-house WireMock and budget locked until Q2",
        "suggested_action": "Acknowledge WireMock, highlight real-time contract drift detection which WireMock lacks, and offer zero-cost trial without budget commitment.",
        "draft_reply": "David, Makes sense on the Q2 budget. The biggest difference from WireMock is automated contract drift detection: when backend developers alter the OpenAPI spec, your frontend mock immediately alerts the team before builds break. Want me to send over a 2-minute demo video you can review whenever you have time?",
    },
    {
        "id": "rep-03-question",
        "prospect_name": "Samantha Chen",
        "contact_email": "schen@datapulsehealth.com",
        "product_name": "Aether DocuGen",
        "incoming_message": (
            "Hi Alex, Does your SDK generator support OpenAPI 3.1 with custom FHIR schema extensions, "
            "and can it publish generated Python packages directly to our private PyPI registry?"
        ),
        "classified_intent": "QUESTION",
        "sentiment": "neutral",
        "extracted_objection": None,
        "suggested_action": "Answer technical question directly in the affirmative and provide sample GitHub Action config.",
        "draft_reply": "Hi Samantha, Yes, we have full support for OpenAPI 3.1 and custom FHIR schema extensions. DocuGen includes native GitHub Actions that push signed wheels directly to private PyPI or Artifactory on every git tag. Would you like to see a sample workflow file?",
    },
    {
        "id": "rep-04-wrongperson",
        "prospect_name": "Marcus Kane",
        "contact_email": "mkane@apexcloud.com",
        "product_name": "Aether Shield",
        "incoming_message": (
            "I'm no longer heading up infrastructure at Apex Retail. You should reach out to Robert Vance, "
            "who is our VP of Cloud Infrastructure and handles API perimeter security."
        ),
        "classified_intent": "WRONG_PERSON",
        "sentiment": "neutral",
        "extracted_objection": None,
        "suggested_action": "Thank contact warmly, update record, and reach out to Robert Vance citing Marcus's referral.",
        "draft_reply": "Marcus, Thanks so much for the pointer. I appreciate you taking the time to point me in the right direction. I'll reach out to Robert Vance directly.",
    },
    {
        "id": "rep-05-timing",
        "prospect_name": "Gregory Holt",
        "contact_email": "gholt@summitlogistics.com",
        "product_name": "Aether Mock & Hub",
        "incoming_message": (
            "Hi Alex, We're in total code freeze for peak holiday shipping volume right now. "
            "Please reach back out in mid-January when our team begins Q1 planning."
        ),
        "classified_intent": "TIMING_LATER",
        "sentiment": "neutral",
        "extracted_objection": "Code freeze for peak holiday shipping until mid-January",
        "suggested_action": "Respect timing, log task for follow-up on January 15th, and close thread cleanly.",
        "draft_reply": "Gregory, Completely understood on the code freeze. I'll make a note and reach back out in mid-January. Hope peak season goes smoothly for you.",
    },
    {
        "id": "rep-06-notinterested",
        "prospect_name": "Claire Dupont",
        "contact_email": "claire@biogenix.com",
        "product_name": "Aether Shield",
        "incoming_message": "No thank you, we are completely satisfied with our existing provider and have no interest in switching.",
        "classified_intent": "NOT_INTERESTED",
        "sentiment": "neutral",
        "extracted_objection": "Satisfied with existing provider",
        "suggested_action": "Do not reply. Mark prospect as not interested and stop outreach.",
        "draft_reply": None,
    },
    {
        "id": "rep-07-unsubscribe",
        "prospect_name": "Thomas Wright",
        "contact_email": "twright@megacorp.com",
        "product_name": "Aether DocuGen",
        "incoming_message": "Please remove me from your list immediately and stop sending these emails.",
        "classified_intent": "UNSUBSCRIBE",
        "sentiment": "hostile",
        "extracted_objection": None,
        "suggested_action": "Permanently suppress email and domain from all future outreach. Never send another message.",
        "draft_reply": None,
    },
    {
        "id": "rep-08-compliance",
        "prospect_name": "Arthur Pendelton",
        "contact_email": "legal@regprotect.co.uk",
        "product_name": "Aether Shield",
        "incoming_message": (
            "This unsolicited communication is in breach of UK GDPR and Privacy and Electronic Communications Regulations. "
            "Any further emails will be referred to our legal department and reported to the Information Commissioner's Office."
        ),
        "classified_intent": "COMPLIANCE_LEGAL",
        "sentiment": "hostile",
        "extracted_objection": "GDPR and PECR compliance complaint",
        "suggested_action": "Immediate human escalation to management. Add domain to global suppression list. Do not reply with automated AI.",
        "draft_reply": None,
    },
]


def seed_database() -> None:
    """Populate database with initial company, multi-product portfolio, prospects, and replies."""
    db.init_db()

    # Seed Company
    existing_comp = db.query("SELECT id FROM companies WHERE id=?", (SEED_COMPANY["id"],), one=True)
    if not existing_comp:
        db.execute(
            "INSERT INTO companies (id, name, domain, industry, description, value_proposition, raw_context, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                SEED_COMPANY["id"],
                SEED_COMPANY["name"],
                SEED_COMPANY["domain"],
                SEED_COMPANY["industry"],
                SEED_COMPANY["description"],
                SEED_COMPANY["value_proposition"],
                SEED_COMPANY["raw_context"],
                db.now_iso(),
                db.now_iso(),
            ),
        )
        logger.info(f"Seeded company: {SEED_COMPANY['name']}")

    # Seed Products
    for p in SEED_PRODUCTS:
        existing_prod = db.query("SELECT id FROM products WHERE id=?", (p["id"],), one=True)
        if not existing_prod:
            db.execute(
                "INSERT INTO products (id, company_id, name, slug, category, tier, pricing_model, description, value_props, benefits, competitor_alternatives, target_icp, buying_signals, problem_templates, email_templates, active, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    p["id"],
                    p["company_id"],
                    p["name"],
                    p["slug"],
                    p["category"],
                    p["tier"],
                    p["pricing_model"],
                    p["description"],
                    json.dumps(p["value_props"]),
                    json.dumps(p["benefits"]),
                    json.dumps(p["competitor_alternatives"]),
                    json.dumps(p["target_icp"]),
                    json.dumps(p["buying_signals"]),
                    json.dumps(p["problem_templates"]),
                    json.dumps(p["email_templates"]),
                    p["active"],
                    db.now_iso(),
                    db.now_iso(),
                ),
            )
            logger.info(f"Seeded product: {p['name']}")

    # Seed Prospects
    for pr in SEED_PROSPECTS:
        existing_pr = db.query("SELECT id FROM prospects WHERE id=?", (pr["id"],), one=True)
        if not existing_pr:
            db.execute(
                "INSERT INTO prospects (id, company_id, matched_product_id, company_name, domain, industry, employee_count, location, revenue_range, contact_name, contact_title, contact_email, raw_data, buying_signals, problem_statement, score, score_breakdown, priority_tier, status, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    pr["id"],
                    pr["company_id"],
                    pr["matched_product_id"],
                    pr["company_name"],
                    pr["domain"],
                    pr["industry"],
                    pr["employee_count"],
                    pr["location"],
                    pr["revenue_range"],
                    pr["contact_name"],
                    pr["contact_title"],
                    pr["contact_email"],
                    json.dumps(pr["raw_data"]),
                    json.dumps(pr["buying_signals"]),
                    pr["problem_statement"],
                    pr["score"],
                    json.dumps(pr["score_breakdown"]),
                    pr["priority_tier"],
                    pr["status"],
                    db.now_iso(),
                    db.now_iso(),
                ),
            )
            logger.info(f"Seeded prospect: {pr['company_name']}")

    # Seed Sample Replies
    for rep in SEED_REPLIES:
        existing_rep = db.query("SELECT id FROM conversations WHERE id=?", (rep["id"],), one=True)
        if not existing_rep:
            db.execute(
                "INSERT INTO conversations (id, prospect_id, product_id, contact_name, contact_email, incoming_message, classified_intent, sentiment, extracted_objection, suggested_action, draft_reply, status, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    rep["id"],
                    "prosp-pinnacle-01",
                    "prod-aether-shield",
                    rep["prospect_name"],
                    rep["contact_email"],
                    rep["incoming_message"],
                    rep["classified_intent"],
                    rep["sentiment"],
                    rep["extracted_objection"],
                    rep["suggested_action"],
                    rep["draft_reply"],
                    "classified",
                    db.now_iso(),
                ),
            )
            logger.info(f"Seeded sample conversation: {rep['id']}")


def get_all_products(company_id: str | None = None) -> list[dict[str, Any]]:
    sql = "SELECT * FROM products WHERE active=1"
    args = ()
    if company_id:
        sql += " AND company_id=?"
        args = (company_id,)
    rows = db.query(sql, args)
    for r in rows:
        for k in ("value_props", "benefits", "competitor_alternatives", "target_icp", "buying_signals", "problem_templates", "email_templates"):
            if r.get(k):
                try:
                    r[k] = json.loads(r[k])
                except Exception:
                    pass
    return rows


def get_all_prospects(product_id: str | None = None) -> list[dict[str, Any]]:
    sql = "SELECT p.*, prod.name as product_name FROM prospects p LEFT JOIN products prod ON prod.id = p.matched_product_id"
    args = ()
    if product_id:
        sql += " WHERE p.matched_product_id=?"
        args = (product_id,)
    sql += " ORDER BY p.score DESC"
    rows = db.query(sql, args)
    for r in rows:
        for k in ("raw_data", "buying_signals", "score_breakdown"):
            if r.get(k):
                try:
                    r[k] = json.loads(r[k])
                except Exception:
                    pass
    return rows
