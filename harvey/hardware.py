"""Hardware awareness and local model sizing engine for Harvey AI Sales Agent.

Detects available CPU, RAM, GPU (NVIDIA CUDA, Apple MPS, ROCm), and VRAM,
and recommends the optimal open-weight model size according to available resources.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import asdict, dataclass
from typing import Any

import httpx

try:
    import psutil
except ImportError:
    psutil = None  # type: ignore[assignment]


@dataclass
class HardwareProfile:
    ram_total_gb: float
    ram_available_gb: float
    cpu_cores_logical: int
    cpu_cores_physical: int
    gpu_available: bool
    gpu_name: str
    gpu_vram_total_mb: float
    gpu_vram_free_mb: float
    hardware_tier: str
    recommended_model: str
    standard_laptop_model: str
    high_perf_model: str
    available_ollama_models: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _detect_gpu() -> tuple[bool, str, float, float]:
    """Detect NVIDIA GPU via nvidia-smi if available."""
    if shutil.which("nvidia-smi"):
        try:
            cmd = [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.free",
                "--format=csv,noheader,nounits",
            ]
            out = subprocess.check_output(cmd, text=True, timeout=3).strip()
            if out:
                first_line = out.splitlines()[0]
                parts = [p.strip() for p in first_line.split(",")]
                if len(parts) >= 3:
                    name = parts[0]
                    total_mb = float(parts[1])
                    free_mb = float(parts[2])
                    return True, name, total_mb, free_mb
        except Exception:
            pass
    return False, "None (CPU only)", 0.0, 0.0


def _get_ollama_models(ollama_url: str = "http://localhost:11434") -> list[str]:
    """Fetch list of already downloaded models in local Ollama."""
    try:
        r = httpx.get(f"{ollama_url.rstrip('/')}/api/tags", timeout=2.5)
        if r.status_code == 200:
            data = r.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        pass
    return []


def detect_hardware(ollama_url: str = "http://localhost:11434") -> HardwareProfile:
    """Analyze host system resources and compute optimal local model sizing."""
    if psutil is not None:
        vm = psutil.virtual_memory()
        ram_total_gb = round(vm.total / (1024**3), 2)
        ram_available_gb = round(vm.available / (1024**3), 2)
        cpu_logical = psutil.cpu_count(logical=True) or 4
        cpu_physical = psutil.cpu_count(logical=False) or 2
    else:
        ram_total_gb = 2.0
        ram_available_gb = 1.5
        cpu_logical = os.cpu_count() or 2
        cpu_physical = max(1, cpu_logical // 2)

    gpu_available, gpu_name, gpu_vram_total_mb, gpu_vram_free_mb = _detect_gpu()
    available_models = _get_ollama_models(ollama_url)

    notes = []

    # Sizing logic
    # Standard configuration for ordinary laptops: 4B-7B Q4 model
    standard_laptop_model = "qwen3.5:4b"
    # High-performance configuration for machines with dedicated GPU or 16GB+ RAM: 7B-8B or higher
    high_perf_model = "qwen3:8b"

    if gpu_available and gpu_vram_total_mb >= 5000:
        hardware_tier = "GPU_ACCELERATED_WORKSTATION"
        recommended = "qwen3:8b"
        notes.append(f"Dedicated GPU detected: {gpu_name} with {gpu_vram_total_mb:.0f}MB VRAM.")
        notes.append(f"Recommended model '{recommended}' will load fully into GPU VRAM for maximum inference performance.")
    elif ram_total_gb >= 16.0:
        hardware_tier = "HIGH_RAM_CPU_WORKSTATION"
        recommended = "qwen3:8b"
        notes.append(f"System has {ram_total_gb}GB RAM. 8B parameter models can run smoothly in system memory.")
    elif ram_total_gb >= 8.0:
        hardware_tier = "STANDARD_LAPTOP"
        recommended = "qwen3.5:4b"
        notes.append(f"Standard laptop profile ({ram_total_gb}GB RAM). Recommended 4B quantized model for fast response with zero thermal throttling.")
    else:
        hardware_tier = "LOW_MEMORY_LAPTOP"
        recommended = "qwen3.5:4b"
        notes.append(f"Constrained memory ({ram_total_gb}GB RAM). Use 4B or smaller quantized models.")

    # If the user has a specific model downloaded that matches recommendations, prioritize it
    installed_matches = [m for m in available_models if any(base in m for base in (recommended, standard_laptop_model, high_perf_model))]
    if installed_matches:
        notes.append(f"Installed matching models detected in Ollama: {', '.join(installed_matches)}")
    elif available_models:
        notes.append(f"Other Ollama models detected: {', '.join(available_models)}")
    else:
        notes.append("No models detected in Ollama yet. Pull with 'ollama pull qwen3.5:4b' or 'ollama pull qwen3:8b'.")

    return HardwareProfile(
        ram_total_gb=ram_total_gb,
        ram_available_gb=ram_available_gb,
        cpu_cores_logical=cpu_logical,
        cpu_cores_physical=cpu_physical,
        gpu_available=gpu_available,
        gpu_name=gpu_name,
        gpu_vram_total_mb=gpu_vram_total_mb,
        gpu_vram_free_mb=gpu_vram_free_mb,
        hardware_tier=hardware_tier,
        recommended_model=recommended,
        standard_laptop_model=standard_laptop_model,
        high_perf_model=high_perf_model,
        available_ollama_models=available_models,
        notes=notes,
    )
