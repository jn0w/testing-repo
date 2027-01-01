"""Stage the inverse of the latest production merge on an isolated dev branch."""

import argparse
import subprocess
from pathlib import Path


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def prepare(root, stable, destination=None):
    main = git(root, "rev-parse", "refs/remotes/origin/main")
    dev = git(root, "rev-parse", "refs/remotes/origin/dev")
    parents = git(root, "show", "-s", "--format=%P", main).split()
    if len(parents) != 2 or parents[0] != stable:
        raise ValueError("Expected the full SHA of the preceding main release "
                         "and a two-parent production merge.")
    git(root, "merge-base", "--is-ancestor", parents[1], dev)
    print(f"Undo {main} back to {stable} on top of dev {dev}.")
    if destination is None:
        print("Preview only. Supply --stage-in NEW_DIRECTORY to prepare the revert.")
        return
    destination = destination.resolve()
    if destination.exists():
        raise ValueError("Choose a new worktree directory.")
    branch = f"fix/revert-{main[:12]}"
    git(root, "worktree", "add", "-b", branch, str(destination), dev)
    print(f"Worktree: {destination} ({branch})", flush=True)
    git(destination, "revert", "--no-commit", "-m", "1", main)
    if not git(destination, "diff", "--cached", "--name-only"):
        raise ValueError("Empty revert. Inspect the worktree and release history.")
    print("Review git diff --cached, test and open a PR to dev after approval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stable", help="Full previous main SHA after git fetch origin")
    parser.add_argument("--stage-in", type=Path, help="New directory for an isolated worktree")
    args = parser.parse_args()
    try:
        prepare(Path.cwd(), args.stable, args.stage_in)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
