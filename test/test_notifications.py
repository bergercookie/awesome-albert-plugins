"""Every plugin must keep its notifications referenced after sending them.

Albert dismisses a notification when its object is destroyed, so a bare
`Notification(...).send()` closes the moment it opens. Plugins hold them in a
bounded `_live_notifications` deque instead (see e.g. plugins/abbr).
"""

import ast
from pathlib import Path

import pytest

PLUGINS_DIR = Path(__file__).resolve().parent.parent / "plugins"
PLUGIN_FILES = sorted(
    p for p in PLUGINS_DIR.glob("*/__init__.py") if p.parent.name.isidentifier()
)


def _discarded_notifications(source):
    """Line numbers of `Notification(...)` calls whose object is not kept.

    >>> _discarded_notifications("Notification('a', 'b').send()")
    [1]
    >>> _discarded_notifications("n = Notification('a', 'b')\\nn.send()")
    []
    """
    lines = []
    for node in ast.walk(ast.parse(source)):
        call = None
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            # Notification(...).send() -> look through the .send() to its receiver
            if isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Call):
                call = call.func.value
        if (
            call is not None
            and isinstance(call.func, ast.Name)
            and call.func.id == "Notification"
        ):
            lines.append(node.lineno)
    return lines


@pytest.mark.parametrize("path", PLUGIN_FILES, ids=lambda p: p.parent.name)
def test_plugin_keeps_its_notifications_referenced(path):
    lines = _discarded_notifications(path.read_text(encoding="utf-8"))
    assert not lines, (
        f"{path.parent.name}: Notification created and dropped on line(s) {lines}; "
        "Albert closes it at once. Keep it in a `_live_notifications` deque."
    )
