# Contributing to Twinkly Wall

Twinkly Wall owns cards, rendering, playlists, and output to the display.
Twinkly MCP owns the server, HTTP and MCP APIs, command queue, and phone remote.
For server changes, see the [Twinkly MCP contributor guide](https://github.com/peterbb148/twinkly-mcp/blob/master/CONTRIBUTING.md).

## Start with an issue

Search the [issue tracker](https://github.com/peterbb148/twinkly-wall/issues) before
opening a bug, feature, or card proposal. Describe the outcome and how to verify
it, then agree on scope with the maintainer. Look for [good first issues](https://github.com/peterbb148/twinkly-wall/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
or browse [help wanted](https://github.com/peterbb148/twinkly-wall/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22).
The starter issues describe their setup and verification, including whether you
need hardware or privileged access. For server or API work, see
[Twinkly MCP starter issues](https://github.com/peterbb148/twinkly-mcp/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
Use the private channel in the [security policy](SECURITY.md) for
vulnerabilities. The [code of conduct issue](https://github.com/peterbb148/twinkly-wall/issues/99)
tracks the policy for participation and conduct reports.

## Set up a fork

Fork the repository on GitHub. Replace `YOUR_GITHUB_LOGIN` with your GitHub login
and use your issue number in the branch name.

```bash
git clone git@github.com:YOUR_GITHUB_LOGIN/twinkly-wall.git
cd twinkly-wall
git remote add upstream git@github.com:peterbb148/twinkly-wall.git
git fetch upstream main
git switch -c 123-example-change upstream/main
```

Install uv 0.12.5 to match [CI](.github/workflows/ci.yml). The following commands
use Python 3.11 and the locked dependencies. The clock previews run locally
without a Twinkly device, an MCP server, or credentials.

```bash
uv --version
uv sync --locked --python 3.11
uv run --locked twinkly-cli say preview clock --duration 3
uv run --locked twinkly-cli say preview clock --duration 3 --gif /tmp/twinkly-clock.gif
```

The first preview plays in the terminal. The second writes a GIF you can attach
to your pull request. See the [CLI guide](docs/CLI.md) for orientation options
and playlist examples. The [architecture guide](docs/ARCHITECTURE.md) traces
preview, playlists, and local integration with Twinkly MCP. Use the [first-card tutorial](docs/FIRST_CARD.md)
to build and test your own animation.

## Develop and verify

Follow the existing Python style and keep changes scoped to the issue. Add or
update tests for changed behavior and update user-facing documentation in the
same PR. For card changes, check the supported horizontal and vertical layouts
and state which orientations you exercised. For artwork, include the source,
permission to redistribute, and any required attribution. Use public-safe
sample configuration and redact device addresses and credentials from logs.

Run the same core checks as CI. The coverage gate is 81% overall across the
four selected targets and 81% for each target individually.

```bash
uv audit --locked --python-version 3.11
uv run --locked pytest --cov=twinkly_wall.cli --cov=scripts.retain_binaries \
  --cov=twinkly_wall.command --cov=twinkly_wall.outputs.gif \
  --cov-branch --cov-report=term-missing --cov-fail-under=81
uv run --locked coverage report --include='scripts/retain_binaries.py' --fail-under=81
uv run --locked coverage report --include='src/twinkly_wall/cli.py' --fail-under=81
uv run --locked coverage report --include='src/twinkly_wall/command.py' --fail-under=81
uv run --locked coverage report --include='src/twinkly_wall/outputs/gif.py' --fail-under=81
uv run --locked ruff check src/ tests/ scripts/ packaging/
uv run --locked ruff format --check src/ tests/ scripts/ packaging/
```

Changes to the CLI entry points or daemon trigger platform binary build and
install checks. **Required CI** checks that the applicable jobs passed and that
out-of-scope binary jobs were skipped. Include command results and visual
evidence in the PR and describe any device testing separately.

## Open a pull request

1. Push to your fork and open a draft PR targeting `peterbb148:main`. Include
   `Closes #123` with your issue number, a summary, and your test results.
2. GitHub may ask the maintainer to approve the first workflow run from a fork.
   When **Required CI** passes and your change is ready, mark the same PR
   **Ready for review**.
3. Push review fixes to the same branch and respond to review threads. Each
   revision needs passing checks and a fresh approval if GitHub dismissed the
   previous approval.
4. GitHub requires **Required CI** to pass, the PR branch to be up to date with
   `main`, and all review conversations to be resolved. Contributor PRs also
   require a code-owner approval. New commits dismiss stale approvals.
5. The sole owner has a PR-only exception for the approval rule, used for
   owner-authored PRs after review. The separate ruleset with no bypass still
   requires CI, branch freshness, and resolved conversations. It also protects
   `main` against force pushes and deletion.

Check the merge panel before merging. If GitHub reports that your branch is out
of date, update it from `main`, then wait for the rerun and any fresh review.
Reply to feedback and resolve review conversations after addressing them.
The [Security workflow](.github/workflows/security.yml) reports
**Dependency review**, **CodeQL (python)**, and **CodeQL (actions)** on PRs.
These jobs run for documentation changes too. They run independently of the
binary build scope. All three are required for merge alongside **Required CI**.
CodeQL also runs on `main` and weekly. If a security job
fails, open it in the PR's **Checks** tab to see whether dependency review
reported a vulnerable dependency or CodeQL could not complete its analysis.
Check the new commit's results after addressing the finding or run failure.
A missing or failing required check prevents merge. If the branch is behind
`main`, update it before checking the new run. On the latest commit, confirm
**Required CI**, **Dependency review**, **CodeQL (python)**, and
**CodeQL (actions)** all pass. If a security job remains pending after CI has
finished, check the separate **Security** workflow run.
[Issue #109](https://github.com/peterbb148/twinkly-wall/issues/109) records
the security check rollout and verification.

## Fork workflow verification

This single-owner repository verifies the contribution workflow using GitHub’s
configured approval policy, hosted pull-request runs, and a replay of fork
events against the workflow rules. The replay covers both draft and ready PRs.
For a cross-repository PR, **Dependency review** stays enabled and the job
that prunes old binary artifacts is excluded. **Required CI** still checks
the applicable build and test results.

GitHub may hold a first-time contributor’s hosted run for maintainer approval.
The verification record tracks which checks were replayed and which ran on
GitHub. See [issue #100](https://github.com/peterbb148/twinkly-wall/issues/100)
for the run links and coverage of the owner and contributor paths.

## Dependency maintenance

[Dependabot](.github/dependabot.yml) checks uv dependencies and GitHub Actions
weekly, with up to three open version-update PRs per ecosystem. As in Twinkly
MCP, minor and patch Python updates can share a PR. Major Python updates and
Actions updates stay separate so reviewers can assess them individually.

Review the resolved changes in `uv.lock` and keep Actions pinned to full commit
SHAs. Automated PRs go through maintainer review and **Required CI** before
merge. Check Dependabot's update logs if a run fails or produces no PRs.

Security updates are triggered separately from weekly version updates. Triage
alerts privately. The locked dependency audit checks versions already in the
lockfile and is separate from Dependabot's update jobs.

The [locked dependency audit workflow](.github/workflows/dependency-audit.yml)
runs on Wednesdays at 06:23 UTC on the default branch. The maintainer can
also run **Locked dependency audit** manually in Actions. This workflow
only audits the lockfile and has no binary or publishing jobs. Reproduce it
with uv 0.12.5 and `uv audit --locked --python-version 3.11`. The maintainer
triages failed runs and tracks fixes through the normal PR and review process.
