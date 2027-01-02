"""Every workflow a pull request starts works with the read-only token a pull request from a fork gets."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / '.github' / 'workflows'
# GitHub gives a workflow run that a pull request from a fork starts a token that cannot write, whatever the workflow asks for.
WRITE = 'write'


def triggers(workflow: dict[object, object]) -> set[str]:
    """Return the names of the events that start a workflow.

    Returns:
        The event names under the workflow's `on` key.
    """
    # YAML 1.1 reads the bare key `on` as the boolean true.
    events = workflow.get('on', workflow.get(True))
    if isinstance(events, str):
        return {events}
    if isinstance(events, (dict, list)):
        return {str(event) for event in events}
    return set()


def pull_request_workflows() -> list[Path]:
    """Return the workflow files a `pull_request` event starts.

    Returns:
        Their paths, sorted by name.
    """
    return sorted(
        path
        for path in WORKFLOWS.glob('*.yml')
        if 'pull_request' in triggers(yaml.safe_load(path.read_text(encoding='utf-8')))
    )


def write_scopes(permissions: object) -> list[str]:
    """Return the scopes a `permissions` value asks to write.

    Returns:
        The scope names with write access, or `write-all` for the shorthand.
    """
    if permissions == 'write-all':
        return ['write-all']
    if isinstance(permissions, dict):
        return [scope for scope, level in permissions.items() if level == WRITE]
    return []


def test_pull_request_workflows_are_found() -> None:
    names = {path.name for path in pull_request_workflows()}

    assert {'pre-commit.yml', 'test.yml', 'commit-messages.yml', 'validate-configs.yml'} <= names


@pytest.mark.parametrize('path', pull_request_workflows(), ids=lambda path: path.name)
def test_pull_request_workflow_declares_its_permissions(path: Path) -> None:
    workflow = yaml.safe_load(path.read_text(encoding='utf-8'))

    assert 'permissions' in workflow, f'{path.name} leaves its token permissions to the repository default'


@pytest.mark.parametrize('path', pull_request_workflows(), ids=lambda path: path.name)
def test_pull_request_workflow_asks_for_no_write_access(path: Path) -> None:
    workflow = yaml.safe_load(path.read_text(encoding='utf-8'))
    asked = write_scopes(workflow.get('permissions'))
    for job in workflow['jobs'].values():
        asked += write_scopes(job.get('permissions'))

    assert asked == [], f'{path.name} asks to write {asked}, which a pull request from a fork never gets'
