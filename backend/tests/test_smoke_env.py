import fastapi
import httpx
import pydantic
import z3

import axiomforge
import axiomforge.api
import axiomforge.engine


def test_runtime_dependencies_and_packages_import() -> None:
    assert hasattr(axiomforge, "__version__")
    assert axiomforge.__version__ == "0.1.0"
    assert z3.get_version_string()
    assert pydantic.__version__.startswith("2.")
    assert fastapi.__version__
    assert httpx.__version__
