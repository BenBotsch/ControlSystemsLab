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
uv run --locked pytest -m network
```

The first two commands need Python 3.12 and no further packages. The others need [uv](https://docs.astral.sh/uv/), which installs the locked tools and fetches the ResearchKit package with Git. The last command builds the wheel, installs it in a fresh environment and needs network access. CI runs the planning checks, the examples, lint and type checks on Ubuntu. The pytest tests run on Ubuntu and Windows with Python 3.12 and 3.13, and the installed wheel runs on both systems with Python 3.12. After a push to `develop` or `main` CI also checks the locked dependencies except the ResearchKit package for known vulnerabilities and stores an SBOM for 30 days.
