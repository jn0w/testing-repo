# Testing project

Read the [CI instructions](.ci/AGENTS.md) and [release runbook](.ci/README.md).
Keep the visible page text equal to `test`. Use the release meta tag to distinguish builds.
Run `npm ci`, `npm run lint`, `npm test` and `npm run build` on a task branch from dev.
Preserve the dev and main rules. Only a green main push may automatically publish to Pages.
