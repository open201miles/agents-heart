from pathlib import Path

import pytest


def pytest_configure(config: pytest.Config) -> None:
    """Anchor default basetemp at repo root so external CWDs are never polluted."""
    if config.option.basetemp is None:
        config.option.basetemp = str(Path(str(config.rootpath)) / ".pytest_temp")
