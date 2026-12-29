# propertiesmodel

[![PyPI](https://img.shields.io/pypi/v/propertiesmodel.svg)](https://pypi.org/project/propertiesmodel/)
[![Python](https://img.shields.io/pypi/pyversions/propertiesmodel.svg)](https://pypi.org/project/propertiesmodel/)
[![CI](https://github.com/abbasfaamarzi/propertiesmodel/actions/workflows/properties.yml/badge.svg?branch=main)](https://github.com/abbasfaamarzi/propertiesmodel/actions/workflows/properties.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A fully typed Python utility library for **property-based models**, built on top of
[`basetypes`](https://pypi.org/project/basetypes/).

> ⚠️ توضیح یک‌خطی بالا را با هدف واقعی پروژه‌ات جایگزین کن.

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