# Contributing

Thanks for helping grow the Claude Code Artifacts library. This guide covers how to add an artifact, the conventions each type follows, and the quality gate your change must pass.

## Ways to contribute

Every contribution starts with an issue. Open it with the [issue form](https://github.com/alex-feel/claude-code-artifacts-public/issues/new/choose) that fits: a bug, a new artifact or an improvement, a documentation problem, or a question. Tick every Pre-submission Check the form opens with. An issue that does not come from a form with every check ticked is closed with a comment that links the forms.

To change the repository, comment on the issue to ask for it, and wait until the maintainer assigns it to you. Then add or change the artifact under the matching `<type>/library/` directory following that type's README, run the quality gate, and open a pull request for the issue.

## Where each artifact goes

Follow the README inside each type directory for the exact layout and naming:

| Type | Location | Read first |
| ---- | -------- | ---------- |
| Skill | `skills/library/<skill-name>/SKILL.md` | [skills/README.md](skills/README.md) |
| Hook | `hooks/library/*.py` (+ `hooks/configs/universal/*.yaml`) | [hooks/README.md](hooks/README.md) |
| Rule | `rules/library/*.md` | [rules/README.md](rules/README.md) |
| Environment configuration | `environments/library/*.yaml` (+ `environments/templates/`) | [environments/README.md](environments/README.md) |
| Agent | `agents/library/*.md` | [agents/README.md](agents/README.md) |
| Slash command | `slash-commands/library/*.md` | [slash-commands/README.md](slash-commands/README.md) |

## Local setup

This repository uses [uv](https://docs.astral.sh/uv/) for dependency management and [pre-commit](https://pre-commit.com/) for the quality gate.

```bash
uv sync
uv run pre-commit install
```

The second command installs the checks that run before each commit and the commit-message check.

## Quality gate

Run the full gate before opening a pull request:

```bash
uv run pre-commit run --all-files
```

This runs Ruff, Mypy, Pyright, and ty on Python hooks, Markdown linting, XML-tag validation on skill and agent Markdown, JSON/YAML syntax checks, and lock-file freshness.

For environment configurations, validate against the schema:

```bash
uv run python .github/validate_configs.py environments/library --strict
```

Run the tests with:

```bash
uv run pytest
```

## CI

Every pull request runs these checks. On a pull request from a contributor outside the project they run only after the maintainer approves the run, and each new push needs a new approval.

- [`.github/workflows/pre-commit.yml`](.github/workflows/pre-commit.yml) runs the quality gate above.
- [`.github/workflows/test.yml`](.github/workflows/test.yml) runs the tests.
- [`.github/workflows/commit-messages.yml`](.github/workflows/commit-messages.yml) checks the pull request title and every commit message of the pull request against Conventional Commits.
- [`.github/workflows/validate-configs.yml`](.github/workflows/validate-configs.yml) validates the environment configurations a pull request changes.

## Commits and pull requests

- The pull request template asks for your issue after `Fixes #` and for a tick in every box of its checklist. A pull request that names no open issue assigned to you, or leaves a box unticked, is closed with a comment that says what is missing. Fix the description, or ask on the issue to have it assigned to you: the pull request reopens on its own once it passes. GitHub cannot reopen a pull request whose branch was force-pushed or recreated while it was closed: open a new one for the same issue.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), which commitizen checks when you commit. Example: `feat: add code-review skill`.
- Every pull request lands as a merge commit, so each of its commits reaches `main` as you wrote it. Every commit message and the pull request title follow Conventional Commits. To fix a message the check rejects, reword the commit with `git rebase -i` and push the branch again with `--force-with-lease`.
- Keep each pull request focused on one artifact or one coherent change.
- Never include secrets. Review your artifact's runtime behavior — hooks and environment configurations execute on a user's machine.

## AI-assisted contributions

AI-assisted contributions are welcome. Their author answers for every line all the same: you have read all of it, you can explain it in your own words when asked, you ran the quality gate and the tests, you kept the change to one artifact or one coherent change, and you answer review comments yourself. A pull request of output nobody reviewed is closed, and so is an issue or review comment that describes something its author did not observe.

## Review and merge

The maintainer reviews and merges every pull request. No second approval is required.
