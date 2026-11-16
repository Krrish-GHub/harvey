# Screen-Recorded Demonstration Video Script (5–10 Minutes)

This script outlines the exact structure, narration, commands, and visual cues for the 5–10 minute screen-recorded walkthrough required for **EDXSO AI Engineer Intern Assignment 2 — Harvey Local Multi-Product AI Sales Agent**.

---

## Video Overview & Target Duration

- **Target Duration**: 6–8 minutes
- **Resolution**: 1920x1080 (Full HD)
- **Audio**: Clear microphone narration
- **Screen Layout**:
  - Left half: Terminal running CLI commands & local logs
  - Right half: Browser showing the Harvey Web Dashboard (`http://localhost:8000`)

---

## Scene-by-Scene Walkthrough

### Part 1: Introduction & Zero-Cost Architecture Verification (0:00 – 1:15)
- **Visual**: Show the terminal and project directory.
- **Narration**:
  > *"Hello! Today I am presenting my submission for the EDXSO AI Engineer Intern Assignment 2: Harvey Local Multi-Product AI Sales Agent.
  >
  > Our primary objective was to fork and extend Harvey into a 100% locally running, multi-product AI sales agent with strict zero-cost compliance. This means zero OpenAI, Anthropic, Gemini, or Claude Code dependencies, zero per-token billing, and zero paid prospecting endpoints.
  >
  > Everything runs directly on local hardware using Ollama for local model inference, Qwen3 open weights, SQLite for persistence, Scikit-Learn for local embeddings, and FastAPI for backend orchestration."*
- **Action**: Run the hardware inspection command:
  ```bash
  python3 -m harvey hardware
  ```
- **Callout**: Point to the detected hardware tier (`GPU_ACCELERATED_WORKSTATION`, NVIDIA RTX 3050 6GB Laptop GPU, 12 CPU cores) and the recommended model (`qwen3:8b`). Show that Ollama is running locally with open-weight models (`ollama list`).

---

### Part 2: Multi-Product Enterprise Setup & Dashboard Overview (1:15 – 2:30)
- **Visual**: Switch to browser at `http://localhost:8000`.
- **Narration**:
  > *"Unlike traditional single-product sales tools, Harvey supports enterprise multi-product portfolios. Here in the dashboard, we have seeded 'AetherOS Systems', an enterprise API lifecycle platform that offers three distinct products:
  > 1. Aether Shield Enterprise: API Security & Compliance Gateway ($24,000/yr) targeting CISOs.
  > 2. Aether Mock & Hub: Collaborative API Mocking & Dev Workspace ($499/mo) targeting Engineering Leads.
  > 3. Aether DocuGen: Automated SDK & Portal Generator ($199/mo) targeting DevRel and Technical Writers.
  >
  > Each product maintains its own isolated ICP, buyer personas, pain points, and triggers."*
- **Action**: Click through the **Products & ICP** tab in the dashboard. Show the 3 products, their price points, and their distinct buyer personas.

---

### Part 3: The 8 Core Sales-Agent Workflows Demonstration (2:30 – 5:15)
- **Visual**: Walk through the core workflows in the dashboard and terminal.

#### 1. Business Profile Generation:
- **Action**: Show the company profile generated from raw local markdown files.
- **Narration**: *"Harvey analyzes locally stored company documents to extract core competencies, target markets, and an executive positioning statement."*

#### 2. Product-Specific ICP Generation:
- **Action**: Open *Aether Shield Enterprise* ICP card.
- **Narration**: *"Notice how the ICP identifies CTO, CISO, and Head of Security Operations as key buyer titles, specifically highlighting SOC2 Type II and API data leak triggers."*

#### 3. Prospect Research & Semantic Matching:
- **Action**: Navigate to **Prospects & Research** tab. Click on *Pinnacle Wealth Tech*.
- **Narration**: *"Harvey analyzes previously downloaded intelligence for Pinnacle Wealth Tech. Our local semantic embedding engine calculates cosine similarity against all products, automatically identifying Aether Shield as a 92% match due to their upcoming SOC2 audit."*

#### 4. Buying Signal Classification:
- **Action**: Open **Signals & Scoring** tab.
- **Narration**: *"The local model classifies raw intelligence signals into structured categories like SECURITY_AUDIT and CLOUD_MIGRATION with urgency levels."*

#### 5. Acute Problem Statement:
- **Action**: Show the formulated problem statement.
- **Narration**: *"Rather than a generic pitch, Harvey crafts an acute problem statement quantifying the risk of manual API token audit delays."*

#### 6. Personalised Outreach Generation (Harvey 35–55 Word Rule):
- **Action**: Navigate to **Outreach Sequences**. Click on the draft for Elena Rostova (VP of Engineering at Pinnacle Wealth).
- **Narration**: *"Here is the generated 3-touch sequence. Notice that Email 1 strictly adheres to the Harvey Rule: between 35 and 55 words, zero fluff, one crisp value proposition, and a single low-friction call-to-action."*

#### 7. Multi-Factor Prospect Scoring:
- **Action**: Show the 100-point qualification scorecard.
- **Narration**: *"Pinnacle Wealth scores 92/100, placing them in Priority Tier P1 (Urgent Outbound)."*

#### 8. Inbound Reply Classification:
- **Action**: Open the **Reply Classifier** simulator tab. Select a sample reply: *"Sounds interesting, but we are in the middle of our Q4 freeze. Can you reach out in January?"* Click **Classify Reply**.
- **Narration**: *"Our local model immediately classifies this as TIMING_LATER with Neutral sentiment, automatically suggesting a follow-up date and objection handling response."*

---

### Part 4: Final Offline Acceptance Test (5:15 – 7:00)
- **Visual**: Terminal screen.
- **Narration**:
  > *"Now for the final and most important requirement: the Offline Acceptance Test.
  >
  > To mathematically guarantee that no external cloud APIs or paid services are contacted, we execute our test suite with an active socket guard that blocks any outbound network calls outside localhost."*
- **Action**: Run the acceptance test script:
  ```bash
  python3 scripts/offline_acceptance_test.py
  ```
- **Visual**: Show the terminal scrolling through all 8 workflows with `✓ SUCCESS`, ending with:
  ```
  Total Workflows Tested : 8
  Workflows Passed       : 8 / 8
  External API Calls     : 0 (STRICT ZERO REQUIRED)
  Final Test Result      : PASSED (100% OFFLINE ZERO-COST VERIFIED)
  ```
- **Action**: Show the generated report at `docs/OFFLINE_TEST_REPORT.md` and the SQLite local inference audit log table.
  ```bash
  sqlite3 data/harvey.db "SELECT id, workflow_type, model, duration_ms, success FROM inference_logs ORDER BY id DESC LIMIT 5;"
  ```

---

### Part 5: Conclusion & Summary (7:00 – 7:30)
- **Narration**:
  > *"In summary, we have delivered:
  > 1. A fully local, multi-product AI sales agent.
  > 2. Zero-cost compliance with open-weight Qwen3 models via Ollama.
  > 3. Automatic hardware awareness and model sizing.
  > 4. All 8 core sales-agent workflows verified offline under active network isolation.
  > 5. A responsive web dashboard, comprehensive technical documentation, and MIT/Apache-licensed dependencies.
  >
  > Thank you for reviewing this demonstration!"*
