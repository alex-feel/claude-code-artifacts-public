"""Every workflow a pull request starts asks for no more token access than it uses.

A workflow the `pull_request` event starts works with the read-only token a pull request from a fork gets.
The pull request gate runs on `pull_request_target`, whose token can write while the pull request is
untrusted input, so it runs none of its own code: it calls the shared gate and grants it the access the
gate uses. The Actions policy allows `pull_request_target` for the gate's workflow path alone.
"""

from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / '.github' / 'workflows'
# GitHub gives a workflow run that a pull request from a fork starts a token that cannot write, whatever the workflow asks for.
WRITE = 'write'
SHARED_GATE = 'alex-feel/contribution-gate/.github/workflows/{name}@main'
# The access each called gate uses: it reads the repository, comments on and closes issues,
# and labels and closes pull requests.
GATE_PERMISSIONS = {
    'issue-gate.yml': {'contents': 'read', 'issues': 'write'},
    'pr-gate.yml': {'contents': 'read', 'issues': 'write', 'pull-requests': 'write'},
}
# The events each called gate handles; a closed pull request reopens once its description is edited or its issue is assigned.
GATE_EVENTS = {
    'issue-gate.yml': {'issues': {'types': ['opened']}},
    'pr-gate.yml': {'pull_request_target': {'types': ['opened', 'edited', 'reopened']}, 'issues': {'types': ['assigned']}},
}
CALLING_JOB_KEYS = {'name', 'permissions', 'uses'}


def load(name: str) -> dict[Any, Any]:
    """Return a workflow file of this repository, parsed.

    Returns:
        The workflow's top-level mapping.
    """
    workflow: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text(encoding='utf-8'))
    return workflow


def triggers(workflow: dict[Any, Any]) -> set[str]:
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
    return sorted(path for path in WORKFLOWS.glob('*.yml') if 'pull_request' in triggers(load(path.name)))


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
    workflow = load(path.name)

    assert 'permissions' in workflow, f'{path.name} leaves its token permissions to the repository default'


@pytest.mark.parametrize('path', pull_request_workflows(), ids=lambda path: path.name)
def test_pull_request_workflow_asks_for_no_write_access(path: Path) -> None:
    workflow = load(path.name)
    asked = write_scopes(workflow.get('permissions'))
    for job in workflow['jobs'].values():
        asked += write_scopes(job.get('permissions'))

    assert asked == [], f'{path.name} asks to write {asked}, which a pull request from a fork never gets'


def test_only_the_pull_request_gate_runs_on_pull_request_target() -> None:
    names = {path.name for path in WORKFLOWS.glob('*.yml') if 'pull_request_target' in triggers(load(path.name))}

    assert names == {'pr-gate.yml'}


@pytest.mark.parametrize('name', sorted(GATE_PERMISSIONS))
def test_each_gate_workflow_only_calls_the_shared_gate_of_the_same_name(name: str) -> None:
    workflow = load(name)
    [job] = workflow['jobs'].values()

    assert job['uses'] == SHARED_GATE.format(name=name)
    assert set(job) <= CALLING_JOB_KEYS


@pytest.mark.parametrize('name', sorted(GATE_PERMISSIONS))
def test_each_gate_workflow_grants_the_called_gate_only_the_access_it_uses(name: str) -> None:
    workflow = load(name)
    [job] = workflow['jobs'].values()

    assert workflow['permissions'] == {'contents': 'read'}
    assert job['permissions'] == GATE_PERMISSIONS[name]


@pytest.mark.parametrize('name', sorted(GATE_EVENTS))
def test_each_gate_workflow_runs_on_the_events_the_called_gate_handles(name: str) -> None:
    workflow = load(name)

    assert workflow.get('on', workflow.get(True)) == GATE_EVENTS[name]
