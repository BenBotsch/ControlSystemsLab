# Contributing

`develop` is the working branch and `main` contains releases. Commits follow [Conventional Commits](https://www.conventionalcommits.org/).

1. Choose a feature with the status `ready` in the [backlog](docs/planning/backlog.md).
2. Set its status to `in_progress` in the feature file and in the backlog in the same commit.
3. Work according to [AGENTS.md](AGENTS.md) and the [definition of done](docs/planning/definition-of-done.md).
4. Run the checks.

```sh
python scripts/validate_planning.py
python -m unittest discover -s tests
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
```

The first two commands need Python 3.12 and no further packages. The others need [uv](https://docs.astral.sh/uv/), which installs the locked tools. CI runs the planning checks and the examples on Ubuntu and the pytest tests on Ubuntu and Windows. Lint, type checks and the installed wheel join CI with [CTRL-07-01](docs/planning/features/CTRL-07-01-continuous-integration.md).
