from __future__ import annotations

import os
import re
from collections import defaultdict
from typing import Any, Iterable

import pytest
import requests

# ====== 可配置项（通过环境变量覆盖） ======
BASE = os.getenv("GATEWAY_BASE", "https://api.arih04x.fun")
TOKEN = os.getenv("GATEWAY_TOKEN", "")

# openai / claude / all
MODE = os.getenv("GATEWAY_MODE", "all")

# chat 测试参数
MAX_TOKENS = 32
TIMEOUT = 30

# OpenAI 兼容测试筛选
OPENAI_INCLUDE_REGEX = r"(gpt|deepseek|gemini|qwen|qwq|kimi|qvq|codeqwen|claude)"
OPENAI_EXCLUDE_REGEX = r"(embedding|rerank|imagen|image|tts|realtime|ocr)"

# Claude Messages 候选模型
CLAUDE_CANDIDATES = [
    "claude-3-5-haiku-20241022",
    "claude-3-5-sonnet-20240620",
    "claude-3-5-sonnet-20241022",
    "claude-3-7-sonnet-20250219",
    "claude-haiku-4-5-20251001",
    "claude-opus-4-1-20250805",
    "claude-opus-4-20250514",
    "claude-opus-4-5",
    "claude-opus-4-6",
    "claude-sonnet-4-20250514",
    "claude-sonnet-4-6",
]

# ====== 输出颜色 ======
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"


def ok(msg: str) -> None:
    print(f"{GREEN}[成功]{RESET} {msg}")


def fail(msg: str) -> None:
    print(f"{RED}[失败]{RESET} {msg}")


def info(msg: str) -> None:
    print(f"{CYAN}{msg}{RESET}")


def warn(msg: str) -> None:
    print(f"{YELLOW}{msg}{RESET}")


def headers_openai(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def headers_claude(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
    }


def short_text(text: str, limit: int = 400) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[:limit] + " ..."


def _require_token() -> str:
    if TOKEN:
        return TOKEN
    raise RuntimeError("Missing GATEWAY_TOKEN. Set it before running gateway integration checks.")


def model_family(name: str) -> str:
    lower = name.lower()
    if lower.startswith("claude"):
        return "claude"
    if lower.startswith("gpt"):
        return "gpt"
    if lower.startswith("deepseek"):
        return "deepseek"
    if lower.startswith("gemini"):
        return "gemini"
    if lower.startswith("qwen") or lower.startswith("qwq") or "codeqwen" in lower:
        return "qwen"
    if lower.startswith("kimi"):
        return "kimi"
    if lower.startswith("qvq"):
        return "qvq"
    return "other"


def collect_openai_candidates(
    models: Iterable[str],
    include_regex: str = OPENAI_INCLUDE_REGEX,
    exclude_regex: str = OPENAI_EXCLUDE_REGEX,
) -> list[str]:
    include_re = re.compile(include_regex, re.I)
    exclude_re = re.compile(exclude_regex, re.I)
    return [model for model in models if include_re.search(model) and not exclude_re.search(model)]


def get_models(token: str) -> list[str]:
    url = f"{BASE}/v1/models"
    resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    return [item["id"] for item in data.get("data", []) if "id" in item]


def _probe_openai_model(model: str, token: str) -> tuple[bool, str]:
    url = f"{BASE}/v1/chat/completions"
    body: dict[str, Any] = {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "messages": [
            {"role": "user", "content": "Reply with: OpenAI Chat OK"}
        ],
    }
    try:
        resp = requests.post(url, headers=headers_openai(token), json=body, timeout=TIMEOUT)
        if resp.status_code == 200:
            return True, "HTTP 200"
        return False, f"HTTP {resp.status_code} | {short_text(resp.text)}"
    except Exception as e:
        return False, repr(e)


def _probe_claude_model(model: str, token: str) -> tuple[bool, str]:
    url = f"{BASE}/v1/messages"
    body: dict[str, Any] = {
        "model": model,
        "max_tokens": 64,
        "messages": [
            {"role": "user", "content": "Reply with: Claude Messages OK"}
        ],
    }
    try:
        resp = requests.post(url, headers=headers_claude(token), json=body, timeout=TIMEOUT)
        if resp.status_code == 200:
            return True, "HTTP 200"
        return False, f"HTTP {resp.status_code} | {short_text(resp.text)}"
    except Exception as e:
        return False, repr(e)


def _probe_claude_count_tokens(model: str, token: str) -> tuple[bool, str]:
    url = f"{BASE}/v1/messages/count_tokens"
    body: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "user", "content": "Hello from token count test"}
        ],
    }
    try:
        resp = requests.post(url, headers=headers_claude(token), json=body, timeout=TIMEOUT)
        if resp.status_code == 200:
            return True, short_text(resp.text)
        return False, f"HTTP {resp.status_code} | {short_text(resp.text)}"
    except Exception as e:
        return False, repr(e)


def run_openai_tests() -> None:
    info("========== OpenAI Compatible Tests ==========")
    token = _require_token()
    models = get_models(token)
    candidates = collect_openai_candidates(models)

    print(f"模型总数: {len(models)}")
    print(f"待测试数: {len(candidates)}")
    print()

    grouped: dict[str, list[str]] = defaultdict(list)
    for m in candidates:
        grouped[model_family(m)].append(m)

    success: list[str] = []
    failed: list[tuple[str, str]] = []

    for family in sorted(grouped.keys()):
        info(f"--- {family.upper()} ---")
        for model in grouped[family]:
            print(f"正在测试: {model}")
            passed, detail = _probe_openai_model(model, token)
            if passed:
                ok(model)
                success.append(model)
            else:
                fail(model)
                print(detail)
                failed.append((model, detail))
            print()

    info("========== OpenAI 测试汇总 ==========")
    print("成功模型：")
    for m in success:
        print("  ", m)

    print("\n失败模型：")
    for m, _ in failed:
        print("  ", m)


def run_claude_tests() -> None:
    info("========== Claude Messages Tests ==========")
    token = _require_token()
    success: list[str] = []
    failed: list[tuple[str, str]] = []

    for model in CLAUDE_CANDIDATES:
        print(f"正在测试: {model}")
        passed, detail = _probe_claude_model(model, token)
        if passed:
            ok(model)
            success.append(model)
        else:
            fail(model)
            print(detail)
            failed.append((model, detail))
        print()

    info("========== Claude Messages 汇总 ==========")
    print("成功模型：")
    for m in success:
        print("  ", m)

    print("\n失败模型：")
    for m, _ in failed:
        print("  ", m)

    print()
    if success:
        first_model = success[0]
        info(f"额外测试 count_tokens: {first_model}")
        passed, detail = _probe_claude_count_tokens(first_model, token)
        if passed:
            ok(f"/v1/messages/count_tokens 可用: {first_model}")
            print(detail)
        else:
            fail(f"/v1/messages/count_tokens 不可用: {first_model}")
            print(detail)
    else:
        warn("没有成功的 Claude 模型，跳过 count_tokens 测试。")


def main() -> None:
    print("=" * 50)
    print(f"BASE = {BASE}")
    print(f"MODE = {MODE}")
    print("=" * 50)
    print()

    if MODE in ("openai", "all"):
        run_openai_tests()
        print()

    if MODE in ("claude", "all"):
        run_claude_tests()


def _skip_if_no_integration_flag() -> None:
    if os.getenv("RUN_GATEWAY_INTEGRATION") != "1":
        pytest.skip("Set RUN_GATEWAY_INTEGRATION=1 to run gateway integration tests.")


def test_model_family_mapping() -> None:
    assert model_family("claude-sonnet-4-6") == "claude"
    assert model_family("gpt-4o-mini") == "gpt"
    assert model_family("deepseek-chat") == "deepseek"
    assert model_family("gemini-2.0-flash") == "gemini"
    assert model_family("qwen-max") == "qwen"
    assert model_family("qwq-plus") == "qwen"
    assert model_family("codeqwen-7b") == "qwen"
    assert model_family("kimi-k2") == "kimi"
    assert model_family("qvq-plus") == "qvq"
    assert model_family("custom-model") == "other"


def test_collect_openai_candidates_filters_non_chat_models() -> None:
    models = [
        "gpt-4o-mini",
        "text-embedding-3-large",
        "claude-sonnet-4-20250514",
        "qwen-max",
        "gemini-2.0-flash-image",
        "rerank-v1",
    ]
    candidates = collect_openai_candidates(models)
    assert candidates == ["gpt-4o-mini", "claude-sonnet-4-20250514", "qwen-max"]


def test_openai_gateway_integration_smoke() -> None:
    _skip_if_no_integration_flag()
    token = _require_token()
    models = get_models(token)
    candidates = collect_openai_candidates(models)
    if not candidates:
        pytest.skip("No OpenAI-compatible models returned by /v1/models.")
    passed, detail = _probe_openai_model(candidates[0], token)
    assert passed, detail


def test_claude_gateway_integration_smoke() -> None:
    _skip_if_no_integration_flag()
    token = _require_token()
    for model in CLAUDE_CANDIDATES:
        passed, _ = _probe_claude_model(model, token)
        if passed:
            token_ok, detail = _probe_claude_count_tokens(model, token)
            assert token_ok, detail
            return
    pytest.skip("No Claude candidate passed /v1/messages in this environment.")


if __name__ == "__main__":
    main()
