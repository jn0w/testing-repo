# 2027-01-01 · Pages integration test

Started from dev at b30f7ad. Installed the [web template](https://github.com/jn0w/ci-cd-template/tree/11e3e830ed72de324c36117494cfe53bab5d4bd6) via its Python installer. Plain HTML and dependency-free Node tests isolate the release process from framework or hosting dependencies. The release meta tag distinguishes builds without changing visible content.

First submit a wrong body and verify GitHub blocks the PR. Correct the body, verify dev, then review and promote dev to main. Check the Pages response and the release marker after each deployment. Test restoring an older artifact and return to the latest build.

See [postmortems](postmortems.md) and [Actions](https://github.com/jn0w/testing-repo/actions).

[PR 1](https://github.com/jn0w/testing-repo/pull/1) started at 99b42d3. GitHub [failed npm test and CI gate (dev)](https://github.com/jn0w/testing-repo/actions/runs/53156597421) and skipped publication. The dev ruleset blocked the PR. Correcting only the HTML leaves both assertions in force.

[Release 1](https://github.com/jn0w/testing-repo/pull/3) promoted dev ea473c7 after [push CI](https://github.com/jn0w/testing-repo/actions/runs/53156913457). [Main 382c9f7](https://github.com/jn0w/testing-repo/actions/runs/53157015381) deployed automatically. HTTPS returned 200, visible text `test` and marker 1. Sync the main merge into the next task branch before changing the marker to 2 for the rollback drill.
