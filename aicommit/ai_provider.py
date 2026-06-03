"""AI provider integrations for generating commit messages."""

import json
from typing import Any, Dict, List, Optional

import openai

SYSTEM_PROMPT = """You are a commit message generator. Given a git diff, generate a concise, 
well-formatted conventional commit message.

Rules:
1. Use conventional commit format: type(scope): description
2. Keep the first line under 72 characters
3. Use imperative mood ("add" not "added")
4. Do not capitalize the first letter of the description
5. No period at the end of the description
6. Add a body only if the change is complex (wrap at 72 chars)
7. Common types: feat, fix, docs, style, refactor, perf, test, build, ci, chore

Examples:
feat(auth): add JWT token refresh mechanism
fix(parser): handle edge case in JSON array parsing
docs(readme): update installation instructions
refactor(api): extract validation logic to middleware"""

SUGGESTION_PROMPT = """Generate {num} different commit message suggestions for the following diff.
Each message should be on its own line, numbered with the format:
1. type(scope): description
2. type(scope): description
...

Rules:
1. Use conventional commit format
2. Keep each first line under 72 characters
3. Use imperative mood
4. Each suggestion should be meaningfully different"""


def generate_commit_message(
    diff: str,
    repo_info: Dict[str, Any],
    config: Dict[str, Any],
    num_suggestions: int = 1,
    language: str = "en",
) -> List[str]:
    """Generate commit message(s) using the configured AI provider."""
    provider = config.get("provider", "openai")
    
    # Build the prompt
    user_prompt = _build_prompt(diff, repo_info, num_suggestions, language)
    
    if provider == "openai":
        return _generate_openai(user_prompt, config, num_suggestions)
    elif provider == "ollama":
        return _generate_ollama(user_prompt, config, num_suggestions)
    else:
        raise ValueError(f"Unknown provider: {provider}")


def _build_prompt(
    diff: str,
    repo_info: Dict[str, Any],
    num_suggestions: int,
    language: str,
) -> str:
    """Build the prompt for the AI provider."""
    parts = []
    
    # Add context
    if repo_info.get("recent_commits"):
        parts.append("Recent commit messages in this repo (match the style):")
        for msg in repo_info["recent_commits"][:3]:
            parts.append(f"  - {msg}")
        parts.append("")
    
    # Language instruction
    if language != "en":
        lang_names = {
            "zh": "Chinese", "ja": "Japanese", "ko": "Korean",
            "es": "Spanish", "fr": "French", "de": "German",
        }
        lang_name = lang_names.get(language, language)
        parts.append(f"Write the commit message in {lang_name}.")
        parts.append("")
    
    # Add diff (truncate if too long)
    max_diff_length = 8000
    truncated_diff = diff[:max_diff_length]
    if len(diff) > max_diff_length:
        truncated_diff += f"\n... (truncated, {len(diff) - max_diff_length} more chars)"
    
    parts.append("Git diff of staged changes:")
    parts.append("```")
    parts.append(truncated_diff)
    parts.append("```")
    
    return "\n".join(parts)


def _generate_openai(
    prompt: str,
    config: Dict[str, Any],
    num_suggestions: int,
) -> List[str]:
    """Generate commit message using OpenAI API."""
    api_key = config.get("openai_api_key") or config.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OpenAI API key not set. Set OPENAI_API_KEY environment variable "
            "or add openai_api_key to ~/.aicommit.yaml"
        )
    
    client = openai.OpenAI(
        api_key=api_key,
        base_url=config.get("openai_base_url", "https://api.openai.com/v1"),
    )
    
    system_msg = SYSTEM_PROMPT
    user_msg = prompt
    
    if num_suggestions > 1:
        system_msg = SUGGESTION_PROMPT.format(num=num_suggestions)
    
    response = client.chat.completions.create(
        model=config.get("openai_model", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        max_tokens=config.get("max_tokens", 200),
        temperature=config.get("temperature", 0.3),
    )
    
    content = response.choices[0].message.content.strip()
    return _parse_response(content, num_suggestions)


def _generate_ollama(
    prompt: str,
    config: Dict[str, Any],
    num_suggestions: int,
) -> List[str]:
    """Generate commit message using Ollama."""
    import httpx
    
    ollama_url = config.get("ollama_url", "http://localhost:11434")
    model = config.get("ollama_model", "codellama")
    
    system_msg = SYSTEM_PROMPT
    if num_suggestions > 1:
        system_msg = SUGGESTION_PROMPT.format(num=num_suggestions)
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {
            "temperature": config.get("temperature", 0.3),
            "num_predict": config.get("max_tokens", 200),
        },
    }
    
    try:
        with httpx.Client(timeout=60) as client:
            response = client.post(f"{ollama_url}/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.ConnectError:
        raise RuntimeError(
            f"Cannot connect to Ollama at {ollama_url}. "
            "Make sure Ollama is running: ollama serve"
        )
    
    content = data.get("message", {}).get("content", "").strip()
    return _parse_response(content, num_suggestions)


def _parse_response(content: str, num_suggestions: int) -> List[str]:
    """Parse AI response into list of commit messages."""
    if num_suggestions <= 1:
        # Single message — clean up
        msg = content.strip().strip('"').strip("'")
        # Remove markdown code fences if present
        if msg.startswith("```"):
            lines = msg.split("\n")
            msg = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        return [msg]
    
    # Multiple suggestions — parse numbered list
    messages = []
    for line in content.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Remove numbering: "1. ", "2. ", etc.
        import re
        match = re.match(r"^\d+[\.\)]\s*(.+)$", line)
        if match:
            messages.append(match.group(1).strip())
    
    return messages if messages else [content.strip()]
