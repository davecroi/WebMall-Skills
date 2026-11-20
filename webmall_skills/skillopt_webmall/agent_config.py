"""The evaluated (target) agent, imported from run_webmall_study.py.

TARGET_AGENT defaults to GLM-5.3-Flash. The C3 and C4 entry points call set_target_model() with
the config's target model (C3: model.target, C4: model), so the rollouts always run the model the
config names. Only the models in TARGET_AGENTS are accepted.
run_webmall_study.py sets the root logger to DEBUG at import time; restore the level.
Run every entry point as `python -m webmall_skills…` from the repo root.
"""
import logging

_level = logging.getLogger().level
from run_webmall_study import AGENT_GLM_53_FLASH_AX_M, AGENT_QWEN_37_FLASH_AX_M  # noqa: E402

logging.getLogger().setLevel(_level)

TARGET_AGENTS = {
    "z-ai/glm-5.3-flash": AGENT_GLM_53_FLASH_AX_M,
    "qwen/qwen3.7-flash": AGENT_QWEN_37_FLASH_AX_M,
}
DEFAULT_MODEL = "z-ai/glm-5.3-flash"
TARGET_AGENT = TARGET_AGENTS[DEFAULT_MODEL]


def set_target_model(model: str) -> None:
    """Select the target agent by OpenRouter model id; unknown ids are refused."""
    global TARGET_AGENT
    if model not in TARGET_AGENTS:
        raise SystemExit(f"no target agent for model {model!r}; known: {sorted(TARGET_AGENTS)}")
    TARGET_AGENT = TARGET_AGENTS[model]


def target_model() -> str:
    return TARGET_AGENT.chat_model_args.model_name
