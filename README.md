# propertiesmodel

[![PyPI](https://img.shields.io/pypi/v/propertiesmodel.svg)](https://pypi.org/project/propertiesmodel/)
[![Python](https://img.shields.io/pypi/pyversions/propertiesmodel.svg)](https://pypi.org/project/propertiesmodel/)
[![CI](https://github.com/abbasfaamarzi/propertiesmodel/actions/workflows/properties.yml/badge.svg?branch=main)](https://github.com/abbasfaamarzi/propertiesmodel/actions/workflows/properties.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A fully typed Python utility library for **property-based models**, built on top of
[`basetypes`](https://pypi.org/project/basetypes/).

## Features

- Fully type-annotated (ships `py.typed`) and passes `mypy --strict`.
- Built on `basetypes` for deterministic SHA-256 hashing (`Hash`) and cursor-based navigation (`Iter`, `SetOperation`).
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

from propertiesmodel import PropertyDict, PropertyList, PropertySet

config = PropertyDict({"host": "localhost", "port": 8080})
print(config.host)        # attribute access -> "localhost"
print(config["port"])     # dict access -> 8080
print(config.hasher())    # deterministic SHA-256 hex digest

items = PropertyList(["alpha", "beta", "gamma"])
items.current_index = 1
print(items.next)         # "gamma"
print(items.previous)     # "alpha"

tags = PropertySet({"python", "django"})
print(tags.union(PropertySet({"flask"})) == {"python", "django", "flask"})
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