# propertiesmodel


## Features

- Fully type-annotated (ships `py.typed`) and passes `mypy --strict`.
- Built on `basetypes` for ...
- Supports Python 3.10 – 3.13.
- No runtime dependencies beyond `basetypes`.

## Installation

```bash
pip install propertiesmodel
```

Requires Python 3.10 or newer.

## Quick start

```python
import propertiesmodel

print(propertiesmodel.__version__)

# TODO: replace with a real example, e.g.:
# from propertiesmodel import Model
# model = Model(...)
```

## Development

```bash
git clone https://github.com/abbasfaamarzi/propertiesmodel.git
cd propertiesmodel

python -m venv .venv
# Windows:        .venv\Scripts\activate
# Linux / macOS:  source .venv/bin/activate

python -m pip install -e ".[dev]"

python -m ruff check src tests
python -m mypy src/propertiesmodel
python -m pytest --cov=propertiesmodel --cov-report=term-missing
```

## Releasing

The package version is derived from Git tags by `setuptools-scm`; there is no
hard-coded version to bump.

```bash
git tag v0.1.0
git push origin v0.1.0
```

Pushing a `v*` tag triggers the `Properties` workflow, which:

1. runs the test suite on Python 3.10–3.13,
2. builds the wheel and sdist,
3. publishes them to PyPI via Trusted Publishing (OIDC) — no API token needed.

## License

MIT