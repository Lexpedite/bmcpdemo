from __future__ import annotations

from hypothesis import settings


# Run more generated inputs per property test by default.
# This applies to all tests that use @given(...).
settings.register_profile("bmcptest", max_examples=1000)
settings.load_profile("bmcptest")
