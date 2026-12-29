# This is a generated file.
import json

from basetypes import Hash, SetOperation


class PropertySet(Hash, SetOperation, set):
    """
    Set with hashing (Hash) and set algebra (SetOperation).

    Overrides get_hash so that `hasher()` works on sets:
    Python's set is not JSON-serializable, so we sort the elements
    by their canonical JSON representation before hashing. This
    guarantees deterministic hashes regardless of set iteration order.
    """

    @staticmethod
    def get_hash(data):
        if isinstance(data, (set, frozenset)):
            data = sorted(
                data,
                key=lambda x: json.dumps(x, sort_keys=True, default=str),
            )
        return Hash.get_hash(data)
