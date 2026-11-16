# Setup & Installation Guide

This guide provides complete, reproducible step-by-step instructions to install, configure, verify, and run **Harvey Local AI Sales Agent** on your machine with **Zero Cloud LLM Costs**.

---

## 1. System Requirements

- **Operating System**: Linux (Ubuntu 22.04+, Fedora, Debian), macOS (Apple Silicon or Intel), or Windows 10/11 (WSL2 recommended).
- **Python**: Version 3.10, 3.11, or 3.12.
- **Hardware**:
  - *Standard Laptop*: 8 GB+ RAM, multi-core CPU.
  - *Accelerated Workstation (Recommended)*: NVIDIA GPU with $\ge$ 5 GB VRAM or 16 GB+ System RAM.
- **Disk Space**: ~6 GB for local model weights and Python packages.

---

## 2. Step 1: Install Ollama & Download Open-Weight Models

Harvey uses [Ollama](https://ollama.com) as its local model inference runner.

### Install Ollama:
On Linux or macOS:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Download Open-Weight Models:
For high-performance machines with $\ge$ 5 GB VRAM:
```bash
ollama pull qwen3:8b
```

For standard laptops with integrated graphics:
```bash
ollama pull qwen3.5:4b
```

Verify downloaded models:
```bash
ollama list
```

Start the Ollama daemon (if not already running as a system service):
```bash
ollama serve
```

---

## 3. Step 2: Setup Python Virtual Environment & Dependencies

From the repository root directory:

```bash
cd harvey

# Create isolated virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install all required open-source dependencies
pip install -r requirements.txt
```

---

## 4. Step 3: Seed Realistic Multi-Product Enterprise Data

Harvey comes with a pre-configured enterprise multi-product dataset for **AetherOS Systems** (featuring 3 distinct products: *Aether Shield Enterprise*, *Aether Mock & Hub*, and *Aether DocuGen*, plus 4 realistic enterprise prospects and 8 real incoming email replies):

```bash
python3 -m harvey seed
```

This initializes the local SQLite database at `data/harvey.db` in WAL mode.

---

## 5. Step 4: Run the Final Offline Acceptance Test

To execute the automated offline acceptance test that verifies all 8 core workflows under active network isolation:

```bash
python3 scripts/offline_acceptance_test.py
```

The script will:
1. Probe and display host hardware specifications.
2. Engage a strict socket guard blocking all external non-localhost network connections.
3. Sequentially execute all 8 sales-agent workflows using local Ollama inference.
4. Verify that exactly 0 external cloud calls occurred.
5. Generate the markdown report at `docs/OFFLINE_TEST_REPORT.md`.

---

## 6. Step 5: Launch the Interactive Dashboard

Start the FastAPI application and web dashboard:

```bash
python3 -m harvey start --host 0.0.0.0 --port 8000
```

Open your browser to:
```
http://localhost:8000
```

### Key Dashboard Views:
- **Overview**: System metrics, hardware tier, active model, and workflow status.
- **Products & ICP**: Manage product portfolio, view product-specific ICPs, buyer personas, and triggers.
- **Prospects & Research**: Inspect prospect dossiers, tech stacks, and synthesized research.
- **Signals & Scoring**: View detected buying signals and 5-factor qualification scores.
- **Outreach Sequences**: View generated 3-touch emails adhering to the Harvey 35–55 word rule.
- **Reply Classifier**: Interactive simulator to test incoming email replies against 8 intent classes.
- **Offline Task Queue**: Inspect queued tasks and trigger batch processing.
- **Local Telemetry & Logs**: Real-time view of local inference logs, latency, and token metrics.

---

## 7. Step 6: Performing the Offline Demonstration

To prove compliance to evaluators without network connectivity:
1. Disconnect your computer from Wi-Fi and unplug Ethernet (or disable network interface: `sudo ip link set dev <interface> down`).
2. Run `python3 scripts/offline_acceptance_test.py` or trigger workflows directly in the dashboard UI.
3. Observe that all 8 AI workflows execute smoothly using local weights, with zero network errors.
