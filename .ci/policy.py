"""Check the exact dev candidate before a production PR can pass."""

import json
import os
import subprocess
from pathlib import Path


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path], timeout=30))


def check(event, payload, repo, get=api):
    if event == "push":
        return
    if event != "pull_request":
        raise ValueError("Unexpected event")
    pr = payload["pull_request"]
    base, head = pr["base"]["ref"], pr["head"]
    if base == "dev":
        return
    if (base != "main" or head["ref"] != "dev"
            or head["repo"]["full_name"] != repo):
        raise ValueError("Promote only this repository's dev branch to main.")
    sha = head["sha"]
    runs = get(f"repos/{repo}/actions/workflows/ci.yml/runs"
               f"?branch=dev&event=push&head_sha={sha}&per_page=1")["workflow_runs"]
    if not runs:
        raise ValueError(f"No dev push CI for {sha}. Check the dev workflow.")
    run = runs[0]
    print(f"dev run: {run['html_url']}")
    if (run["head_sha"], run["head_branch"], run["event"], run["conclusion"]) != (
            sha, "dev", "push", "success"):
        raise ValueError(f"Wait for green dev CI at {sha}, then rerun the PR.")


if __name__ == "__main__":
    try:
        check(os.environ["GITHUB_EVENT_NAME"],
              json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes()),
              os.environ["GITHUB_REPOSITORY"])
    except ValueError as exc:
        raise SystemExit(f"::error::{exc}") from exc
