"""Local Ollama Inference Engine for Harvey AI Sales Agent.

Strict zero-cost compliance: all model requests route exclusively to local Ollama.
No cloud APIs, no subscriptions, no token billing.
Logs all local model inference metrics to SQLite.
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any

import httpx

from harvey import db, hardware

logger = logging.getLogger("harvey.local_llm")


class OllamaUnavailableError(Exception):
    """Raised when the local Ollama server is offline or unreachable.
    
    Zero-Cost Rule: The system MUST NOT silently switch to any cloud API.
    """


class LocalLLM:
    def __init__(self, base_url: str | None = None, model: str | None = None):
        self.base_url = (base_url or os.getenv("OLLAMA_URL", "http://localhost:11434")).rstrip("/")
        self._model = model or os.getenv("HARVEY_MODEL") or os.getenv("OLLAMA_MODEL")
        self.timeout = float(os.getenv("HARVEY_LLM_TIMEOUT", "360"))

    def get_model(self) -> str:
        if self._model:
            return self._model
        # Auto-detect using hardware recommendations
        hw = hardware.detect_hardware(self.base_url)
        # Check if recommended model is in available models
        for cand in (hw.recommended_model, hw.standard_laptop_model, hw.high_perf_model):
            if any(cand in m for m in hw.available_ollama_models):
                self._model = cand
                return self._model
        if hw.available_ollama_models:
            self._model = hw.available_ollama_models[0]
            return self._model
        self._model = "qwen3:8b"
        return self._model

    def is_available(self) -> bool:
        """Check if local Ollama daemon is active and responding."""
        try:
            r = httpx.get(f"{self.base_url}/api/tags", timeout=2.0)
            return r.status_code == 200
        except Exception:
            return False

    def check_availability(self) -> None:
        """Raise an explicit, clear error if Ollama is unreachable. Never fall back to cloud."""
        if not self.is_available():
            raise OllamaUnavailableError(
                f"Local Ollama server is unreachable at {self.base_url}.\n"
                "In accordance with Zero-Cost Local AI constraints, cloud APIs are disabled.\n"
                "Please run 'ollama serve' in your terminal and verify downloaded models with 'ollama list'."
            )

    def queue_offline_task(self, task_type: str, payload: dict[str, Any]) -> str:
        """Queue a task for execution once Ollama is available."""
        import uuid
        task_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO task_queue (id, task_type, payload, status, created_at) VALUES (?, ?, ?, 'queued', ?)",
            (task_id, task_type, json.dumps(payload), db.now_iso()),
        )
        return task_id

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
        temperature: float = 0.2,
        workflow_type: str = "general",
        timeout: float | None = None,
    ) -> str:
        self.check_availability()
        model = self.get_model()
        call_timeout = timeout or self.timeout

        payload: dict[str, Any] = {
            "model": model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": temperature,
                "num_ctx": int(os.getenv("OLLAMA_CTX", "4096")),
                "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "1024")),
            },
        }
        # Only set format="json" if explicitly requested and model is not reasoning/thinking
        # Reasoning models (like qwen3.5, deepseek-r1) stall when grammar forces JSON at token 0
        if json_mode and os.getenv("OLLAMA_FORCE_JSON_FORMAT", "0") == "1":
            payload["format"] = "json"

        t0 = time.time()
        success = False
        error_msg = None
        prompt_tokens = len(system_prompt.split()) + len(user_prompt.split())
        completion_tokens = 0

        try:
            r = httpx.post(f"{self.base_url}/api/chat", json=payload, timeout=call_timeout)
            r.raise_for_status()
            data = r.json()
            content = data.get("message", {}).get("content", "")
            completion_tokens = len(content.split())
            success = True
            return content
        except Exception as exc:
            error_msg = str(exc)
            logger.error(f"Local Ollama inference failed: {exc}")
            raise OllamaUnavailableError(f"Local Ollama call failed on model '{model}': {exc}") from exc
        finally:
            duration_ms = round((time.time() - t0) * 1000, 2)
            try:
                db.log_inference(
                    workflow_type=workflow_type,
                    model=model,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    duration_ms=duration_ms,
                    success=success,
                    error_message=error_msg,
                )
            except Exception as log_err:
                logger.warning(f"Failed to record inference log: {log_err}")

    def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        workflow_type: str = "general",
        retries: int = 1,
    ) -> dict[str, Any]:
        """Request structured JSON from local model and extract clean dictionary."""
        prompt = user_prompt + "\n\nReturn ONLY valid JSON. Do not include markdown codeblocks or extra prose."
        last_raw = ""
        for attempt in range(retries + 1):
            raw = self.chat(
                system_prompt=system_prompt,
                user_prompt=prompt,
                json_mode=True,
                temperature=temperature,
                workflow_type=workflow_type,
            )
            last_raw = raw
            parsed = self._extract_json(raw)
            if parsed is not None:
                return parsed
        raise ValueError(f"Local model '{self.get_model()}' did not return valid JSON: {last_raw[:300]}")

    @staticmethod
    def _extract_json(text: str) -> dict[str, Any] | list[Any] | None:
        text = text.strip()
        # Remove reasoning / chain-of-thought tokens if model emits <think>...</think>
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
        # Clean markdown codeblocks
        text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
        try:
            return json.loads(text)
        except ValueError:
            pass

        # Try to locate outer brackets
        for opener, closer in (("{", "}"), ("[", "]")):
            start = text.find(opener)
            end = text.rfind(closer)
            if start != -1 and end > start:
                try:
                    return json.loads(text[start : end + 1])
                except ValueError:
                    continue
        return None


# Default shared client instance
local_llm = LocalLLM()
