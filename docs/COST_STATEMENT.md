# Zero-Cost & Local Inference Compliance Statement

This document formally verifies and certifies that **Harvey Local AI Sales Agent** operates under a **Strict Zero-Cost Architecture** with zero token billing, zero cloud inference endpoints, and zero paid API dependencies.

---

## 1. Compliance Certification

| Requirement / Constraint | Audit Status | Implementation Details |
| :--- | :--- | :--- |
| **No OpenAI API** | **100% Compliant** | No `OPENAI_API_KEY` required, read, or stored. No calls to `api.openai.com`. |
| **No Anthropic API** | **100% Compliant** | No `ANTHROPIC_API_KEY` required or stored. No calls to `api.anthropic.com`. |
| **No Claude Code / Codex Subscription** | **100% Compliant** | Application is completely decoupled from subscription-based CLI agents. |
| **No Google Gemini / Vertex API** | **100% Compliant** | No Google Cloud AI dependencies or paid Gemini API keys. |
| **No Per-Token Billing or Metering** | **100% Compliant** | All model weights run on local CPU/GPU via open-source Ollama. Token cost is exactly **$0.00000**. |
| **No Paid Prospecting APIs** | **100% Compliant** | No subscriptions to Apollo, Clearbit, ZoomInfo, or Hunter.io. Permitted public web research uses local BeautifulSoup/Playwright. |
| **No Silent Cloud Fallback** | **100% Compliant** | If Ollama is offline, the system throws `OllamaUnavailableError` and queues tasks locally. It **never** redirects to a cloud endpoint. |
| **Offline Operation** | **100% Compliant** | All 8 sales-agent workflows operate with the host disconnected from the internet. Verified by active socket guard test. |

---

## 2. Total Cost of Ownership (TCO) Ledger

| Line Item | Provider / Source | Monthly Cost | Per-Request Cost | Total Incurred |
| :--- | :--- | :--- | :--- | :--- |
| **LLM Inference** | Ollama (`qwen3:8b` open weights) | \$0.00 | \$0.00 | **\$0.00** |
| **Embeddings Generation** | Scikit-Learn (TF-IDF / Cosine Vectorizer) | \$0.00 | \$0.00 | **\$0.00** |
| **Database & Storage** | SQLite 3 (Local filesystem `data/harvey.db`) | \$0.00 | \$0.00 | **\$0.00** |
| **API Backend** | FastAPI / Uvicorn (Local `.venv`) | \$0.00 | \$0.00 | **\$0.00** |
| **Dashboard UI** | HTML5/CSS3 Local Single Page Application | \$0.00 | \$0.00 | **\$0.00** |
| **External Cloud Services** | None | \$0.00 | \$0.00 | **\$0.00** |
| **TOTAL OPERATIONAL COST** | | **\$0.00 / mo** | **\$0.00 / req** | **\$0.00** |

---

## 3. Local Model Request Routing & Audit Trail

Every LLM generation passes through `harvey.local_llm.LocalLLM`, which strictly targets `http://localhost:11434/api/chat`.

### Verification Audit in SQLite Database (`data/harvey.db`):
The system maintains an immutable local audit log table `inference_logs` recording:
- `workflow_type` (e.g. `business_profile`, `product_icp`, `buying_signals`, `outreach_generation`)
- `model` (e.g. `qwen3:8b`)
- `prompt_tokens` & `completion_tokens`
- `duration_ms`
- `success` (Boolean)
- `error_message` (Null on success)

To inspect local inference audit logs at any time:
```bash
sqlite3 data/harvey.db "SELECT id, workflow_type, model, duration_ms, success, created_at FROM inference_logs ORDER BY id DESC LIMIT 10;"
```

---

## 4. Failure Handling & Offline Task Queue

If the local Ollama server is paused or stopped (`ollama stop`):
1. `LocalLLM.check_availability()` catches connection failures immediately.
2. It raises `OllamaUnavailableError` with clear diagnostic instructions (`Please run 'ollama serve' in your terminal`).
3. Failed or pending tasks are written into the SQLite `task_queue` table with status `PENDING`.
4. When Ollama resumes, pending tasks can be reprocessed via `POST /api/queue/process`.
5. Under **no circumstances** does the system attempt a cloud fallback.
