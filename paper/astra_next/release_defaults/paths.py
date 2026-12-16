"""Path eligibility fixed before inspecting the study distributions."""
from pathlib import PurePosixPath

DROP = {"test", "tests", "testing", "testing_tools", "testdata", "test_data", "fixtures",
        "example", "examples", "demo", "demos", "doc", "docs", "documentation", "build",
        "dist", "vendor", "vendored", "_vendor", "thirdparty", "third_party", "bench",
        "benchmark", "benchmarks", "scripts", "tools", "contrib", "generated", "_generated"}


def included(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or len(path.parts) < 2:
        return None
    parts = path.parts[1:]
    if parts[0] in ("src", "lib"):
        parts = parts[1:]
    if not parts or not parts[-1].endswith(".py"):
        return None
    if any(p.lower() in DROP or p.startswith(".") or p.endswith((".egg-info", ".dist-info"))
           for p in parts[:-1]):
        return None
    if parts[-1] in ("setup.py", "conftest.py", "test.py", "tests.py") or (
            parts[-1].startswith(("test_", ".")) or parts[-1].endswith("_test.py")):
        return None
    return "/".join(parts)
