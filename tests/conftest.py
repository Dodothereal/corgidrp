"""
Shared pytest fixtures for corgidrp tests.

Session-scoped fixtures eliminate redundant data generation and significantly
improve test suite performance.
"""
import pytest
import os
import tempfile
import pathlib

# Set up worker-specific temp directory AT MODULE IMPORT TIME (before corgidrp imports)
_worker_id = os.environ.get('PYTEST_XDIST_WORKER', 'master')
if _worker_id != 'master':
    # Create unique temp directory for this worker
    worker_tmp = pathlib.Path(tempfile.mkdtemp(prefix=f'corgidrp_worker_{_worker_id}_'))
    os.environ['CORGIDRP_WORKER_TMP'] = str(worker_tmp)
    print(f"Worker {_worker_id} using temp dir: {worker_tmp}")


def pytest_collection_modifyitems(config, items):
    """
    Modify test collection to handle serial marker with pytest-xdist.

    Tests marked with @pytest.mark.serial are sorted by file and line number
    to ensure they run in the correct order when using --dist loadscope.

    Note: You MUST use `pytest -n auto --dist loadscope` for serial tests to work correctly.
    The loadscope distribution ensures all tests from the same module run on the same worker
    in collection order, which is critical for tests with module-level state dependencies.

    Args:
        config: pytest Config object containing configuration values
        items: list of pytest Item objects representing collected tests
    """
    # Sort all items to ensure consistent ordering
    # Particularly important for serial tests that depend on execution order
    items.sort(key=lambda item: (item.nodeid.split("::")[0], item.location[1]))
