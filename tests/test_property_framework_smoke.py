from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st


def add_one(x: int) -> int:
    return x + 1


@given(st.integers())
def test_hypothesis_smoke_add_one_is_never_identity(x: int) -> None:
    # This is a simple smoke test to confirm Hypothesis is running under pytest.
    assert add_one(x) != x
