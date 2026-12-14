# Testing

Verify the Python package without downloading a model. See the [README](../README.md) for installation, [Usage](usage.md) for live inference and [Architecture](architecture.md) for the request sequence.


---



## Table of Contents

- [Setup](#setup)
- [Automated Tests](#automated-tests)
- [Test Selection](#test-selection)
- [Coverage](#coverage)
- [Important Notes](#important-notes)


---



## Setup

Run all commands from the repository root in Bash with uv installed. The locked development group includes pytest, pytest-cov, Ruff and mypy.

```bash
uv sync --locked --python 3.12
```

Integration tests require permission to bind an ephemeral loopback port. The fixture starts and stops its own HTTP server.


---



## Automated Tests

| File | Checks |
|---|---|
| [test_cities.py](../tests/unit/test_cities.py) | Stable ranking, input constraints, response schemas and score bounds |
| [test_data_processor.py](../tests/unit/test_data_processor.py) | JSON diagnostics, selection limits and input snapshots |
| [test_cli.py](../tests/integration/test_cli.py) | CLI subprocess, HTTP requests, invalid responses and both report formats |

Run the complete suite and static checks after setup.

```bash
uv run --locked pytest
uv run --locked ruff check .
uv run --locked mypy agent
```

With Make installed, `make check` runs the same checks. The [CI workflow](../.github/workflows/checks.yml) runs this target on pushes and pull requests.


---



## Test Selection

After setup, select a level by directory, a case by node ID, or list cases without running them.

```bash
uv run --locked pytest tests/unit
uv run --locked pytest tests/integration
uv run --locked pytest tests/integration/test_cli.py::test_reports
uv run --locked pytest --collect-only -q
```

Pytest reports skipped cases separately. An empty selection exits with status `5`.


---



## Coverage

After setup, run the suite with fresh branch and statement counters. The configuration in [pyproject.toml](../pyproject.toml) includes the CLI subprocess and restricts measurement to `agent/`, excluding tests, fixtures and generated reports.

```bash
uv run --locked pytest --cov=agent --cov-branch --cov-report=term-missing --cov-report=html
```

The terminal lists uncovered lines and branches. On a machine with a graphical browser, open the generated HTML report from the same directory.

```bash
uv run --locked python -m webbrowser -t "file://$PWD/htmlcov/index.html"
```


---



> ## IMPORTANT NOTES
>
> The integration fixture sends scripted responses through the real Ollama client. A passing run verifies request contents, response handling and exports. Model availability and recommendation quality require a separate live run.
