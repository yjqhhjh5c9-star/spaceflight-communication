# pytest shared fixtures for satellite communication simulation tests
# All test files under tests/ can use these fixtures automatically.

import pytest
import sys
from pathlib import Path

# Add project root and sim/ to path so tests can import sim.* modules
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_SIM_PATH = _PROJECT_ROOT / "sim"

sys.path.insert(0, str(_PROJECT_ROOT))
sys.path.insert(0, str(_SIM_PATH))


@pytest.fixture
def project_root():
    """Return the project root directory as a Path object."""
    return _PROJECT_ROOT


@pytest.fixture
def sim_path():
    """Return the sim/ source directory as a Path object."""
    return _SIM_PATH
