from __future__ import annotations

import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REQ_PATH = os.path.join(BASE_DIR, "requirements.txt")


def main() -> None:
    python_exe = sys.executable
    print(f"Using Python interpreter: {python_exe}")

    if os.path.exists(REQ_PATH):
        print("Installing required AxioFlux+ packages from requirements.txt...")
        subprocess.check_call([python_exe, "-m", "pip", "install", "--upgrade", "pip"])
        subprocess.check_call([python_exe, "-m", "pip", "install", "-r", REQ_PATH])
    else:
        print("Installing core FastAPI, Uvicorn, NumPy, Pandas, Pydantic packages...")
        subprocess.check_call(
            [
                python_exe,
                "-m",
                "pip",
                "install",
                "fastapi",
                "uvicorn",
                "numpy",
                "pandas",
                "pydantic",
                "python-multipart",
            ]
        )

    icon_script = os.path.join(BASE_DIR, "icon_builder.py")
    if os.path.exists(icon_script):
        print("Building AxioFlux+ application icon...")
        subprocess.check_call([python_exe, icon_script])

    print("AxioFlux+ setup completed successfully.")


if __name__ == "__main__":
    main()