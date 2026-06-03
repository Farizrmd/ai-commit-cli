"""Git operations for ai-commit."""

import subprocess
from pathlib import Path
from typing import Optional

import git


def get_staged_diff() -> str:
    """Get the staged diff from git."""
    try:
        repo = git.Repo(Path.cwd(), search_parent_directories=True)
    except git.InvalidGitRepositoryError:
        raise RuntimeError("Not inside a git repository")

    # Check if there are staged changes
    diff = repo.index.diff("HEAD", cached=True) if repo.head.is_valid() else repo.index.diff(None, cached=True)
    
    if not diff:
        return ""

    # Get the full diff text
    diff_text = repo.git.diff("--cached")
    return diff_text


def get_repo_info() -> dict:
    """Get repository metadata for better commit context."""
    info = {}
    try:
        repo = git.Repo(Path.cwd(), search_parent_directories=True)
        
        # Get current branch
        info["branch"] = repo.active_branch.name
        
        # Get recent commit messages for style consistency
        recent = []
        for commit in repo.iter_commits(max_count=5):
            recent.append(commit.message.strip().split("\n")[0])
        info["recent_commits"] = recent
        
        # Count staged files
        diff = repo.index.diff("HEAD", cached=True) if repo.head.is_valid() else repo.index.diff(None, cached=True)
        info["files_changed"] = len(diff)
        
        # Get file types
        file_types = set()
        for d in diff:
            path = d.b_path or d.a_path
            if path:
                ext = Path(path).suffix
                if ext:
                    file_types.add(ext)
        info["file_types"] = list(file_types)
        
        # Get repo name
        info["repo_name"] = Path(repo.working_dir).name
        
    except Exception:
        pass
    
    return info


def commit_message(message: str) -> None:
    """Create a git commit with the given message."""
    try:
        repo = git.Repo(Path.cwd(), search_parent_directories=True)
        repo.index.commit(message)
    except git.InvalidGitRepositoryError:
        raise RuntimeError("Not inside a git repository")
    except Exception as e:
        raise RuntimeError(f"Failed to commit: {e}")
