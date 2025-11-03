"""Run a single test and capture output"""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", 
     "tests/test_repositories.py::TestUserRepository::test_create_user", 
     "-xvs"],
    capture_output=True,
    text=True,
    timeout=30
)

print(result.stdout)
print(result.stderr)
print(f"\nReturn code: {result.returncode}")
