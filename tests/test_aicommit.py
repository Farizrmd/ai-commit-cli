"""Tests for aicommit."""

import pytest
from unittest.mock import patch, MagicMock


def test_version():
    from aicommit import __version__
    assert __version__ == "1.0.0"


def test_config_defaults():
    from aicommit.config import load_config, DEFAULT_CONFIG
    with patch("aicommit.config.CONFIG_PATHS", []):
        config = load_config()
    assert config["provider"] == "openai"
    assert config["max_tokens"] == 150


def test_parse_single_response():
    from aicommit.ai_provider import _parse_response
    result = _parse_response("feat(auth): add login", 1)
    assert result == ["feat(auth): add login"]


def test_parse_multiple_responses():
    from aicommit.ai_provider import _parse_response
    content = "1. feat(auth): add login\n2. fix(auth): fix login bug\n3. chore(auth): update deps"
    result = _parse_response(content, 3)
    assert len(result) == 3
    assert "feat(auth): add login" in result


def test_build_prompt():
    from aicommit.ai_provider import _build_prompt
    prompt = _build_prompt(
        diff="+ new line",
        repo_info={"recent_commits": ["fix: something"]},
        num_suggestions=1,
        language="en",
    )
    assert "+ new line" in prompt
    assert "fix: something" in prompt


def test_build_prompt_chinese():
    from aicommit.ai_provider import _build_prompt
    prompt = _build_prompt(
        diff="+ new line",
        repo_info={},
        num_suggestions=1,
        language="zh",
    )
    assert "Chinese" in prompt
