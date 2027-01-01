# Project CI and release runbook

Read [agent instructions](AGENTS.md) before changing this pipeline. The installer writes files locally. A maintainer must configure GitHub separately.

## Choose the project checks

Inspect [checks.yml](../.github/workflows/checks.yml). Keep the required job unconditional. Verify the commands locally and add integration, regression and platform tests appropriate to the app. A successful command that collected zero tests is a configuration problem.

| Profile | Assumptions and adaptation |
| --- | --- |
| web | Static site, Node 24, npm lockfile, lint/test/build scripts and nonempty `dist/index.html`. Set the project's public base path and routing for Pages. Change both validation and upload paths if your build uses another directory. Hidden files are excluded by default. |
| node | Same npm checks without Pages. For a server, add a provider-specific deployment after the gate. |
| desktop | Rust workspace with Cargo.lock, rustfmt and Clippy on Windows, macOS and Linux. Add native libraries or remove unsupported targets intentionally. |
| ios | Shared Xcode scheme. Set repository variables `IOS_SCHEME` and `IOS_SIMULATOR` to a scheme and an installed simulator model. Check with `xcodebuild -list` and `xcrun simctl list devices available`. Add an explicit workspace or project flag if needed. |
| custom | Deliberately fails until the error step is replaced. Use for Python, Android, .NET or other stacks. |

The template repository itself runs Python tests and actionlint. Keep the local reusable workflow interface (`on: workflow_call`, read-only source access). For multiple targets, use an unconditional matrix with `fail-fast: false`. Never pass production secrets to checks. Use hosted runners for untrusted PRs.

## Activate protection once per repository

1. Confirm GitHub Actions is enabled, `main` is the default branch, merge commits are enabled, and both `main` and `dev` exist. Create missing dev from verified main with authorization. Disable automatic deletion of dev. Check the [ruleset plan requirements](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) for private repositories.
2. Open the setup PR to dev. Confirm **CI gate (dev)** appears. Apply and verify the dev rule below before merging with approval. Wait for **CI push** on the integrated dev SHA. Open dev to main, confirm **CI gate (main)** and repeat the protection steps for main before promotion. If GitHub cannot discover the new workflow during bootstrap, check the Actions settings and default branch. Do not waive existing protection.
3. Review existing settings and [dev.json](rulesets/dev.json) and [main.json](rulesets/main.json). With repository admin approval apply each missing ruleset before the corresponding merge once its check has run. Run each creation command once, when its branch is ready. Update matching existing rules in Settings instead of duplicating them. Run at the repository root using an authenticated GitHub CLI. Inspect the printed repository first.

```sh
gh repo view --json nameWithOwner,defaultBranchRef
gh api 'repos/{owner}/{repo}/rulesets'
```

```sh
gh api --method POST 'repos/{owner}/{repo}/rulesets' --input .ci/rulesets/dev.json
gh api --method POST 'repos/{owner}/{repo}/rulesets' --input .ci/rulesets/main.json
```

4. Verify the [effective branch rules](https://docs.github.com/en/rest/repos/rules) with the commands below. Expect a PR, merge commits, an up-to-date branch, its exact GitHub Actions gate (app 15368), resolved conversations, blocked force pushes and deletion, no bypass. Zero required approvals accommodates solo developers. Teams should require an independent review, protect workflow files, tests and scripts with CODEOWNERS and enable code owner approval. Someone able to edit CI could weaken a job or reuse its name. Restrict write and admin access. Never reuse gate names in another workflow.

```sh
gh api 'repos/{owner}/{repo}/rules/branches/dev'
gh api 'repos/{owner}/{repo}/rules/branches/main'
```

5. In a disposable repository verify a failing test blocks a PR, a feature-to-main PR fails policy, a new passing commit unblocks dev, and only the tested dev SHA can reach main. Check a restricted user's direct push is denied there. Confirm settings after any migration. If rules are unavailable, CI provides feedback only. Do not assume enforcement.

## Release loop

- Branch from updated dev. Test locally, push the task branch with authorization, then open a PR to dev. Push and PR runs are separate so the branch and its proposed merge both get tested. In Actions open the failing run and expand the first failing step, or use `gh run view RUN_ID --log-failed`.
- After the merge, test the integrated app on dev. Link the exact SHA, run and any manual test results on the promotion PR. A red, missing or running dev push blocks promotion. Wait for success then rerun the PR policy if necessary. A changed dev SHA requires fresh validation.
- Open dev to main, review the complete diff, and merge by merge commit once authorized. The gate checks the proposed merge. A main push runs CI again. A failure at this stage leaves the commit on main and blocks the new deployment. Inspect logs and fix or revert.
- Strict checks require dev to contain the previous main merge. After each release, start a sync task branch from updated dev, run `git merge --no-ff origin/main` there and PR it to dev. This keeps both branches protected. Confirm the sync diff and test again before the next promotion. Do not use squash or rebase for these merges.

## Web deployment

The web profile adds [the production job](../.github/workflows/ci.yml) and a reusable Pages workflow. Before the first main merge, select **Settings → Pages → Source → GitHub Actions**. In [Environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), restrict `github-pages` to the branch `main`, excluding tags. Review site visibility before publishing. Required environment reviewers pause automatic delivery. Disable conflicting host auto-deploys.

The [Pages deployment](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) uses the tested static output from that run. Production jobs serialize, check the current main SHA and avoid checking out application code. If retrying a failed upload or deployment, rerun **all jobs** so the attempt number matches the new artifact. Verify the reported URL, asset loading and a critical route. Changes to main during deployment can still race the final publish. Check the latest run and live version.

For a service or different host, start with node or custom. Follow the web profile's `publish` dependency, main push condition and environment restriction. Substitute the host's immutable build identifier, credentials and health checks. Keep deployment permissions in a dedicated job, prefer short-lived identity and document the host's rollback command. Never publish a floating branch tip. Desktop signing, store submissions and iOS distribution require separate release work.

## Recover a bad release

Freeze new promotions and check for pending production runs. Identify the last **known working** release using smoke tests, monitoring and commit history. A green check alone cannot establish that it worked.

**Quick Pages recovery** — In Actions find the previous successful **CI** push on main and verify its SHA. Copy the numeric run ID from the run URL. With deployment authorization open **Pages release or rollback → Run workflow**, select main, enter the ID and run. The workflow verifies the run and republishes its archived site without rebuilding old code. Check the summary, URL and critical routes. Artifacts request 30 days of retention, subject to repository limits and deletion. An expired or missing artifact blocks recovery through this path. This operation leaves Git unchanged. A new successful main run can replace it.

**Source recovery for every profile** — Review the latest merge and its first parent, then preview and stage a revert using Python 3.10+ and a full clone. Replace `STABLE_SHA` with that full parent SHA only after confirming it worked.

```sh
git fetch origin
git log --first-parent -3 origin/main
git show --no-patch --format=%P origin/main
python .ci/revert.py STABLE_SHA
python .ci/revert.py STABLE_SHA --stage-in ../release-recovery
```

The helper uses fetched origin refs and requires a two-parent release whose second parent is in dev. It creates a separate worktree on a new fix branch from origin/dev and stages the inverse merge. Review `git diff --cached` there, resolve conflicts carefully, test and submit the fix through dev and main. Check the refs again before integration. If dev has unreleased work, decide whether it is safe to promote with the fix. For multiple bad releases, squash history or incompatible data changes, plan a reviewed recovery manually. Never reset shared history. Neither path restores databases, revokes leaked secrets or recalls installed clients. Ship a corrected signed build when stores require it. Record the incident, regression test and live verification.
