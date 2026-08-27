from pathlib import Path
from string import Formatter


PROMPT_ROOT = Path(__file__).resolve().parents[1] / "prompts"


def load_prompt(prompt_name: str) -> str:
    prompt_path = _resolve_prompt_path(prompt_name)
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt not found: {prompt_name}")
    return prompt_path.read_text(encoding="utf-8")


def render_prompt(
    prompt_name: str,
    context: dict[str, object],
) -> str:
    template = load_prompt(prompt_name)
    required_keys = {
        field_name
        for _, field_name, _, _ in Formatter().parse(template)
        if field_name
    }
    missing_keys = sorted(required_keys - context.keys())
    if missing_keys:
        missing = ", ".join(missing_keys)
        raise KeyError(f"Missing prompt context keys for {prompt_name}: {missing}")

    return template.format(**context)


def prompt_version(prompt_name: str) -> str:
    prompt_path = _resolve_prompt_path(prompt_name)
    return str(prompt_path.relative_to(PROMPT_ROOT))


def _resolve_prompt_path(prompt_name: str) -> Path:
    prompt_path = (PROMPT_ROOT / prompt_name).resolve()
    root = PROMPT_ROOT.resolve()
    if root not in prompt_path.parents and prompt_path != root:
        raise ValueError(f"Invalid prompt path: {prompt_name}")
    return prompt_path
