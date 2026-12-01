"""
title: Morse
author: Morse
author_url: https://trymorse.ai/inference
description: Private, unrestricted, and open-source inference: open-weight models, uncensored builds included, on an OpenAI-compatible API. Lists every Morse chat model and streams replies server-side.
version: 0.1.1
license: MIT
requirements: requests
"""

import os
from typing import Generator, Iterator, Union

import requests
from pydantic import BaseModel, Field


class Pipe:
    class Valves(BaseModel):
        MORSE_API_BASE_URL: str = Field(
            default="https://inference.trymorse.ai/v1",
            description="Morse API base URL.",
        )
        MORSE_API_KEY: str = Field(
            default=os.getenv("MORSE_API_KEY", ""),
            description="API key from https://console.trymorse.ai",
        )
        NAME_PREFIX: str = Field(
            default="Morse: ",
            description="Prefix shown before each model name.",
        )
        MIN_PRIVACY: str = Field(
            default="",
            description="Least private tier a request may run at: private or tee. Leave empty for the default.",
        )
        TEE_MODELS_ONLY: bool = Field(
            default=False,
            description="List only models that can run in a TEE.",
        )
        MODEL_FILTER: str = Field(
            default="",
            description="Comma-separated model ids to list. Leave empty to list all.",
        )

    def __init__(self):
        self.type = "manifold"
        self.valves = self.Valves()

    def pipes(self):
        try:
            r = requests.get(f"{self.valves.MORSE_API_BASE_URL}/models", timeout=15)
            r.raise_for_status()
            models = r.json().get("data", [])
        except Exception as e:
            return [{"id": "error", "name": f"Could not load Morse models: {e}"}]

        wanted = {m.strip() for m in self.valves.MODEL_FILTER.split(",") if m.strip()}
        result = []
        for model in models:
            if model.get("type", "chat") != "chat":
                continue
            model_id = model["id"]
            if wanted and model_id not in wanted:
                continue
            tiers = {t.get("tier") for t in model.get("tiers", [])}
            if self.valves.TEE_MODELS_ONLY and "tee" not in tiers:
                continue
            name = model.get("label") or model_id
            if "tee" in tiers:
                name = f"{name} (TEE)"
            result.append({"id": model_id, "name": f"{self.valves.NAME_PREFIX}{name}"})
        return result

    def pipe(self, body: dict, __user__: dict) -> Union[str, dict, Generator, Iterator]:
        if not self.valves.MORSE_API_KEY:
            return "Add your Morse API key in this function's Valves (get one at https://console.trymorse.ai)."

        model_id = body["model"][body["model"].find(".") + 1 :]
        payload = {**body, "model": model_id}
        if self.valves.MIN_PRIVACY:
            provider = dict(payload.get("provider") or {})
            provider["min_privacy"] = self.valves.MIN_PRIVACY
            payload["provider"] = provider

        headers = {
            "Authorization": f"Bearer {self.valves.MORSE_API_KEY}",
            "Content-Type": "application/json",
        }

        try:
            r = requests.post(
                f"{self.valves.MORSE_API_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
                stream=bool(body.get("stream", False)),
                timeout=(15, 600),
            )
            if r.status_code >= 400:
                try:
                    message = r.json().get("error", {}).get("message", r.text)
                except ValueError:
                    message = r.text
                return f"Morse error {r.status_code}: {message}"

            if body.get("stream", False):
                return r.iter_lines()
            return r.json()
        except Exception as e:
            return f"Morse error: {e}"
