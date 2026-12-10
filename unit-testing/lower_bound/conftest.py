# Pomocný soubor pro pytest. Nemusíte ho číst ani upravovat.
#
# * Každý test, který má parametr `lower_bound`, se spustí jednou pro každou
#   ze sedmi implementací.
# * Testy se spouštějí seskupené podle implementací.
# * Na konci výstupu se vypíše přehled: které implementace vaše testy
#   odhalily a jestli už je úloha hotová.

import hashlib

import pytest

from lower_bound_implementations import ALL

FIXTURE = "lower_bound"
_CHECK = "88f931304af294c8"


@pytest.fixture(params=ALL, ids=lambda f: f.__name__)
def lower_bound(request):
    return request.param


# ---------------------------------------------------------------------------

_ran = {f.__name__: [] for f in ALL}     # implementace -> spuštěné testy
_failed = {f.__name__: [] for f in ALL}  # implementace -> neúspěšné testy


def _implementation(item):
    callspec = getattr(item, "callspec", None)
    return callspec.params.get(FIXTURE) if callspec else None


def pytest_collection_modifyitems(items):
    order = {f: i for i, f in enumerate(ALL)}
    items.sort(key=lambda item: order.get(_implementation(item), -1))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    impl = _implementation(item)
    if impl is None:
        return
    name = item.originalname
    if name not in _ran[impl.__name__]:
        _ran[impl.__name__].append(name)
    if report.failed and name not in _failed[impl.__name__]:
        _failed[impl.__name__].append(name)


def _is_correct(name):
    digest = hashlib.sha256(("unit-testy:" + name).encode()).hexdigest()
    return digest[:16] == _CHECK


def pytest_terminal_summary(terminalreporter):
    tr = terminalreporter
    names = [name for name in _ran if _ran[name]]
    if not names:
        return
    tr.section("Summary by implementation")
    width = max(len(name) for name in names)
    for name in names:
        if _failed[name]:
            tr.write_line(f"{name:{width}}  CAUGHT      failed: "
                          + ", ".join(_failed[name]), green=True)
        else:
            count = len(_ran[name])
            passed = ("passed its only test" if count == 1
                      else f"passed all {count} tests")
            tr.write_line(f"{name:{width}}  not caught  {passed}",
                          yellow=True)

    survivors = [name for name in names if not _failed[name]]
    caught = len(names) - len(survivors)
    tr.write_line("")
    tr.write_line(f"Caught implementations: {caught} of {len(names)}.")
    if len(names) < len(ALL):
        tr.write_line("(Tests were not run for all implementations.)")
    elif not any(_is_correct(name) for name in survivors):
        correct = next(name for name in names if _is_correct(name))
        wrong = _failed[correct]
        tr.write_line("The correct implementation failed: "
                      + ", ".join(wrong), red=True, bold=True)
        tr.write_line("Check that " + ("this test matches" if len(wrong) == 1
                                       else "these tests match")
                      + " the specification.", red=True, bold=True)
    elif len(survivors) == 1:
        tr.write_line("Done! All buggy implementations were caught and "
                      "the correct one passed every test.",
                      green=True, bold=True)
    else:
        left = len(survivors) - 1
        what = "implementation" if left == 1 else "implementations"
        tr.write_line(f"Still to catch: {left} buggy {what}.",
                      yellow=True, bold=True)
