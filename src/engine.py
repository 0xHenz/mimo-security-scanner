"""Core Security Scanner engine using MiMo reasoning."""
import json
import requests
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AnalysisResult:
    findings: list[dict] = field(default_factory=list)
    summary: str = ""
    confidence: float = 0.0
    metadata: dict = field(default_factory=dict)


class SecurityScannerEngine:
    """Main engine for Security Scanner powered by MiMo reasoning models."""

    def __init__(self, model: str = "mimo-7b-rl", api_base: str = "http://localhost:8000/v1"):
        self.model = model
        self.api_base = api_base.rstrip("/")
        self.session = requests.Session()

    def analyze(self, input_data: str, context: str = "") -> AnalysisResult:
        """Run analysis on input data using MiMo reasoning."""
        prompt = self._build_prompt(input_data, context)
        response = self._call_model(prompt)
        return self._parse_result(response)

    def _build_prompt(self, input_data: str, context: str) -> str:
        return f"""Analyze the following input and provide structured findings.

Context: {context or 'General analysis'}

Input:
{input_data}

Provide your analysis as JSON with fields: findings[], summary, confidence (0-1)."""

    def _call_model(self, prompt: str) -> str:
        response = self.session.post(
            f"{self.api_base}/chat/completions",
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "max_tokens": 4096,
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    def _parse_result(self, response: str) -> AnalysisResult:
        try:
            data = json.loads(response)
            return AnalysisResult(
                findings=data.get("findings", []),
                summary=data.get("summary", ""),
                confidence=float(data.get("confidence", 0.5)),
            )
        except (json.JSONDecodeError, KeyError):
            return AnalysisResult(summary=response[:500], confidence=0.3)
