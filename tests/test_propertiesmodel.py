"""Tests for propertiesmodel."""

import propertiesmodel as pkg


def test_version():
    assert isinstance(pkg.__version__, str)
