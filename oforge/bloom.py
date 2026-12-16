from __future__ import annotations

import hashlib
import math

# ═══════════════════════════════════════════════════════════════
# BLOOM FILTER  (memory-efficient deduplication)
# ═══════════════════════════════════════════════════════════════


class BloomFilter:
    """
    Space-efficient probabilistic set membership test.
    False-positive rate ≈ 0.1 % at default settings.
    Uses no external libs — pure stdlib.
    """

    def __init__(self, capacity: int = 10_000_000, error_rate: float = 0.001):
        self.capacity   = capacity
        self.error_rate = error_rate
        self.size       = self._optimal_size(capacity, error_rate)
        self.hash_count = self._optimal_hashes(self.size, capacity)
        self._bits      = bytearray(math.ceil(self.size / 8))
        self._count     = 0

    @staticmethod
    def _optimal_size(n: int, p: float) -> int:
        return max(1, int(-n * math.log(p) / (math.log(2) ** 2)))

    @staticmethod
    def _optimal_hashes(m: int, n: int) -> int:
        return max(1, round((m / n) * math.log(2)))

    def _hashes(self, item: str):
        raw = item.encode("utf-8")
        for i in range(self.hash_count):
            digest = hashlib.md5(raw + i.to_bytes(2, "big")).digest()
            yield int.from_bytes(digest[:4], "big") % self.size

    def add(self, item: str) -> None:
        for bit in self._hashes(item):
            self._bits[bit >> 3] |= 1 << (bit & 7)
        self._count += 1

    def __contains__(self, item: str) -> bool:
        return all(
            self._bits[bit >> 3] & (1 << (bit & 7))
            for bit in self._hashes(item)
        )

    def __len__(self) -> int:
        return self._count
