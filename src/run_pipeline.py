"""Run the full Capital Crashpad database build and dashboard export."""
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"


def run(script_name):
    script = SRC_DIR / script_name
    print(f"\n{'=' * 72}\nRunning {script_name}\n{'=' * 72}", flush=True)
    subprocess.run([sys.executable, str(script)], cwd=PROJECT_ROOT, check=True)


def main():
    run("build_database.py")
    run("export_dashboard.py")


if __name__ == "__main__":
    main()
