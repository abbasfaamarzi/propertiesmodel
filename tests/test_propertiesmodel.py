"""Tests for propertiesmodel — PropertyList, PropertySet, PropertyDict.

Style: top-level test functions (matching tests/test_basetypes.py in basetypes).

Run:
    pytest tests/test_propertiesmodel.py -v
    python tests/test_propertiesmodel.py
"""

import pytest

import propertiesmodel as pkg
from propertiesmodel import PropertyDict, PropertyList, PropertySet

SAMPLE_LIST = ["alpha", "beta", "gamma", "delta"]
SAMPLE_SET = {"python", "django", "flask"}
SAMPLE_DICT = {"host": "localhost", "port": 8080, "debug": True}


# ═══════════════════════════════════════════════════════════════
# Package metadata
# ═══════════════════════════════════════════════════════════════


def test_version():
    assert isinstance(pkg.__version__, str)
    assert pkg.__version__ != ""


# ═══════════════════════════════════════════════════════════════
# PropertyList — inheritance
# ═══════════════════════════════════════════════════════════════


def test_propertylist_is_list_subclass():
    assert issubclass(PropertyList, list)
    assert isinstance(PropertyList(SAMPLE_LIST), list)


def test_propertylist_inherits_hash():
    p = PropertyList(SAMPLE_LIST)
    assert hasattr(p, "hasher")
    assert hasattr(p, "get_hash")
    assert hasattr(p, "is_valid")


def test_propertylist_inherits_iter():
    p = PropertyList(SAMPLE_LIST)
    for attr in (
        "first_element",
        "last_element",
        "next",
        "previous",
        "current_index",
        "current_index_value",
        "move_element",
        "set_current_index",
        "both_end_of_the_list",
    ):
        assert hasattr(p, attr), f"PropertyList missing {attr}"


# ═══════════════════════════════════════════════════════════════
# PropertyList — hash
# ═══════════════════════════════════════════════════════════════


def test_propertylist_hasher_returns_hex():
    h = PropertyList(SAMPLE_LIST).hasher()
    assert isinstance(h, str)
    assert len(h) == 64


def test_propertylist_hasher_deterministic():
    p1 = PropertyList([1, 2, 3])
    p2 = PropertyList([1, 2, 3])
    assert p1.hasher() == p2.hasher()


def test_propertylist_hasher_changes_with_order():
    assert PropertyList([1, 2]).hasher() != PropertyList([2, 1]).hasher()


def test_propertylist_is_valid_true():
    p = PropertyList(SAMPLE_LIST)
    assert p.is_valid(SAMPLE_LIST, p.hasher())


def test_propertylist_is_valid_false():
    p = PropertyList(SAMPLE_LIST)
    assert not p.is_valid(["other"], p.hasher())


# ═══════════════════════════════════════════════════════════════
# PropertyList — navigation
# ═══════════════════════════════════════════════════════════════


def test_propertylist_first_and_last():
    p = PropertyList(SAMPLE_LIST)
    assert p.first_element == "alpha"
    assert p.last_element == "delta"


def test_propertylist_current_index_value():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = 1
    assert p.current_index_value == "beta"


def test_propertylist_next_moves_forward():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = 1
    assert p.next == "gamma"


def test_propertylist_previous_moves_backward():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = 2
    assert p.previous == "beta"


def test_propertylist_next_at_end_raises_when_no_loop():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = len(p) - 1
    p.loop = False
    with pytest.raises(StopIteration):
        _ = p.next


def test_propertylist_next_at_end_wraps_when_loop():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = len(p) - 1
    p.loop = True
    assert p.next == p.first_element


def test_propertylist_previous_at_start_raises_when_no_loop():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = 0
    p.loop = False
    with pytest.raises(StopIteration):
        _ = p.previous


def test_propertylist_previous_at_start_wraps_when_loop():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = 0
    p.loop = True
    assert p.previous == p.last_element


def test_propertylist_next_works_with_duplicate_values():
    """Regression: next must compare indices, not values."""
    p = PropertyList(["a", "b", "a"])
    p.current_index = 0
    p.loop = False
    # "a" == last_element ("a"), but index 0 != 2 → must still advance
    assert p.next == "b"


def test_propertylist_set_current_index_in_range():
    p = PropertyList(SAMPLE_LIST)
    p.set_current_index(2)
    assert p.current_index == 2


def test_propertylist_set_current_index_out_of_range():
    p = PropertyList(SAMPLE_LIST)
    with pytest.raises(IndexError):
        p.set_current_index(99)


def test_propertylist_move_element():
    p = PropertyList(SAMPLE_LIST)
    p.move_element(0, 2)
    assert p == ["beta", "gamma", "alpha", "delta"]


def test_propertylist_move_current_to_index():
    p = PropertyList(SAMPLE_LIST)
    p.current_index = 0
    p.move_element(p.current_index, 2)
    assert p.index("alpha") == 2


def test_propertylist_both_end_of_the_list_single_element():
    p = PropertyList(["only"])
    p.current_index = 0
    assert p.both_end_of_the_list()
    p2 = PropertyList(SAMPLE_LIST)
    p2.current_index = 0
    assert not p2.both_end_of_the_list()


def test_propertylist_standard_list_operations():
    p = PropertyList([1, 2, 3])
    p.append(4)
    p.insert(0, 0)
    assert len(p) == 5
    assert p.pop() == 4
    assert sum(p) == 6
    assert p[1:3] == [1, 2]


# ═══════════════════════════════════════════════════════════════
# PropertySet — inheritance
# ═══════════════════════════════════════════════════════════════


def test_propertyset_is_set_subclass():
    assert issubclass(PropertySet, set)
    assert isinstance(PropertySet(SAMPLE_SET), set)


def test_propertyset_inherits_hash():
    s = PropertySet(SAMPLE_SET)
    assert hasattr(s, "hasher")
    assert hasattr(s, "get_hash")
    assert hasattr(s, "is_valid")


def test_propertyset_inherits_set_operation():
    s = PropertySet(SAMPLE_SET)
    for attr in (
        "union",
        "intersection",
        "difference",
        "symmetric_difference",
        "add_element",
        "remove_element",
        "contains",
        "clear_set",
        "get_elements",
    ):
        assert hasattr(s, attr), f"PropertySet missing {attr}"


# ═══════════════════════════════════════════════════════════════
# PropertySet — hash
# ═══════════════════════════════════════════════════════════════


def test_propertyset_hasher_returns_hex():
    h = PropertySet(SAMPLE_SET).hasher()
    assert isinstance(h, str)
    assert len(h) == 64


def test_propertyset_hasher_deterministic():
    # set iteration order is implementation-defined; hasher must sort
    s1 = PropertySet({"a", "b", "c"})
    s2 = PropertySet({"c", "b", "a"})
    assert s1.hasher() == s2.hasher()


def test_propertyset_is_valid_true():
    s = PropertySet(SAMPLE_SET)
    assert s.is_valid(SAMPLE_SET, s.hasher())


def test_propertyset_is_valid_false():
    s = PropertySet(SAMPLE_SET)
    assert not s.is_valid({"other"}, s.hasher())


# ═══════════════════════════════════════════════════════════════
# PropertySet — set algebra
# ═══════════════════════════════════════════════════════════════


def test_propertyset_union():
    a = PropertySet({"python", "django"})
    b = PropertySet({"django", "flask"})
    assert a.union(b) == {"python", "django", "flask"}


def test_propertyset_intersection():
    a = PropertySet(SAMPLE_SET)
    b = PropertySet({"django", "flask"})
    assert a.intersection(b) == {"django", "flask"}


def test_propertyset_difference():
    a = PropertySet(SAMPLE_SET)
    b = PropertySet({"django"})
    assert a.difference(b) == {"python", "flask"}


def test_propertyset_symmetric_difference():
    a = PropertySet(SAMPLE_SET)
    b = PropertySet({"django", "fastapi"})
    assert a.symmetric_difference(b) == {"python", "flask", "fastapi"}


def test_propertyset_add_element():
    s = PropertySet()
    s.add_element("rust")
    assert "rust" in s


def test_propertyset_remove_element():
    s = PropertySet({"rust", "go"})
    s.remove_element("rust")
    assert "rust" not in s
    assert "go" in s


def test_propertyset_remove_element_missing_is_noop():
    s = PropertySet({"rust"})
    s.remove_element("not-present")  # must not raise
    assert s == {"rust"}


def test_propertyset_contains():
    s = PropertySet(SAMPLE_SET)
    assert s.contains("python")
    assert not s.contains("rust")


def test_propertyset_clear_set():
    s = PropertySet(SAMPLE_SET)
    s.clear_set()
    assert len(s) == 0


def test_propertyset_get_elements():
    s = PropertySet(SAMPLE_SET)
    elements = s.get_elements()
    # get_elements may return a set/PropertySet or a list
    assert set(elements) == SAMPLE_SET


# ═══════════════════════════════════════════════════════════════
# PropertyDict — inheritance
# ═══════════════════════════════════════════════════════════════


def test_propertydict_is_dict_subclass():
    assert issubclass(PropertyDict, dict)
    assert isinstance(PropertyDict(SAMPLE_DICT), dict)


def test_propertydict_inherits_hash():
    d = PropertyDict(SAMPLE_DICT)
    assert hasattr(d, "hasher")
    assert hasattr(d, "get_hash")
    assert hasattr(d, "is_valid")


def test_propertydict_inherits_dict_object():
    d = PropertyDict(SAMPLE_DICT)
    assert hasattr(d, "__getattr__")
    assert hasattr(d, "__setattr__")


# ═══════════════════════════════════════════════════════════════
# PropertyDict — hash
# ═══════════════════════════════════════════════════════════════


def test_propertydict_hasher_returns_hex():
    h = PropertyDict(SAMPLE_DICT).hasher()
    assert isinstance(h, str)
    assert len(h) == 64


def test_propertydict_hasher_deterministic():
    d1 = PropertyDict({"a": 1, "b": 2})
    d2 = PropertyDict({"b": 2, "a": 1})
    assert d1.hasher() == d2.hasher()


def test_propertydict_is_valid_true():
    d = PropertyDict(SAMPLE_DICT)
    assert d.is_valid(SAMPLE_DICT, d.hasher())


def test_propertydict_is_valid_false():
    d = PropertyDict(SAMPLE_DICT)
    assert not d.is_valid({"host": "other"}, d.hasher())


# ═══════════════════════════════════════════════════════════════
# PropertyDict — attribute access
# ═══════════════════════════════════════════════════════════════


def test_propertydict_attribute_read():
    d = PropertyDict(SAMPLE_DICT)
    assert d.host == "localhost"
    assert d.port == 8080
    assert d.debug is True


def test_propertydict_attribute_write_stores_in_dict():
    d = PropertyDict()
    d.timeout = 30
    assert d["timeout"] == 30
    assert d.timeout == 30


def test_propertydict_missing_attribute_raises():
    d = PropertyDict(SAMPLE_DICT)
    with pytest.raises(AttributeError):
        _ = d.nonexistent


def test_propertydict_method_not_shadowed():
    """A dict key named like a method must not hide the method."""
    d = PropertyDict({"keys": "value"})
    assert callable(d.keys)        # method still callable
    assert d["keys"] == "value"    # data still accessible


def test_propertydict_attribute_and_dict_write_are_equivalent():
    d1 = PropertyDict()
    d1.a = 1
    d2 = PropertyDict()
    d2["a"] = 1
    assert d1 == d2


def test_propertydict_dict_operations_preserved():
    d = PropertyDict(SAMPLE_DICT)
    assert d.get("host") == "localhost"
    assert d.get("missing", "default") == "default"
    assert "port" in d
    assert len(d) == 3
    assert d["port"] == 8080


# ═══════════════════════════════════════════════════════════════
# Cross-type consistency
# ═══════════════════════════════════════════════════════════════


def test_hash_is_valid_roundtrip_for_all_types():
    for obj, raw in [
        (PropertyList(SAMPLE_LIST), SAMPLE_LIST),
        (PropertySet(SAMPLE_SET), SAMPLE_SET),
        (PropertyDict(SAMPLE_DICT), SAMPLE_DICT),
    ]:
        h = obj.hasher()
        assert obj.is_valid(raw, h), f"roundtrip failed for {type(obj).__name__}"


def test_hash_rejects_tampered_data():
    for obj, tampered in [
        (PropertyList(SAMPLE_LIST), ["tampered"]),
        (PropertySet(SAMPLE_SET), {"tampered"}),
        (PropertyDict(SAMPLE_DICT), {"tampered": "yes"}),
    ]:
        h = obj.hasher()
        assert not obj.is_valid(tampered, h), f"tamper not detected for {type(obj).__name__}"


def test_all_types_have_hash_api():
    for obj in (
        PropertyList(SAMPLE_LIST),
        PropertySet(SAMPLE_SET),
        PropertyDict(SAMPLE_DICT),
    ):
        assert callable(obj.hasher)
        assert callable(obj.get_hash)
        assert callable(obj.is_valid)


# ═══════════════════════════════════════════════════════════════
# Entry point — python tests/test_propertiesmodel.py
# ═══════════════════════════════════════════════════════════════


def main() -> int:
    """Run this test file directly (no need to invoke `pytest` manually)."""
    import sys

    args = sys.argv[1:] or ["-v", __file__]
    return pytest.main(args)


if __name__ == "__main__":
    raise SystemExit(main())

