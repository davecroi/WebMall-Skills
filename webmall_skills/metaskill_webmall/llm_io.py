"""LLM boundary for the C4 optimizer: tag protection and call logging.

GLM-5.3-flash cannot reproduce the literal strings `<think>` / `</think>` (it returns garbage
or truncates), so they are swapped for placeholders in every prompt and restored in every reply.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from webmall_skills.metaskill_webmall.config import LLM

PROTECTED = (("<think>", "[[THINK_OPEN]]"), ("</think>", "[[THINK_CLOSE]]"))


def protect(text: str) -> str:
    for tag, placeholder in PROTECTED:
        text = text.replace(tag, placeholder)
    return text


def restore(text: str) -> str:
    for tag, placeholder in PROTECTED:
        text = text.replace(placeholder, tag)
    return text


def _append(log_path: Path, row: dict) -> None:
    row = {**row, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
    except OSError as e:
        print(f"[warning] could not write optimizer call log {log_path} ({type(e).__name__}: {e})")


def wrap_llm(raw: LLM, log_path: Path | None = None) -> LLM:
    """Protect prompts, call raw, restore the reply; log protected prompts and the raw reply."""
    def llm(system: str, user: str, stage: str) -> str:
        system, user = protect(system), protect(user)
        try:
            reply = raw(system, user, stage)
        except Exception as e:
            if log_path is not None:
                _append(Path(log_path), {"stage": stage, "system": system, "user": user,
                                         "error": f"{type(e).__name__}: {e}"})
            raise
        if log_path is not None:
            _append(Path(log_path), {"stage": stage, "system": system, "user": user,
                                     "response": reply})
        return restore(reply or "")
    return llm
