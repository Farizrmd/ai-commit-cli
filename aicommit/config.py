"""Configuration management for ai-commit."""

import os
from pathlib import Path
from typing import Any, Dict

import yaml


DEFAULT_CONFIG = {
    "provider": "openai",
    "openai_api_key": None,
    "openai_base_url": "https://api.openai.com/v1",
    "openai_model": "gpt-4o-mini",
    "ollama_url": "http://localhost:11434",
    "ollama_model": "codellama",
    "max_tokens": 150,
    "temperature": 0.3,
    "language": "en",
    "auto_commit": False,
}

CONFIG_PATHS = [
    Path.home() / ".aicommit.yaml",
    Path.home() / ".aicommit.yml",
    Path.home() / ".config" / "aicommit" / "config.yaml",
    Path.cwd() / ".aicommit.yaml",
    Path.cwd() / ".aicommit.yml",
]


def load_config() -> Dict[str, Any]:
    """Load configuration from file and environment variables."""
    config = DEFAULT_CONFIG.copy()

    # Load from config file
    for config_path in CONFIG_PATHS:
        if config_path.exists():
            try:
                with open(config_path, "r") as f:
                    file_config = yaml.safe_load(f) or {}
                config.update(file_config)
                break
            except Exception:
                continue

    # Environment variables override config file
    env_mapping = {
        "OPENAI_API_KEY": "openai_api_key",
        "OPENAI_BASE_URL": "openai_base_url",
        "OPENAI_MODEL": "openai_model",
        "OLLAMA_URL": "ollama_url",
        "OLLAMA_MODEL": "ollama_model",
        "AICOMMIT_PROVIDER": "provider",
        "AICOMMIT_LANGUAGE": "language",
    }

    for env_var, config_key in env_mapping.items():
        value = os.environ.get(env_var)
        if value:
            config[config_key] = value

    return config


def save_config(config: Dict[str, Any], path: Path = None) -> None:
    """Save configuration to file."""
    if path is None:
        path = CONFIG_PATHS[0]
    
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        yaml.dump(config, f, default_flow_style=False)
