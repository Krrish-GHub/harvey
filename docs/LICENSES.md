# Open Source Software & Model Licenses

This document catalogs the exact licenses of every open-weight AI model, framework, library, and system component used in **Harvey Local AI Sales Agent**, certifying 100% permissive licensing and zero commercial royalty or token obligations.

---

## 1. Local AI Models

| Model Identifier | Parameter Count | Quantization | Creator / Maintainer | License | Commercial Use | Open Weights Repository |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Qwen3 (qwen3:8b)** | 8.2 Billion | Q4_K_M GGUF | Qwen Team (Alibaba Cloud) | **Apache 2.0 / Qwen Open License** | Allowed (Free commercial use up to 100M MAU) | [HuggingFace / Ollama](https://ollama.com/library/qwen3) |
| **Qwen3.5 (qwen3.5:4b)** | 4.7 Billion | Q4_K_M GGUF | Qwen Team (Alibaba Cloud) | **Apache 2.0 / Qwen Open License** | Allowed (Free commercial use up to 100M MAU) | [HuggingFace / Ollama](https://ollama.com/library/qwen3.5) |
| **Qwen2.5-Coder (qwen2.5-coder:7b)** | 7.6 Billion | Q4_K_M GGUF | Qwen Team (Alibaba Cloud) | **Apache 2.0** | Fully Permissive (Apache 2.0) | [HuggingFace / Ollama](https://ollama.com/library/qwen2.5-coder) |

> **License Compliance Verification**:
> None of the deployed models require cloud authentication, commercial API tokens, monthly seats, or paid licensing fees. Weights run entirely on local silicon.

---

## 2. Core Runtimes & Inference Engines

| Component | Description | License | License URL / Notice |
| :--- | :--- | :--- | :--- |
| **Ollama** | Local LLM inference server and runner (llama.cpp engine) | **MIT License** | [GitHub - ollama/ollama (MIT)](https://github.com/ollama/ollama/blob/main/LICENSE) |
| **Python 3.12** | Core programming language runtime | **PSFL (Python Software Foundation License)** | Zero-cost open standard |
| **SQLite 3** | Local database engine with Write-Ahead Logging (WAL) | **Public Domain / Blessing** | May you do good and not evil |

---

## 3. Backend & Orchestration Libraries

All libraries installed in the Python virtual environment (`.venv`) carry permissive licenses (MIT, BSD, or Apache 2.0):

| Package | Version | License | Role / Purpose |
| :--- | :--- | :--- | :--- |
| **FastAPI** | 0.115+ | **MIT** | High-performance asynchronous REST API framework |
| **Uvicorn** | 0.32+ | **BSD-3-Clause** | Lightning-fast ASGI web server |
| **Pydantic** | 2.10+ | **MIT** | Strict data validation and typing models |
| **HTTPX** | 0.28+ | **BSD-3-Clause** | Async HTTP client for local Ollama communication |
| **aiosqlite** | 0.20+ | **MIT** | Asynchronous SQLite driver for non-blocking I/O |
| **psutil** | 6.1+ | **BSD-3-Clause** | Cross-platform hardware telemetry (RAM, CPU, GPU) |
| **scikit-learn** | 1.6+ | **BSD-3-Clause** | Local vector embeddings, TF-IDF, cosine similarity |
| **NumPy** | 2.2+ | **BSD-3-Clause** | Numerical array processing for prospect scoring |
| **SciPy** | 1.15+ | **BSD-3-Clause** | Vector distance and statistical distribution routines |
| **BeautifulSoup4** | 4.12+ | **MIT** | Public HTML document parsing for local enrichment |
| **Playwright** | 1.49+ | **Apache 2.0** | Local headless browser automation for web research |

---

## 4. Frontend & User Interface

| Asset | Source | License |
| :--- | :--- | :--- |
| **Harvey Web Dashboard** | Native vanilla HTML5/ES6 + CSS Grid (No external cloud CDN) | **MIT License** |
| **Lucide Icons** | SVG inline icons | **ISC License** |
| **Inter Font Family** | System font stack fallback (`system-ui`, `-apple-system`) | **SIL Open Font License 1.1** |

---

## 5. Certification of Non-Permitted Software

The codebase has been scanned and verified to contain **NO** dependencies on:
- OpenAI (`openai` Python package)
- Anthropic (`anthropic` Python package)
- Google Cloud Vertex AI / Gemini API (`google-generativeai`)
- LangChain / LlamaIndex cloud agent subscriptions
- Apollo, ZoomInfo, Clearbit, Hunter.io, or other paid prospecting endpoints
- Any SaaS per-token metering or external telemetry services.
