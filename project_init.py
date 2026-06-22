#!/usr/bin/env python3
"""
Purpose: Initialize a full production-ready FastAPI project structure
with virtual environment, core requirements, and placeholder files
with first-line purpose comments. Cross-OS compatible.
"""

import os
import sys
import subprocess
from pathlib import Path

# -----------------------------
# CONFIG
# -----------------------------
PROJECT_ROOT = Path("server").resolve()
VENV_DIR = PROJECT_ROOT / "venv"

FOLDERS = [
    PROJECT_ROOT / "app/api/v1/endpoints",
    PROJECT_ROOT / "app/core",
    PROJECT_ROOT / "app/db",
    PROJECT_ROOT / "app/services/storage",
    PROJECT_ROOT / "app/models",
    PROJECT_ROOT / "app/schemas",
    PROJECT_ROOT / "app/tests",
    PROJECT_ROOT / "infra/docker",
    PROJECT_ROOT / "infra/nginx",
    PROJECT_ROOT / "infra/systemd",
    PROJECT_ROOT / "migrations",
    PROJECT_ROOT / "scripts",
    PROJECT_ROOT / "ci",
    PROJECT_ROOT / "videos",
]

FILES_WITH_PURPOSE = {
    # app
    PROJECT_ROOT / "app/main.py": "# Purpose: This file creates and exposes the global FastAPI app instance\n",
    # core
    PROJECT_ROOT / "app/core/config.py": "# Purpose: Define project settings, DB/storage config, env variables\n",
    PROJECT_ROOT / "app/core/logging.py": "# Purpose: Configure structured logging for the project\n",
    PROJECT_ROOT / "app/core/startup.py": "# Purpose: Startup and shutdown event handlers\n",
    # db
    PROJECT_ROOT / "app/db/base.py": "# Purpose: SQLAlchemy Base class import\n",
    PROJECT_ROOT / "app/db/session.py": "# Purpose: DB session manager with dynamic multi-DB support\n",
    PROJECT_ROOT / "app/db/routers.py": "# Purpose: Add/remove DB engines at runtime\n",
    # api v1
    PROJECT_ROOT / "app/api/v1/__init__.py": "# Purpose: Initialize API v1 module\n",
    PROJECT_ROOT / "app/api/v1/deps.py": "# Purpose: Common dependencies for API endpoints\n",
    PROJECT_ROOT / "app/api/v1/endpoints/__init__.py": "# Purpose: Initialize endpoints module\n",
    PROJECT_ROOT / "app/api/v1/endpoints/health.py": "# Purpose: Health check endpoint\n",
    # services/storage
    PROJECT_ROOT / "app/services/storage/base.py": "# Purpose: Abstract storage interface\n",
    PROJECT_ROOT / "app/services/storage/local.py": "# Purpose: Local filesystem storage backend\n",
    PROJECT_ROOT / "app/services/storage/s3.py": "# Purpose: AWS S3 storage backend\n",
    # root
    PROJECT_ROOT / "README.md": "<!-- Purpose: Project README file -->\n",
    PROJECT_ROOT / ".env.example": "# Purpose: Example environment variables file\n",
    PROJECT_ROOT / "pyproject.toml": "# Purpose: Python project metadata\n",
    PROJECT_ROOT / "requirements.txt": "# Purpose: Core dependencies for project\n",
}

REQUIREMENTS = [
    "fastapi",
    "uvicorn[standard]",
    "sqlalchemy",
    "alembic",
    "python-dotenv"
]

# -----------------------------
# CREATE FOLDERS
# -----------------------------
for folder in FOLDERS:
    folder.mkdir(parents=True, exist_ok=True)
    print(f"Created folder: {folder}")

# -----------------------------
# CREATE FILES
# -----------------------------
for file_path, first_line in FILES_WITH_PURPOSE.items():
    if not file_path.exists():
        file_path.touch()
        file_path.write_text(first_line)
        print(f"Created file with purpose comment: {file_path}")
    else:
        print(f"File already exists: {file_path}")

# -----------------------------
# CREATE VIRTUAL ENV
# -----------------------------
if not VENV_DIR.exists():
    import venv
    print(f"Creating virtual environment in: {VENV_DIR}")
    venv.create(VENV_DIR, with_pip=True)
else:
    print(f"Virtual environment already exists at {VENV_DIR}")

# -----------------------------
# CREATE requirements.txt
# -----------------------------
REQ_FILE = PROJECT_ROOT / "requirements.txt"
if not REQ_FILE.exists() or REQ_FILE.read_text().strip() == "# Purpose: Core dependencies for project":
    with open(REQ_FILE, "a") as f:
        for pkg in REQUIREMENTS:
            f.write(f"{pkg}\n")
    print(f"requirements.txt created with core dependencies.")

# -----------------------------
# INSTALL REQUIREMENTS
# -----------------------------
def run_in_venv(cmd_list):
    """Run command inside virtualenv, cross-OS"""
    if os.name == "nt":
        # Windows
        venv_bin = VENV_DIR / "Scripts" / "python.exe"
    else:
        # Unix
        venv_bin = VENV_DIR / "bin" / "python"
    subprocess.check_call([str(venv_bin), "-m"] + cmd_list)

print("Installing core packages in virtual environment...")
try:
    run_in_venv(["-m", "pip", "install", "--upgrade", "pip"])
    run_in_venv(["-m", "pip", "install", "-r", str(REQ_FILE)])
    print("Core packages installed successfully.")
except subprocess.CalledProcessError as e:
    print("Error installing packages:", e)

print("Project initialization complete! Your FastAPI production skeleton is ready in 'server/'")

