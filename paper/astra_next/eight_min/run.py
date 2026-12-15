"""Compile and run one standard C++17 proof in a disposable local directory."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
flags = ["-O3", "-std=c++17", "-Wall", "-Wextra"]
if sys.platform == "darwin":
    sdk = Path(subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip())
    flags.extend(["-isystem", sdk / "usr/include/c++/v1"])
with TemporaryDirectory(dir=root) as d:
    program = Path(d) / "bound"
    subprocess.run([os.environ.get("CXX","c++"), *flags, root/"bound.cc", "-o", program], check=True)
    subprocess.run([program, *sys.argv[1:]], check=True)
