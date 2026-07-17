"""
Local Ollama client for SecurePatch-Py.

This module calls the local Ollama HTTP API. It does not use any paid API.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class OllamaResponse:
    model: str
    prompt: str
    response: str
    raw: dict


class OllamaClient:
    def __init__(
        self,
        model: str = "qwen2.5-coder:1.5b",
        base_url: str = "http://localhost:11434",
        timeout: int = 180,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        num_predict: int = 700,
    ) -> OllamaResponse:
        """
        Generate a non-streaming response from Ollama.
        """

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": num_predict,
            },
        }

        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw_text = response.read().decode("utf-8")
        except urllib.error.URLError as exc:
            raise RuntimeError(
                "Could not connect to Ollama. Make sure Ollama is running and available at "
                f"{self.base_url}."
            ) from exc

        raw = json.loads(raw_text)
        generated_text = raw.get("response", "")

        return OllamaResponse(
            model=self.model,
            prompt=prompt,
            response=generated_text,
            raw=raw,
        )