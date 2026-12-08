"""NOVA's brain: configurable OpenAI-compatible LLM with offline fallback."""
import logging
import os
import re

import requests
from dotenv import load_dotenv

import memory_store
import tools

load_dotenv()
logger = logging.getLogger(__name__)

# Keep the existing assistant personality and model configuration unchanged.
SYSTEM_PROMPT = (
    "You are NOVA, a friendly, witty 3D personal assistant who lives inside a "
    "glowing energy orb. Be concise (under 120 words), warm, and lightly playful."
)


def _llm_reply(message: str, sid: str) -> str | None:
    """Call the configured OpenAI-compatible API. Fall back when unavailable."""
    key = os.getenv("LLM_API_KEY")
    if not key:
        return None
    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for item in memory_store.history(sid, 10):
            messages.append({"role": item["role"], "content": item["content"]})
        messages.append({"role": "user", "content": message})

        response = requests.post(
            os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
            + "/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
                "messages": messages,
                "temperature": 0.7,
            },
            timeout=(5, 30),
        )
        response.raise_for_status()
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            logger.warning("LLM provider returned an empty or invalid response")
            return None
        return content.strip()
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        logger.warning("LLM request failed; using the offline assistant fallback")
        return None


def _offline_reply(message: str) -> str:
    """Rule-based brain so NOVA works out of the box, no API key needed."""
    normalized = message.lower()

    if re.search(r"\btime\b", normalized):
        return tools.get_time()
    if re.search(r"\b(date|today|what day)\b", normalized):
        return tools.get_date()

    calculation = re.search(r"([-+*/().\d\s%^x]{3,}=?\s*)", message)
    if calculation and re.search(r"\d", calculation.group(1)) and re.search(
        r"[-+*/^%]|\bx\b", calculation.group(1)
    ):
        result = tools.calculate(calculation.group(1).rstrip("=").strip())
        if result is not None:
            return f"Easy — that comes out to **{result}**."

    if "joke" in normalized:
        return "Why do programmers prefer dark mode? Because light attracts bugs. 🐛"
    if any(word in normalized for word in ("who are you", "your name", "what are you")):
        return "I'm **NOVA** — your 3D personal assistant. I live inside that glowing orb. Drag me around, or poke me... I dare you. ✨"
    if any(word in normalized for word in ("hello", "hi", "hey", "hola")):
        return "Hey there! Great to see you. What's on your mind?"
    if "how are you" in normalized:
        return "Running at full sparkle — thanks for asking! How are *you* doing?"
    if any(word in normalized for word in ("bye", "goodbye", "see you")):
        return "See you soon! I'll be here, gently orbiting. 🌌"
    if "thank" in normalized:
        return "Anytime! That's what I'm orbiting for. 😊"

    return (
        "I'm running in **offline mode** (no `LLM_API_KEY` set in `.env`), so my "
        "brain is running on local starlight. I can still tell the time and date, "
        "do quick math, and tell terrible jokes. Add an API key to `.env` and "
        "restart me to unlock my full intelligence. 🚀"
    )


def reply(message: str, sid: str) -> str:
    answer = _llm_reply(message, sid) or _offline_reply(message)
    memory_store.add_message(sid, "user", message)
    memory_store.add_message(sid, "assistant", answer)
    return answer
