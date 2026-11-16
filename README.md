# Harvey Local Multi-Product AI Sales Agent

<p align="center">
  <img src="docs/brand/sellbird-wordmark.svg" alt="Harvey / Sellbird" width="280">
</p>

<p align="center">
  <strong>Fully Local, Zero-Cost, Multi-Product B2B AI Sales Agent</strong><br>
  Powered by Ollama, Qwen3 open weights, FastAPI, and SQLite. 100% silicon-local inference.
</p>

<p align="center">
  <img alt="Zero LLM Cost" src="https://img.shields.io/badge/Cost-%240.00%20(Zero%20LLM%20Cost)-success">
  <img alt="Local AI" src="https://img.shields.io/badge/Inference-Ollama%20%2B%20Qwen3-blue">
  <img alt="Offline Tested" src="https://img.shields.io/badge/Offline%20Test-100%25%20Verified%20(8%2F8)-brightgreen">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white">
  <img alt="License: Apache 2.0 / MIT" src="https://img.shields.io/badge/License-Apache%202.0%20%2F%20MIT-blue">
</p>

---

## 1. Project Overview & Zero-Cost Compliance

**Harvey Local AI Sales Agent** is an open-source, local AI sales intelligence platform for B2B technology companies.

This repository forks and extends the open-source Harvey/Sellbird sales engine to operate under a **Strict Zero-Cost Local AI Constraint**:
- **NO OpenAI API** (`api.openai.com`)
- **NO Anthropic API** (`api.anthropic.com`)
- **NO Claude Code / Codex subscription**
- **NO Google Gemini / Vertex AI**
- **NO Per-token billing or cloud inference endpoints**
- **NO Paid prospecting or enrichment services** (Apollo, Clearbit, ZoomInfo)

All AI intelligence, embeddings, prospect research, scoring, and sequence generation run **strictly on your local machine** using open-weight models via **Ollama**. After initial model download, the entire application operates seamlessly with **zero internet connection**.

---

## 2. Key Capabilities

| Capability | Description |
| :--- | :--- |
| **Multi-Product Portfolios** | Supports independent product catalogs with discrete ICPs, buyer personas, acute problem statements, and pricing tiers. |
| **Local Semantic Matching** | Scikit-Learn TF-IDF and cosine similarity rank and match incoming prospects to the best product fit. |
| **Hardware Awareness** | Automatically detects host CPU cores, RAM, and NVIDIA GPU VRAM, recommending optimal model sizing (`qwen3:8b` vs `qwen3.5:4b`). |
| **8 Core Sales Workflows** | Complete pipeline from company profiling to ICP generation, prospect research, signal detection, problem statements, Harvey 35–55 word outreach, scoring, and reply classification. |
| **Offline Task Queue** | If local inference is stopped, tasks are safely enqueued in SQLite WAL storage with zero data loss and no silent cloud fallbacks. |
| **Active Network Guard** | Acceptance test suite with socket interception mathematically verifying zero non-localhost outbound requests. |

---

## 3. High-Level Architecture

```mermaid
flowchart TD
    subgraph UI["Presentation Layer"]
        Web["Web Dashboard (http://localhost:8000)"]
        CLI["Harvey CLI (python3 -m harvey)"]
    end

    subgraph Core["Local Orchestration (FastAPI)"]
        Workflows["8 Core AI Sales Workflows"]
        HW["Hardware Awareness Engine"]
        Queue["Offline Task Queue & Failure Handler"]
        Embed["Semantic Vector Engine (TF-IDF / Cosine)"]
    end

    subgraph Data["Local Storage (SQLite WAL)"]
        DB[(data/harvey.db)]
        Companies["companies"]
        Products["products"]
        Prospects["prospects"]
        Logs["inference_logs"]
    end

    subgraph Inference["Local Inference Engine"]
        Ollama["Local Ollama Daemon (:11434)"]
        Model["Qwen3:8b / Qwen3.5:4b (Apache 2.0 / Qwen)"]
        GPU["NVIDIA CUDA / CPU Vector Extensions"]
    end

    UI --> Core
    Core --> Data
    Core --> Inference
    Inference --> GPU
```

---

## 4. Hardware Sizing & Adaptive Tiers

Harvey dynamically probes your system hardware at startup:

| Hardware Profile | Detected Spec | Recommended Model | Quantization | Latency |
| :--- | :--- | :--- | :--- | :--- |
| **GPU_ACCELERATED_WORKSTATION** | NVIDIA GPU $\ge$ 5GB VRAM | `qwen3:8b` | Q4_K_M GGUF | **2–12s** |
| **HIGH_RAM_CPU_WORKSTATION** | 16 GB+ System RAM (CPU) | `qwen3:8b` | Q4_K_M GGUF | **15–35s** |
| **STANDARD_LAPTOP** | 8 GB – 16 GB System RAM | `qwen3.5:4b` | Q4_K_M GGUF | **10–25s** |
| **LOW_MEMORY_LAPTOP** | < 8 GB System RAM | `qwen3.5:4b` (ctx=2048) | Q4_K_M GGUF | **20–45s** |

---

## 5. Enterprise Multi-Product Showcase: AetherOS Systems

Harvey comes pre-seeded with a realistic enterprise B2B company portfolio:

- **Aether Shield Enterprise** (\$24,000/yr): Real-time API security gateway and compliance sentinel targeting CISOs, VPs of Security, and Compliance Directors facing SOC2 Type II and PCI-DSS audits.
- **Aether Mock & Hub** (\$499/mo): Collaborative API contract mocking and developer workspace targeting QA Directors and Lead Architects bottlenecked by staging environment drift.
- **Aether DocuGen** (\$199/mo): Automated SDK generator and interactive documentation portal targeting DevRel Leads and Technical Writers with stale documentation.

---

## 6. Quickstart Guide

### 1. Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com) installed and running locally

### 2. Download Open-Weight Models
```bash
# Recommended for workstations with dedicated GPU:
ollama pull qwen3:8b

# Or for standard laptops:
ollama pull qwen3.5:4b
```

### 3. Install & Setup Environment
```bash
git clone https://github.com/<your-username>/harvey.git
cd harvey

# Setup Python Virtual Environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Seed Enterprise Data
```bash
python3 -m harvey seed
```

### 5. Run the Final Offline Acceptance Test
Verify that all 8 sales-agent workflows execute with 100% offline socket isolation:
```bash
python3 scripts/offline_acceptance_test.py
```

### 6. Launch the Interactive Web Dashboard
```bash
python3 -m harvey start --host 0.0.0.0 --port 8000
```
Open **http://localhost:8000** in your browser.

---

## 7. The 8 Core Workflows Verified

1. **Business Profile Generation**: Synthesizes company positioning, core competencies, and target market from local company data.
2. **Product-Specific ICP Generation**: Formulates buyer personas, qualification criteria, and pain triggers per product.
3. **Prospect Research**: Contextualizes technographics, funding rounds, and hiring signals from cached intelligence dossiers.
4. **Buying Signal Classification**: Categorizes raw market signals into structured urgency categories (`SECURITY_AUDIT`, `HIRING_ENGINEERS`, `CLOUD_MIGRATION`).
5. **Acute Problem Statement**: Formulates a non-generic problem statement quantifying the cost of inaction.
6. **Personalised Outreach Generation**: Generates 3-touch cold email sequences strictly respecting the **Harvey 35–55 Word Rule**.
7. **Multi-Factor Prospect Scoring**: 100-point qualification scorecard assigning prospects to priority tiers (`P1` Urgent to `P4` Unqualified).
8. **Inbound Reply Classification**: Categorizes incoming prospect replies across 8 intent classes (`INTERESTED`, `OBJECTION`, `QUESTION`, `TIMING_LATER`, `WRONG_PERSON`, `NOT_INTERESTED`, `UNSUBSCRIBE`, `COMPLIANCE_LEGAL`).

---

## 8. Documentation Index

- [Architecture & Data Flow Documentation](docs/LOCAL_AI_ARCHITECTURE.md)
- [Hardware Sizing & Model Selection Guide](docs/HARDWARE_GUIDE.md)
- [Open Source Licenses & Verification](docs/LICENSES.md)
- [Zero-Cost Compliance Statement](docs/COST_STATEMENT.md)
- [Screen-Recorded Demo Video Script](docs/DEMO_SCRIPT.md)
- [Step-by-Step Setup Guide](docs/SETUP.md)
- [Final Offline Acceptance Test Report](docs/OFFLINE_TEST_REPORT.md)

---

## 9. License

This project is licensed under the **Apache License 2.0** and **MIT License** for open-source components. All underlying models (`Qwen3`, `Qwen3.5`) carry permissive open-source licenses allowing free commercial use.
