# Project Instructions

## General

- Never suppress or bypass linting, formatting, or type-checking rules (`noqa`, `type: ignore`, etc.).
- Never modify quality configurations, exclusions, or rule severity to circumvent violations.
- This repository is public. Email addresses, host names, IP addresses, SSH hosts and certificates
  belong in `machine/local/`, which git ignores. SSH private keys are never stored, not even there.
- Never run `./pc apply`, `./pc capture` or the guided setup on the host to test a change: use
  `end2end/run.sh`. `./pc status` only reads.

## Structure

- Use Python 3.14 and the `src/` layout.
- Keep `pc_config.main:main` as the application entry point.
- Each step lives in `src/pc_config/<feature>/<feature>.py` and is listed in `src/pc_config/steps.py`.
- Keep feature specific constants and model classes under `src/pc_config/<feature>/model/`, and
  utilities under `src/pc_config/<feature>/utils/`.
- Keep code shared across features under `src/pc_config/shared/<feature>/{model,utils}/`.
- Keep each class in its own file unless the classes are tightly related.
- Keep `constant.py` limited to module-level constant values.
- Never use `Any`. Use concrete types, `TypedDict`, `Protocol`, or another explicit type.
- What to install or configure is data in `machine/`, not code.

## Steps

- Start other programs only through `context.runner`: `run` for changes, `output` for reading.
- Make every modification through `context.report.change`, so that `status` changes nothing.
- Applying twice must change nothing the second time.
- Offer what the user may not want as an `Item`, and check it with `context.wants`. Item keys are
  saved on each machine: renaming one brings back what the user left out.

## Logging

- Print for the user through `context.report`, which also logs. Log what helps to find a problem.
- Use the standard library `logging` API through the shared logging configuration, with one
  `logger = logging.getLogger(__name__)` per module.
- Put values in the message using lazy `%s` placeholders.
- Never log environment values, text passed on standard input, or contents of files.

## Tests

- Tests mimic the structure of `src/` and reach 100% coverage.
- Tests never start programs that change the machine: use `FakeRunner`.

## Required Checks

Run these commands at the end of every coding task, after all edits are complete:

```bash
uv run ruff format .
uv run ruff check .
uv run mypy src tests end2end
uv run pytest --cov=pc_config --cov-branch --cov-fail-under=100
```
