"""The issue forms and the pull request template hold what the shared issue and pull request gates read.

The issue gate passes an issue whose body holds the heading `Pre-submission Checks` followed by at least
two ticked boxes, which a form writes when it opens with a checkbox group of that name. The pull request
gate asks a pull request to name its issue after `Fixes #` and to tick every box of the template.
"""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
FORMS = ROOT / '.github' / 'ISSUE_TEMPLATE'
TEMPLATE = ROOT / '.github' / 'PULL_REQUEST_TEMPLATE.md'
CHECKS_LABEL = 'Pre-submission Checks'
FEWEST_CHECKS = 2
# A GitHub task list item, ticked or not, as the pull request gate reads the template's boxes.
TASK_ITEM = re.compile(r'^\s*[-*+]\s+\[([ xX])\]\s+(.*\S)\s*$')


def issue_forms() -> list[Path]:
    """Return the issue forms, the chooser configuration left out.

    Returns:
        Their paths, sorted by name.
    """
    return sorted(path for path in FORMS.glob('*.yml') if path.name != 'config.yml')


def test_the_issue_forms_are_found() -> None:
    names = {path.name for path in issue_forms()}

    assert {'bug-report.yml', 'docs-issue.yml', 'feature-request.yml', 'question.yml'} <= names


@pytest.mark.parametrize('path', issue_forms(), ids=lambda path: path.name)
def test_each_issue_form_opens_with_the_checks_the_issue_gate_requires(path: Path) -> None:
    form = yaml.safe_load(path.read_text(encoding='utf-8'))
    first = next(element for element in form['body'] if element['type'] != 'markdown')
    options = first['attributes']['options']

    assert first['type'] == 'checkboxes'
    assert first['attributes']['label'] == CHECKS_LABEL
    assert len(options) >= FEWEST_CHECKS
    assert [option['label'] for option in options if option.get('required') is not True] == []


def test_the_chooser_offers_the_forms_only() -> None:
    config = yaml.safe_load((FORMS / 'config.yml').read_text(encoding='utf-8'))

    assert config['blank_issues_enabled'] is False


def test_the_template_names_the_issue_on_a_line_of_its_own() -> None:
    assert 'Fixes #' in TEMPLATE.read_text(encoding='utf-8').splitlines()


def test_the_template_holds_boxes_for_the_pull_request_gate_all_unticked() -> None:
    boxes = [match for line in TEMPLATE.read_text(encoding='utf-8').splitlines() if (match := TASK_ITEM.match(line))]

    assert boxes
    assert [box.group(2) for box in boxes if box.group(1) != ' '] == []


def test_the_task_item_pattern_reads_a_box_and_skips_plain_text() -> None:
    assert TASK_ITEM.match('- [ ] The issue above is assigned to me.')
    assert TASK_ITEM.match('* [x] Done.')
    assert not TASK_ITEM.match('Fixes #')
    assert not TASK_ITEM.match('- A plain list item.')
