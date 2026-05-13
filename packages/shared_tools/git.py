import subprocess
from langchain_core.tools import tool


@tool
def git_log(limit: int = 10) -> str:
    """Get recent git commits from the repository.

    Args:
        limit: Number of recent commits to retrieve (default: 10)

    Returns:
        String with commit hashes, dates, and messages
    """
    result = subprocess.run(
        ["git", "log", f"--max-count={limit}", "--pretty=format:%h (%ad) %s - %b"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return f"Error getting git log: {result.stderr}"

    commits = result.stdout.strip().split("\n")
    if not commits or commits == [""]:
        return "No commits found"

    formatted = ["Recent commits on this project:"]
    for commit in commits:
        if commit.strip():
            formatted.append(f"- {commit}")

    return "\n".join(formatted)
