#!/usr/bin/env python3
"""ai-commit: AI-powered git commit message generator."""

import subprocess
import sys
import json
import os
import click
import urllib.request
import urllib.error

def get_staged_diff():
    """Get staged changes diff."""
    result = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True)
    if not result.stdout.strip():
        click.echo("❌ No staged changes found. Stage files with: git add <files>")
        sys.exit(1)
    return result.stdout

def get_staged_files():
    """Get list of staged files."""
    result = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True)
    return result.stdout.strip().split("\n") if result.stdout.strip() else []

def generate_commit_message(diff, files, provider="openai"):
    """Generate commit message using AI."""
    file_list = ", ".join(files[:10])
    prompt = f"""Generate a conventional commit message for these changes.

Files changed: {file_list}

Diff:
{diff[:4000]}

Rules:
- Use conventional commits format: type(scope): description
- Types: feat, fix, docs, style, refactor, test, chore, perf, ci, build
- Keep subject line under 72 characters
- Add body if changes are complex (wrap at 72 chars)
- Be specific, not generic
- Output ONLY the commit message, nothing else"""

    # Try OpenAI-compatible API
    api_base = os.environ.get("AI_COMMIT_API_BASE", "https://api.openai.com/v1")
    api_key = os.environ.get("AI_COMMIT_API_KEY", os.environ.get("OPENAI_API_KEY", ""))
    model = os.environ.get("AI_COMMIT_MODEL", "gpt-4o-mini")

    if not api_key:
        # Try Ollama fallback
        try:
            return generate_ollama(prompt, model)
        except Exception:
            click.echo("❌ No API key found. Set AI_COMMIT_API_KEY or OPENAI_API_KEY")
            click.echo("   Or install Ollama: https://ollama.ai")
            sys.exit(1)

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a git commit message generator. Output only the commit message."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 200,
        "temperature": 0.3
    }).encode()

    req = urllib.request.Request(f"{api_base}/chat/completions", data=payload, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
        return data["choices"][0]["message"]["content"].strip()

def generate_ollama(prompt, model="llama3.2"):
    """Generate using local Ollama."""
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False
    }).encode()
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
        return data["response"].strip()

@click.group()
@click.version_option(version="1.0.0")
def cli():
    """ai-commit: AI-powered git commit message generator."""
    pass

@cli.command()
@click.option("-a", "--auto", is_flag=True, help="Auto-commit with generated message")
@click.option("-e", "--edit", is_flag=True, help="Edit message before committing")
@click.option("-p", "--provider", default="auto", type=click.Choice(["openai", "ollama", "auto"]), help="AI provider")
def generate(auto, edit, provider):
    """Generate commit message from staged changes."""
    diff = get_staged_diff()
    files = get_staged_files()

    click.echo(f"📝 Analyzing {len(files)} staged file(s)...")
    click.echo(f"   Files: {', '.join(files[:5])}")
    if len(files) > 5:
        click.echo(f"   ... and {len(files) - 5} more")

    with click.spinner("🤖 Generating commit message..."):
        try:
            message = generate_commit_message(diff, files, provider)
        except Exception as e:
            click.echo(f"\n❌ Error: {e}")
            sys.exit(1)

    # Clean up message
    message = message.strip().strip('"').strip("'")
    if message.startswith("```"):
        message = message.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    click.echo(f"\n{'='*50}")
    click.echo(click.style(message, fg="green"))
    click.echo(f"{'='*50}\n")

    if auto:
        subprocess.run(["git", "commit", "-m", message])
        click.echo("✅ Committed!")
    elif edit:
        edited = click.edit(message)
        if edited:
            subprocess.run(["git", "commit", "-m", edited.strip()])
            click.echo("✅ Committed!")
        else:
            click.echo("❌ Cancelled.")
    else:
        if click.confirm("Use this commit message?"):
            subprocess.run(["git", "commit", "-m", message])
            click.echo("✅ Committed!")
        else:
            click.echo("❌ Cancelled.")

@cli.command()
def setup():
    """Show setup instructions."""
    click.echo("""
🤖 ai-commit Setup
===================

1. Set API key (any OpenAI-compatible provider):
   export AI_COMMIT_API_KEY="sk-..."
   export AI_COMMIT_API_BASE="https://api.openai.com/v1"  # optional
   export AI_COMMIT_MODEL="gpt-4o-mini"                   # optional

2. Or use Ollama (free, local):
   curl -fsSL https://ollama.ai/install.sh | sh
   ollama pull llama3.2

3. Usage:
   git add .
   ai-commit generate          # show message, confirm
   ai-commit generate -a       # auto-commit
   ai-commit generate -e       # edit before commit

4. Alias (optional):
   echo 'alias gc="ai-commit generate -a"' >> ~/.bashrc
""")

if __name__ == "__main__":
    cli()
