# Coding standards

What a review checks a diff against. `ruff`, `black` and `mypy .` (see `CLAUDE.md`) already enforce import order, lint, formatting and full annotations, so a review skips those.

## Checks

- **Imports are sorted** by ruff's isort rules, with the lint selection in `pyproject.toml` (`DJ` included, as this is a Django repo).
- **The whole repo is type-checked, tests included:** `mypy .` runs in the check command and CI, with `check_untyped_defs`, `warn_unused_ignores` and `warn_redundant_casts`.
- **All Python code is fully annotated:** every function in every file (source, tests, fixtures, `conftest.py`, scripts) has hints on every parameter and its return (`disallow_untyped_defs`, `disallow_incomplete_defs`). A test returns `-> None`. No override loosens this for any module. No new `# type: ignore` or `noqa` without a comment saying why.
- **Every Python file, scripts included:** every Python rule here binds every Python file, including extension-less scripts (`bin/`, `scripts/`, `host/`); a finding in a script is a finding like any other. Ruff's `D1` rules enforce the missing docstrings in the check command.

## Rules

Each is a judgement call: report it with the hunk and the reason.

- **Docstrings are reST:** parameters, returns and raises use field lists (`:param name:`, `:returns:`, `:raises Type:`), not Google or NumPy sections.
- **A data class's docstring describes the class:** it opens with what the class is and lists its fields, such as "One results page, as read by a page reader: its Items, reported count and blocked flag." An opener like "What a page reader makes of one page" is a finding.
- **Type hints say what the code does:** a reader should learn from the signature what the function is for.
  - **Parameters** take the most general type the body actually relies on, so any caller whose argument behaves that way can pass it (the Liskov substitution principle): `Sequence[Item]` if the body only indexes and iterates, `Iterable[Item]` if it only loops, `Mapping[str, Item]` if it only reads. Use `list[Item]` or `dict[str, Item]` only when the body mutates the argument or needs a list's own methods.
  - **Returns** are concrete: `list[Item]`, not `Sequence[Item]` or `Iterable[Item]`, unless the function is a generator.
  - **Never a hint that tells the reader nothing** when a real type is known: no bare `list` or `dict` (give the element types), no `Any` or `object` for a value with a known shape. Use a dataclass for a record (see **A record is a dataclass**), a `Literal` or enum for a fixed set of values, a `Protocol` for "anything with these methods", and a named type or `NewType` where a bare `str` or `int` would hide its meaning.
  - `Any` is a last resort for data whose shape is truly unknown, such as parsed JSON before it is validated, with a comment saying why.

  A hint that hides what the code does, or asks for more than the body uses, is a finding.
- **Optional parameters are keyword-only:** a parameter with a default, and any flag or `None`-able option, comes after a bare `*`: `def _trim(text, *, start_at=None, end_after=None)`, called as `_trim(text, start_at=a)`. The leading parameters the function can't do without stay positional. A call that passes an option by position (`_trim(text, a, b)`) is a finding.
- **A record is a dataclass:** a value with named parts is a dataclass (a pydantic model where it validates input), not a tuple read by index or a dict with fixed keys. A hint that nests containers more than one level deep (`dict[K, dict[str, tuple[str, set[str]]]]`) or returns a tuple of unlike things is a finding: name the parts as a dataclass, so the code reads `item.evidence`, not `item[1]`. A short-lived local tuple, such as a `for key, value in ...` pair, stays a tuple.
- **A docstring opens with the result:** its first line says what the function returns (or does) in plain words, such as "Returns the time as "14:05", or "Tue 9 Dec 14:05" for another day." A line that only gestures at the shape (`repo -> app`, `HH:MM today, else ...`) or names an implementation detail instead of the result is a finding. Say what `None` or an empty value means when the function can return one.
- **Clear names:** every name a reader meets is in full words: functions (private `_name` too), classes, methods, parameters, variables, fixtures, and everything in tests, whose helpers and locals follow the same rule as the code under test. A short or cryptic name (`when`, `_kind_of`, `clock`, `_run`) that the reader must look up is a finding. One-letter names (`r`, `e`, `a`, `s`, `w`), abbreviations (`kw`, `oks`, `rows` for attempts) and names that say a shape instead of a meaning (`both`, `refreshes`) are findings; name what the value is: `readings`, `eligibility`, `refresh_attempts`, `reading_options`. Only a loop index over a trivial range (`i`) or a conventional `for key, value in ...` pair stays short. Name functions for what they do or return: `format_time_of_day`, not `clock`; `build_run_entry`, not `_run`. Where the name cannot carry the whole intent, a docstring says the rest. Review every name in the diff, test files included, before finishing.
- **Private functions, not inline ones:** a helper is a module-level `_name` function that takes what it needs as arguments, not a function defined inside another function. A nested `def` holding more than a line or two is a finding.
- **A docstring when the name can't say it all:** a function whose name does not fully state its intent has a docstring, private ones too. A function with several steps, a loop, a retry or process handling, and no docstring, is a finding.
- **Tests are pytest, not unittest:** a test is a module-level `test_*` function using bare `assert`, `pytest.raises`, fixtures (`tmp_path`, `monkeypatch`, `capsys`, `conftest.py`) and `pytest.mark.parametrize`. No `unittest.TestCase` subclasses, `setUp`/`tearDown`, or `self.assert*` calls; in a Django repo, pytest-django's `client`, `django_user_model` and `pytest.mark.django_db` replace `django.test.TestCase`. `unittest.mock` is fine. A new or touched `TestCase` class is a finding.
- **Tests conform to the code:** never add complexity to code just so a test can reach it: no constructor parameter, protocol or indirection that only a test uses (dependency injection for testing). The test patches the real dependency with `monkeypatch` (`monkeypatch.setattr(module, "HttpSource", FakeSource)`). An injection point that production code also uses stays. A parameter or abstraction whose only caller outside the definition is a test is a finding.

## Screenshots for UI changes

- Before/after screenshots come from `scripts/compare`, documented in `docs/agents/screenshots.md`. Run it; extend it when a page it doesn't cover changes. Write no one-off screenshot script.
- It runs on synthetic demo data, never real data.
- Shots are published on an orphan branch `shots/<n>`, never on the PR branch.
- `scripts/compare` serves each side on a free port: it probes upward from its default port and stops with the server's log if the server exits, so another server already listening is never shot in its place.
