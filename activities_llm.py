import os
from typing import Optional

from openai import AsyncOpenAI
from temporalio import activity


# Lazy-initialized client to avoid recreating it on every activity run.
_client: Optional[AsyncOpenAI] = None
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
ALLOWED_DECISIONS = {"SCALE_UP", "SCALE_DOWN", "NO_ACTION"}


def _get_client() -> AsyncOpenAI:
    global _client

    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY must be set for the LLM activity.")
        _client = AsyncOpenAI(api_key=api_key)

    return _client


def _normalize_decision(raw: str) -> str:
    cleaned = raw.strip().upper().replace("-", "_").replace(" ", "_")
    if cleaned in ALLOWED_DECISIONS:
        return cleaned
    if "SCALE_UP" in cleaned or "UP" in cleaned:
        return "SCALE_UP"
    if "SCALE_DOWN" in cleaned or "DOWN" in cleaned:
        return "SCALE_DOWN"
    if "NO_ACTION" in cleaned or "NOACTION" in cleaned or cleaned == "NO":
        return "NO_ACTION"
    return "NO_ACTION"


@activity.defn
async def analyze_with_llm(cpu_load: int) -> str:
    """
    Ask a real GPT model to decide whether to SCALE_UP, SCALE_DOWN or take NO_ACTION
    given the current CPU load percentage.
    """
    client = _get_client()

    response = await client.chat.completions.create(
        model=DEFAULT_MODEL,
        temperature=0,
        max_tokens=5,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a Kubernetes autoscaling assistant. "
                    "Given a CPU load percentage, respond with exactly one of: "
                    "SCALE_UP, SCALE_DOWN, NO_ACTION."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"CPU load is {cpu_load}%. "
                    "If it is above 70 respond SCALE_UP, "
                    "below 30 respond SCALE_DOWN, "
                    "otherwise respond NO_ACTION. "
                    "Only return the keyword."
                ),
            },
        ],
    )

    decision = _normalize_decision(response.choices[0].message.content)

    # Guardrail: enforce deterministic thresholds if model drifts.
    if cpu_load < 30 and decision != "SCALE_DOWN":
        decision = "SCALE_DOWN"
    elif cpu_load > 70 and decision != "SCALE_UP":
        decision = "SCALE_UP"

    print(f"[LLM] CPU load {cpu_load}% -> decision {decision}")
    return decision
