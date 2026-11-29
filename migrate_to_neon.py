"""
One-click migration script to copy all data from local db.sqlite3
to the remote Neon PostgreSQL database configured in .env (DATABASE_URL).
"""
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKUP_FILE = BASE_DIR / "sqlite_backup.json"


def run_step(description, cmd, env):
    print(f"\n---> {description}...")
    result = subprocess.run(cmd, env=env, cwd=BASE_DIR)
    if result.returncode != 0:
        print(f"ERROR during: {description}")
        sys.exit(result.returncode)


def main():
    python_exe = sys.executable

    # Load .env manually so it works even before python-dotenv is imported
    env_path = BASE_DIR / ".env"
    neon_url = None
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("DATABASE_URL="):
                neon_url = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

    if not neon_url:
        print("ERROR: DATABASE_URL not found in .env file!")
        sys.exit(1)

    # 1. Export data from local SQLite (temporarily unset DATABASE_URL)
    sqlite_env = os.environ.copy()
    sqlite_env["DATABASE_URL"] = ""
    sqlite_env["USE_SQLITE"] = "1"
    sqlite_env["PYTHONUTF8"] = "1"

    run_step(
        "Exporting users, listings, reviews, and bookings from local db.sqlite3",
        [
            python_exe,
            "-X", "utf8",
            "manage.py",
            "dumpdata",
            "auth.user",
            "listings",
            "--indent", "2",
            "--output", str(BACKUP_FILE),
        ],
        sqlite_env,
    )

    # 2. Apply migrations to Neon PostgreSQL
    neon_env = os.environ.copy()
    neon_env["DATABASE_URL"] = neon_url
    neon_env["USE_SQLITE"] = ""
    neon_env["PYTHONUTF8"] = "1"

    run_step(
        "Applying database migrations to Neon PostgreSQL",
        [python_exe, "manage.py", "migrate"],
        neon_env,
    )

    # 3. Load exported data into Neon PostgreSQL
    run_step(
        "Importing all local data into Neon PostgreSQL",
        [python_exe, "-X", "utf8", "manage.py", "loaddata", str(BACKUP_FILE)],
        neon_env,
    )

    # Clean up temporary dump file
    if BACKUP_FILE.exists():
        BACKUP_FILE.unlink()

    print("\n✅ SUCCESS! All local data from db.sqlite3 is now in Neon PostgreSQL!")


if __name__ == "__main__":
    main()
