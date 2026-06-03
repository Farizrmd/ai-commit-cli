"""CLI interface for ai-commit."""

import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

from aicommit import __version__
from aicommit.git_utils import get_staged_diff, get_repo_info, commit_message
from aicommit.config import load_config
from aicommit.ai_provider import generate_commit_message

console = Console()


@click.command()
@click.version_option(version=__version__, prog_name="aicommit")
@click.option("--auto", "-a", is_flag=True, help="Auto-commit without prompting")
@click.option("--dry-run", "-n", is_flag=True, help="Show message without committing")
@click.option(
    "--provider",
    "-p",
    type=click.Choice(["openai", "ollama"]),
    help="AI provider to use",
)
@click.option("--model", "-m", help="Model name to use")
@click.option("--suggest", "-s", type=int, default=1, help="Number of suggestions")
@click.option("--verbose", "-v", is_flag=True, help="Show diff analysis")
@click.option("--language", "-l", default="en", help="Language for commit message")
@click.option("--edit", "-e", is_flag=True, help="Open editor for the message")
def main(auto, dry_run, provider, model, suggest, verbose, language, edit):
    """AI-powered commit message generator."""
    config = load_config()

    # Override config with CLI options
    if provider:
        config["provider"] = provider
    if model:
        config["model"] = model

    # Get staged diff
    try:
        diff = get_staged_diff()
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)

    if not diff:
        console.print("[yellow]No staged changes found.[/yellow]")
        console.print("Stage your changes first with [bold]git add[/bold]")
        sys.exit(0)

    # Get repo info for context
    repo_info = get_repo_info()

    if verbose:
        console.print(
            Panel(
                f"[dim]{diff[:500]}{'...' if len(diff) > 500 else ''}[/dim]",
                title="📋 Staged Diff",
            )
        )
        console.print(f"[dim]Files changed: {repo_info.get('files_changed', 'N/A')}[/dim]")

    # Generate commit message(s)
    with console.status("[bold green]Generating commit message..."):
        messages = generate_commit_message(
            diff=diff,
            repo_info=repo_info,
            config=config,
            num_suggestions=suggest,
            language=language,
        )

    if not messages:
        console.print("[red]Failed to generate commit message.[/red]")
        sys.exit(1)

    # Display suggestions
    if suggest > 1:
        console.print("\n[bold]📝 Suggestions:[/bold]")
        for i, msg in enumerate(messages, 1):
            console.print(f"  [cyan]{i}.[/cyan] {msg}")
        choice = Prompt.ask(
            "Select message",
            choices=[str(i) for i in range(1, len(messages) + 1)],
            default="1",
        )
        selected = messages[int(choice) - 1]
    else:
        selected = messages[0]
        console.print(
            Panel(f"[bold green]{selected}[/bold green]", title="📝 Commit Message")
        )

    if dry_run:
        console.print("[dim]Dry run — no commit created.[/dim]")
        return

    # Confirm or auto-commit
    if auto:
        do_commit = True
    else:
        if edit:
            selected = click.edit(selected)
            if not selected:
                console.print("[yellow]Commit cancelled.[/yellow]")
                return
            selected = selected.strip()
        do_commit = Confirm.ask("\nAccept this commit message?", default=True)

    if do_commit:
        try:
            commit_message(selected)
            console.print(f"[green]✅ Committed:[/green] {selected}")
        except Exception as e:
            console.print(f"[red]Commit failed:[/red] {e}")
            sys.exit(1)
    else:
        console.print("[yellow]Commit cancelled.[/yellow]")


if __name__ == "__main__":
    main()
