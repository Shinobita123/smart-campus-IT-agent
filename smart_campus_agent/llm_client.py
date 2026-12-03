"""Small standard-library client for the optional OpenAI-compatible LLM mode."""

from __future__ import annotations

import json
import os
from pathlib import Path
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class LLMClientError(RuntimeError):
    """Raised when the configured LLM cannot return a valid action."""


def _load_project_env() -> None:
    """Load simple KEY=VALUE entries from the repository .env without overriding env."""
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.is_file():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip()
        if value.startswith(("'", '"')) and value.endswith(("'", '"')):
            value = value[1:-1]
        if name:
            os.environ.setdefault(name, value)


def _configuration() -> tuple[str, str, str, str]:
    _load_project_env()
    provider = os.getenv("LLM_PROVIDER", "golem").strip()
    base_url = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("LLM_MODEL", "").strip()
    api_key = (
        os.getenv("GOLEM_API_KEY", "").strip()
        or os.getenv("LLM_API_KEY", "").strip()
    )

    if not base_url:
        raise LLMClientError("LLM_BASE_URL is missing from the environment or .env file.")
    if not model:
        raise LLMClientError("LLM_MODEL is missing from the environment or .env file.")
    if not api_key or api_key.lower() in {
        "replace_with_your_api_key",
        "your_api_key_here",
        "your_api_key",
    }:
        raise LLMClientError("Set GOLEM_API_KEY in the local .env file before using LLM mode.")
    return provider, base_url, model, api_key


def choose_action(
    percepts: dict[str, bool | None],
    fault: str,
    actions: list[dict],
) -> dict:
    """Ask the configured model to select one currently available simulator action."""
    if not actions:
        raise LLMClientError("No available actions were supplied to the LLM.")

    provider, base_url, model, api_key = _configuration()
    action_names = [item["name"] for item in actions]
    prompt_input = {
        "diagnosed_fault": fault,
        "percepts": percepts,
        "available_actions": actions,
    }
    prompt = (
        "Choose one action for this offline network simulator. Select only an action "
        "whose name appears in available_actions. Prefer an action that repairs the "
        "diagnosed fault while considering its cost and effects. Return exactly one "
        'JSON object with this shape: {"action":"allowed_action_name"}. Do not add text.'
    )
    body = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps(prompt_input)},
            ],
        }
    ).encode("utf-8")
    request = Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    started = perf_counter()
    try:
        with urlopen(request, timeout=60) as response:
            result = json.load(response)
    except HTTPError as exc:
        raise LLMClientError(f"LLM server returned HTTP {exc.code}.") from None
    except (URLError, TimeoutError, OSError) as exc:
        reason = exc.reason if isinstance(exc, URLError) else exc
        raise LLMClientError(f"Could not reach the LLM server: {reason}.") from None
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise LLMClientError("LLM server returned an invalid JSON response.") from None

    try:
        content = result["choices"][0]["message"]["content"]
        decision = json.loads(content)
        action = decision["action"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        raise LLMClientError("LLM response did not contain the required JSON action.") from None

    if action not in action_names:
        raise LLMClientError("LLM selected an action that is not currently available.")

    return {
        "provider": provider,
        "model": model,
        "action": action,
        "prompt_input": prompt_input,
        "raw_response": content,
        "latency_ms": round((perf_counter() - started) * 1000, 2),
    }
