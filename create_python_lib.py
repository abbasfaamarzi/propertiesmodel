#!/usr/bin/env python3
"""
create_python_lib.py
--------------------
ساخت اسکلت استاندارد یک کتابخانه‌ی پایتون قابل انتشار در PyPI.

استفاده:
    python create_python_lib.py
    python create_python_lib.py --name mylib
    python create_python_lib.py --name mylib --workflow-name ci.yml
    python create_python_lib.py --name mylib --workflow-name build.yml --extra-workflows "docs.yml,release.yml"
    python create_python_lib.py --name mylib --author "Ali Rezaei" --email "ali@example.com" --github alirezaei
    python create_python_lib.py --name mylib --path D:\\projects
    python create_python_lib.py --name mylib --path . --allow-existing
    python create_python_lib.py --name mylib --dependencies "requests>=2.0 numpy pandas"
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# کمک‌تابع‌ها
# ---------------------------------------------------------------------------

def normalize_package_name(name: str) -> str:
    """نام پروژه را به یک نام معتبر پکیج پایتون تبدیل می‌کند."""
    name = name.strip().lower()
    name = re.sub(r"[\s\-]+", "_", name)
    name = re.sub(r"[^a-z0-9_]", "", name)
    if not name:
        raise ValueError("نام پروژه نامعتبر است.")
    if name[0].isdigit():
        raise ValueError("نام پکیج نمی‌تواند با عدد شروع شود.")
    return name


def normalize_dist_name(name: str) -> str:
    """نام توزیع (Distribution Name) برای PyPI: خط تیره به جای زیرخط."""
    return normalize_package_name(name).replace("_", "-")


def normalize_workflow_name(name: str) -> str:
    """نام فایل ورک‌فلو را نرمال می‌کند و در صورت نبودن پسوند، .yml اضافه می‌کند."""
    name = name.strip()
    if not name:
        return ""
    if not name.endswith((".yml", ".yaml")):
        name += ".yml"
    return name


def ask(prompt: str, default: str = "") -> str:
    value = input(f"{prompt}" + (f" [{default}]" if default else "") + ": ").strip()
    return value or default


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  + {path}")


def parse_dependencies(raw: str) -> list[str]:
    """ورودی وابستگی‌ها را به لیست تمیز تبدیل می‌کند."""
    if not raw:
        return []
    return [dep.strip() for dep in raw.split() if dep.strip()]


# ---------------------------------------------------------------------------
# محتوای فایل‌ها
# ---------------------------------------------------------------------------

def ci_yml(project: str, python_versions: list[str]) -> str:
    py_list = ", ".join(f'"{v}"' for v in python_versions)
    return f'''name: CI and Publish

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: [{py_list}]
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # الزامی برای setuptools-scm
      - uses: actions/setup-python@v5
        with:
          python-version: ${{{{ matrix.python }}}}
      - run: python -m pip install -e ".[dev]"
      - run: python -m ruff check src tests
      - run: python -m pytest --cov={project} --cov-report=term-missing

  publish:
    needs: test
    if: startsWith(github.ref, 'refs/tags/v')
    runs-on: ubuntu-latest
    permissions:
      id-token: write   # الزامی برای Trusted Publishing (OIDC)
      contents: read
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "{python_versions[-1]}"
      - name: Build package
        run: |
          python -m pip install --upgrade build
          python -m build
      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
'''


def extra_workflow_yml(workflow_file: str) -> str:
    """
    محتوای ساده و قابل‌گسترش برای یک ورک‌فلو اضافی.
    نام job از نام فایل مشتق می‌شود و به کاراکترهای مجاز YAML تمیز می‌شود.
    """
    stem = workflow_file.rsplit(".", 1)[0] if "." in workflow_file else workflow_file
    display = stem.replace("_", " ").replace("-", " ").title()
    safe_job = re.sub(r"[^a-zA-Z0-9_-]", "_", stem) or "job"
    if safe_job[0].isdigit():
        safe_job = "_" + safe_job

    return f'''name: {display}

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

jobs:
  {safe_job}:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: TODO
        run: echo "Implement the {display} workflow."
'''


def pyproject_toml(
    project: str,
    dist_name: str,
    description: str,
    author: str,
    email: str,
    github_user: str,
    python_min: str,
    python_versions: list[str],
    dependencies: list[str],
) -> str:
    classifiers = "\n".join(
        f'    "Programming Language :: Python :: {v}",' for v in python_versions
    )
    target_py = "py" + python_min.replace(".", "")

    if dependencies:
        deps_block = (
            "dependencies = [\n"
            + "\n".join(f'    "{d}",' for d in dependencies)
            + "\n]"
        )
    else:
        deps_block = "dependencies = []"

    return f'''[build-system]
requires = [
    "setuptools>=80",
    "setuptools-scm[simple]>=9.2",
]
build-backend = "setuptools.build_meta"

[project]
name = "{dist_name}"
description = "{description}"
readme = "README.md"
requires-python = ">={python_min}"
license = "MIT"
authors = [
    {{ name = "{author}", email = "{email}" }},
]
keywords = []
classifiers = [
    "Programming Language :: Python :: 3",
{classifiers}
    "Operating System :: OS Independent",
]

dynamic = ["version"]

{deps_block}

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=5.0",
    "ruff>=0.6",
    "mypy>=1.11",
]

[project.urls]
Homepage = "https://github.com/{github_user}/{project}"
Repository = "https://github.com/{github_user}/{project}"
"Bug Tracker" = "https://github.com/{github_user}/{project}/issues"

[tool.setuptools]
package-dir = {{ "" = "src" }}

[tool.setuptools.packages.find]
where = ["src"]
include = ["{project}*"]
exclude = ["tests*"]

[tool.setuptools_scm]
version_file = "src/{project}/_version.py"
fallback_version = "0.0.0"
local_scheme = "no-local-version"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra -q"

[tool.ruff]
line-length = 100
target-version = "{target_py}"

[tool.mypy]
python_version = "{python_min}"
strict = true
'''


def gitignore() -> str:
    return '''# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Distribution / packaging
build/
dist/
*.egg-info/
.eggs/

# Virtual environments
.venv/
venv/
env/
ENV/

# Tooling
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store
Thumbs.db

# setuptools-scm generated file
src/*/_version.py
'''


def readme_md(project: str, dist_name: str, description: str, github_user: str) -> str:
    """محتوای README.md را برمی‌گرداند."""
    lines = [
        f"# {project}",
        "",
        description,
        "",
        "## Installation",
        "",
        "```bash",
        f"pip install {dist_name}",
        "```",
        "",
        "## Quick start",
        "",
        "```python",
        f"import {project} as pkg",
        "",
        "print(pkg.__version__)",
        "```",
        "",
        "## Development",
        "",
        "```bash",
        f"git clone https://github.com/{github_user}/{project}.git",
        f"cd {project}",
        "python -m venv .venv",
        r"# Windows: .venv\Scripts\activate",
        "# Linux/macOS: source .venv/bin/activate",
        'pip install -e ".[dev]"',
        "python -m ruff check src tests",
        "python -m pytest",
        "```",
        "",
        "## Publishing a new release",
        "",
        "```bash",
        'git commit --allow-empty -m "chore(release): v0.1.0"',
        "git push origin main",
        "git tag v0.1.0",
        "git push origin v0.1.0",
        "```",
        "",
        "The GitHub Actions workflow builds and publishes the package to PyPI via",
        "Trusted Publishing (OIDC). No API token is required.",
        "",
        "## License",
        "",
        "MIT",
        "",
    ]
    return "\n".join(lines)


def license_mit(author: str) -> str:
    year = datetime.now().year
    return f'''MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''


def init_py(project: str) -> str:
    return f'''"""{project} package."""

from ._version import __version__

__all__ = ["__version__"]
'''


def test_py(project: str) -> str:
    return f'''"""Tests for {project}."""

import {project} as pkg


def test_version():
    assert isinstance(pkg.__version__, str)
'''


def demo_py(project: str) -> str:
    return f'''"""
Demo / manual test for {project}.
Run:
    python demo_{project}.py
"""

import {project} as pkg


def main() -> None:
    print("version:", pkg.__version__)


if __name__ == "__main__":
    main()
'''


# ---------------------------------------------------------------------------
# ساخت ساختار
# ---------------------------------------------------------------------------

def create_project(
    name: str,
    path: Path,
    author: str,
    email: str,
    github_user: str,
    description: str,
    python_min: str,
    python_versions: list[str],
    dependencies: list[str],
    workflow_name: str = "ci.yml",
    extra_workflows: list[str] | None = None,
    allow_existing: bool = False,
) -> Path:
    project = normalize_package_name(name)
    dist_name = normalize_dist_name(name)
    root = path / project
    extra_workflows = extra_workflows or []

    if root.exists() and not allow_existing:
        raise FileExistsError(
            f"دایرکتوری مقصد از قبل وجود دارد: {root}\n"
            f"برای ساخت داخل همان پوشه از --allow-existing استفاده کنید."
        )

    if root.exists():
        print(f"⚠ پوشه از قبل وجود دارد؛ ساختار داخل آن ساخته می‌شود: {root}\n")
    else:
        print(f"\nساخت پروژه «{dist_name}» در {root}\n")

    src_pkg = root / "src" / project
    tests = root / "tests"
    workflows_dir = root / ".github" / "workflows"

    # --- ورک‌فلو اصلی ---
    primary_wf = normalize_workflow_name(workflow_name) or "ci.yml"
    write_file(workflows_dir / primary_wf, ci_yml(project, python_versions))

    # --- ورک‌فلوهای اضافی ---
    seen_wf: set[str] = {primary_wf.lower()}
    for wf in extra_workflows:
        wf_norm = normalize_workflow_name(wf)
        if not wf_norm or wf_norm.lower() in seen_wf:
            continue
        seen_wf.add(wf_norm.lower())
        write_file(workflows_dir / wf_norm, extra_workflow_yml(wf_norm))

    write_file(root / "pyproject.toml",
               pyproject_toml(project, dist_name, description, author, email,
                              github_user, python_min, python_versions,
                              dependencies))
    write_file(root / ".gitignore", gitignore())
    write_file(root / "README.md",
               readme_md(project, dist_name, description, github_user))
    write_file(root / "LICENSE", license_mit(author))

    write_file(src_pkg / "__init__.py", init_py(project))
    write_file(tests / f"test_{project}.py", test_py(project))
    write_file(root / f"demo_{project}.py", demo_py(project))

    print("\n✅ ساختار پروژه با موفقیت ساخته شد.")
    print(f"\nورک‌فلو اصلی: {primary_wf}")
    if extra_workflows:
        print("ورک‌فلوهای اضافی:")
        for wf in sorted(seen_wf - {primary_wf.lower()}):
            print(f"  - {wf}")

    if dependencies:
        print("\nوابستگی‌های ثبت‌شده در pyproject.toml:")
        for d in dependencies:
            print(f"  - {d}")
    else:
        print("\nهیچ وابستگی‌ای ثبت نشد (dependencies = []).")
    print(f"\nماژول‌های خود را در src/{project}/ اضافه کنید و در __init__.py صادر کنید.")
    print("\nگام‌های بعدی:")
    print(f"  cd {root}")
    print("  git init")
    print("  git add .")
    print('  git commit -m "chore: initial project scaffold"')
    print("  git branch -M main")
    print(f"  git remote add origin https://github.com/{github_user}/{project}.git")
    print("  git push -u origin main")
    print("\nسپس در PyPI یک Pending Publisher بسازید:")
    print(f"  PyPI Project Name : {dist_name}")
    print(f"  Owner             : {github_user}")
    print(f"  Repository name   : {project}")
    print(f"  Workflow name     : {primary_wf}")
    print("  Environment name  : (خالی)")
    print("\nبرای انتشار اولین نسخه:")
    print('  git commit --allow-empty -m "chore(release): v0.1.0"')
    print("  git push origin main")
    print("  git tag v0.1.0")
    print("  git push origin v0.1.0")
    return root


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="ساخت اسکلت استاندارد کتابخانه‌ی پایتون برای انتشار در PyPI"
    )
    parser.add_argument("--name", help="نام پروژه (در صورت نبود، تعاملی پرسیده می‌شود)")
    parser.add_argument("--path", default=".", help="مسیر والد (پیش‌فرض: پوشه جاری)")
    parser.add_argument (
        "--author" , default = "abbasfaramarzi" , help = "نام نویسنده (پیش‌فرض: abbasfaramarzi)"
        )
    parser.add_argument (
        "--email" , default = "abbasfaramarzi6868@gmail.com" ,
        help = "ایمیل نویسنده (پیش‌فرض: abbasfaramarzi6868@gmail.com)"
        )
    parser.add_argument (
        "--github" , default = "abbasfaamarzi" , help = "نام کاربری گیت‌هاب (پیش‌فرض: abbasfaamarzi)"
        )
    parser.add_argument("--description", default="A Python utility library.",
                        help="توضیح کوتاه پروژه")
    parser.add_argument("--python-min", default="3.10", help="حداقل نسخه پایتون")
    parser.add_argument("--python-versions", default="3.10,3.11,3.12,3.13",
                        help="نسخه‌های ماتریس تست، با کاما جدا شده")
    parser.add_argument("--dependencies", default="",
                        help="وابستگی‌ها با فاصله جدا شوند؛ مثلاً 'requests>=2.0 numpy'")
    parser.add_argument("--workflow-name", default=None,
                        help="نام فایل ورک‌فلو اصلی گیت‌هاب (پیش‌فرض: ci.yml)")
    parser.add_argument("--extra-workflows", default=None,
                        help="ورک‌فلوهای اضافی، با کاما جدا شده (مثلاً 'docs.yml,release.yml')")
    parser.add_argument("--allow-existing", action="store_true",
                        help="اگر پوشه‌ی پروژه از قبل وجود دارد، داخل آن بساز")

    args = parser.parse_args()

    try:
        name = args.name or ask("نام پروژه (package name)")
        if not name:
            raise ValueError("نام پروژه الزامی است.")

        author = args.author or ask("نام نویسنده", "Your Name")
        email = args.email or ask("ایمیل نویسنده", "you@example.com")
        github_user = args.github or ask("نام کاربری گیت‌هاب", "yourusername")
        description = args.description or ask("توضیح کوتاه پروژه",
                                              "A Python utility library.")
        python_min = args.python_min or ask("حداقل نسخه پایتون", "3.10")
        versions_raw = args.python_versions or ask(
            "نسخه‌های ماتریس تست (با کاما)", "3.10,3.11,3.12,3.13"
        )
        python_versions = [v.strip() for v in versions_raw.split(",") if v.strip()]

        deps_raw = args.dependencies or ask(
            "وابستگی‌ها (با فاصله جدا کنید، خالی = بدون وابستگی)", ""
        )
        dependencies = parse_dependencies(deps_raw)

        # --- نام ورک‌فلو اصلی (تعاملی اگر پارامتر داده نشده باشد) ---
        workflow_name = (
            args.workflow_name
            if args.workflow_name is not None
            else ask("نام فایل ورک‌فلو اصلی گیت‌هاب", "ci.yml")
        )
        workflow_name = normalize_workflow_name(workflow_name) or "ci.yml"

        # --- ورک‌فلوهای اضافی ---
        extra_raw = (
            args.extra_workflows
            if args.extra_workflows is not None
            else ask("ورک‌فلوهای اضافی (با کاما جدا کنید، خالی = بدون)", "")
        )
        extra_workflows = [w.strip() for w in extra_raw.split(",") if w.strip()]

        create_project(
            name=name,
            path=Path(args.path).resolve(),
            author=author,
            email=email,
            github_user=github_user,
            description=description,
            python_min=python_min,
            python_versions=python_versions,
            dependencies=dependencies,
            workflow_name=workflow_name,
            extra_workflows=extra_workflows,
            allow_existing=args.allow_existing,
        )
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"\n❌ خطا: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())