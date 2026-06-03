# Contributing to ai-commit

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/Farizrmd/ai-commit-cli.git
cd ai-commit-cli
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/ -v
```

## Code Style

```bash
black aicommit/
ruff check aicommit/
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Ensure all tests pass
6. Submit a PR

## Commit Messages

Please use conventional commits for your own PRs!
