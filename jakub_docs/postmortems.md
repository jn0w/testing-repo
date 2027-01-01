# Postmortems

The initial failing site assertion is an intentional negative control. Record unexpected failures here with impact, cause, remediation and verification.

## 2027-01-01 · Passing dev gate still reported as expected

During [PR 1](https://github.com/jn0w/testing-repo/pull/1) and the [negative control PR](https://github.com/jn0w/testing-repo/pull/2), the same commit targeted two different bases. The [dev run](https://github.com/jn0w/testing-repo/actions/runs/53156705691) passed, the [main policy](https://github.com/jn0w/testing-repo/actions/runs/53156716851) rejected the feature branch, and GitHub rejected the dev merge with HTTP 405. Rule suite 6233278625 reported that CI gate (dev) was expected. The app ID and displayed check name matched.

Overlapping runs of the same workflow are a suspected cause. GitHub's internal selection was not established. After closing the extra PR, editing the intended PR body triggered a [fresh run](https://github.com/jn0w/testing-repo/actions/runs/53156849012). The same SHA merged into dev with protections unchanged. Use separate commits for negative controls. Check the latest PR run, source app and exact gate name before retrying.
