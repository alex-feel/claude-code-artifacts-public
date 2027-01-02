# Contributing

Thanks for helping grow the Claude Code Artifacts library. This guide covers how to add an artifact, the conventions each type follows, and the quality gate your change must pass.

## Ways to contribute

Add a new artifact under the matching `<type>/library/` directory following that type's README, run the quality gate, and open a pull request. Every artifact here is maintained through pull requests.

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
uv run pre-commit install --hook-type pre-commit --hook-type commit-msg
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
- [`.github/workflows/pr-title.yml`](.github/workflows/pr-title.yml) checks the pull request title against Conventional Commits.
- [`.github/workflows/validate-configs.yml`](.github/workflows/validate-configs.yml) validates the environment configurations a pull request changes.

## Commits and pull requests

- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), which commitizen checks when you commit. Example: `feat: add code-review skill`.
- Every pull request lands as one squashed commit whose subject is the pull request title, so the title follows Conventional Commits too.
- Keep each pull request focused on one artifact or one coherent change.
- Never include secrets. Review your artifact's runtime behavior — hooks and environment configurations execute on a user's machine.
