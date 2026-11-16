# Hardware Awareness & Model Sizing Guide

This document explains the hardware detection engine, dynamic model selection logic, and configuration tiers implemented in **Harvey Local AI Sales Agent**.

---

## 1. Architectural Philosophy

Not every sales professional or developer runs a top-spec datacenter GPU. Harvey is designed with **Adaptive Hardware Awareness**:
1. At application launch or on demand via `harvey.hardware.detect_hardware()`, the system probes the host operating system.
2. It detects:
   - Total & Available System RAM (via `psutil.virtual_memory()`)
   - CPU Cores (Physical cores and logical hyperthreads via `psutil.cpu_count()`)
   - Dedicated GPU Availability, GPU Name, Total VRAM, and Free VRAM (via NVIDIA Management Library / `nvidia-smi`)
   - Pre-downloaded local models in Ollama (via `GET http://localhost:11434/api/tags`)
3. It categorizes the machine into one of four hardware tiers and automatically chooses or recommends the optimal open-weight model size to ensure zero out-of-memory errors and optimal inference latency.

---

## 2. Hardware Classification Matrix

| Hardware Tier | System Specifications | Recommended Model | Model Parameters | Quantization | Memory Footprint | Expected Latency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **GPU_ACCELERATED_WORKSTATION** | NVIDIA GPU with $\ge$ 5.0 GB VRAM | `qwen3:8b` | 8.2 Billion | Q4_K_M | ~4.9 GB VRAM | **2–12 sec** |
| **HIGH_RAM_CPU_WORKSTATION** | 16 GB+ System RAM, CPU only | `qwen3:8b` | 8.2 Billion | Q4_K_M | ~5.2 GB RAM | **15–35 sec** |
| **STANDARD_LAPTOP** | 8 GB – 16 GB System RAM, CPU only | `qwen3.5:4b` | 4.7 Billion | Q4_K_M | ~3.1 GB RAM | **10–25 sec** |
| **LOW_MEMORY_LAPTOP** | < 8 GB System RAM, CPU only | `qwen3.5:4b` (ctx=2048) | 4.7 Billion | Q4_K_M | ~2.6 GB RAM | **20–45 sec** |

---

## 3. Host System Telemetry (Reference Benchmark)

On our development and reference benchmarking machine, the hardware probe returns:

```json
{
  "hardware_tier": "GPU_ACCELERATED_WORKSTATION",
  "ram_total_gb": 15.38,
  "ram_available_gb": 7.62,
  "cpu_cores_logical": 12,
  "cpu_cores_physical": 8,
  "gpu_available": true,
  "gpu_name": "NVIDIA GeForce RTX 3050 6GB Laptop GPU",
  "gpu_vram_total_mb": 6144.0,
  "gpu_vram_free_mb": 5210.0,
  "recommended_model": "qwen3:8b",
  "standard_laptop_model": "qwen3.5:4b",
  "high_perf_model": "qwen3:8b",
  "available_ollama_models": [
    "qwen3.5:4b",
    "qwen2.5-coder:7b",
    "qwen3:8b"
  ],
  "notes": [
    "Dedicated GPU detected: NVIDIA GeForce RTX 3050 6GB Laptop GPU with 6144MB VRAM.",
    "Recommended model 'qwen3:8b' will load fully into GPU VRAM for maximum inference performance."
  ]
}
```

---

## 4. Model Selection & Fallback Logic

The system follows a strict, zero-cost resolution order:

1. **User Override**: If environment variable `HARVEY_MODEL` or `OLLAMA_MODEL` is set, Harvey honors it immediately.
2. **Hardware Recommendation Match**: If `recommended_model` is present in Ollama's local tags, it is selected.
3. **Available Local Fallback**: If the recommended model is not downloaded, Harvey searches available local models for standard alternatives (`qwen3:8b`, `qwen3.5:4b`, `qwen2.5-coder:7b`).
4. **Never Fall Back to Cloud**: If Ollama has no models or is unreachable, the system raises `OllamaUnavailableError`. It **never** silently falls back to OpenAI, Anthropic, Gemini, or any paid cloud endpoint.

---

## 5. Inspection CLI Command

To inspect your machine's hardware profile and recommended model anytime:

```bash
python3 -m harvey hardware
```

Or query the REST endpoint:

```bash
curl http://localhost:8000/api/hardware
```
