# 🤖 ai-commit

[![PyPI version](https://img.shields.io/pypi/v/ai-commit-cli.svg)](https://pypi.org/project/ai-commit-cli/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

> AI-powered git commit message generator. Stage your changes, run `ai-commit`, and let AI write perfect conventional commit messages.

## ✨ Features

- 🎯 **Conventional Commits** — Generates `type(scope): description` format
- 🔌 **Multi-Provider** — OpenAI, Ollama (free/local), any OpenAI-compatible API
- ⚡ **Auto-Commit** — Stage, generate, and commit in one command
- ✏️ **Edit Mode** — Review and edit before committing
- 🔒 **Privacy-First** — Works 100% locally with Ollama
- 📦 **Zero Config** — Works out of the box with sensible defaults

## 📦 Installation

```bash
pip install ai-commit-cli
```

Or from source:
```bash
git clone https://github.com/Farizrmd/ai-commit-cli.git
cd ai-commit-cli
pip install -e .
```

## 🚀 Quick Start

```bash
# Setup (choose one)
export AI_COMMIT_API_KEY="sk-..."     # OpenAI
# OR use Ollama (free, no API key needed)

# Stage your changes
git add .

# Generate commit message
ai-commit generate

# Auto-commit (skip confirmation)
ai-commit generate -a

# Edit before committing
ai-commit generate -e
```

## ⚙️ Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `AI_COMMIT_API_KEY` | — | API key (or use `OPENAI_API_KEY`) |
| `AI_COMMIT_API_BASE` | `https://api.openai.com/v1` | API base URL |
| `AI_COMMIT_MODEL` | `gpt-4o-mini` | Model name |

### Using Ollama (Free, Local)

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model
ollama pull llama3.2

# ai-commit auto-detects Ollama when no API key is set
ai-commit generate
```

### Using Other Providers

```bash
# Anthropic (via proxy)
export AI_COMMIT_API_BASE="https://your-proxy.com/v1"
export AI_COMMIT_API_KEY="your-key"

# Local LLM (LM Studio, vLLM, etc.)
export AI_COMMIT_API_BASE="http://localhost:1234/v1"
export AI_COMMIT_API_KEY="local"
```

## 📖 Examples

```bash
# Simple feature
$ ai-commit generate
feat(auth): add JWT token refresh mechanism

# Bug fix
$ ai-commit generate
fix(api): handle null response in user endpoint

# Documentation
$ ai-commit generate
docs(readme): add installation instructions for Windows

# Complex changes (with body)
$ ai-commit generate
refactor(database): migrate from SQLite to PostgreSQL

- Replace sqlite3 with psycopg2
- Add connection pooling
- Update migration scripts
- Add database URL configuration
```

## 🪝 Git Hook (Auto-generate on commit)

```bash
# Install as prepare-commit-msg hook
cat > .git/hooks/prepare-commit-msg << 'EOF'
#!/bin/bash
if [ -z "$2" ]; then
    ai-commit generate -a
fi
EOF
chmod +x .git/hooks/prepare-commit-msg
```

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`ai-commit generate -a`)
4. Push to branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.
