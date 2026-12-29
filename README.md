# propertiesmodel

A Python utility library.

## Installation

```bash
pip install propertiesmodel
```

## Quick start

```python
import propertiesmodel as pkg

print(pkg.__version__)
```

## Development

```bash
git clone https://github.com/abbasfaamarzi/propertiesmodel.git
cd propertiesmodel
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
python -m ruff check src tests
python -m pytest
```

## Publishing a new release

```bash
git commit --allow-empty -m "chore(release): v0.1.0"
git push origin main
git tag v0.1.0
git push origin v0.1.0
```

The GitHub Actions workflow builds and publishes the package to PyPI via
Trusted Publishing (OIDC). No API token is required.

## License

MIT
