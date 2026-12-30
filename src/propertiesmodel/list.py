from basetypes import Hash, Iter


class PropertyList(Hash, Iter, list):
    def set_current_index(self, idx: int) -> None:
        length = len(self)
        if idx < 0:
            idx += length
        if idx < 0 or idx >= length:
            raise IndexError(f"index {idx} out of range for length {length}")
        self.current_index = idx

    def both_end_of_the_list(self) -> bool:
        return len(self) == 1 and self.current_index == 0
