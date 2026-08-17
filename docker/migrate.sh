#!/bin/sh
set -eu

python - <<'PY'
import os
from pathlib import Path

path = Path("alembic.ini")
lines = path.read_text().splitlines()
path.write_text(
    "\n".join(
        f"sqlalchemy.url = {os.environ['DATABASE_URL']}"
        if line.startswith("sqlalchemy.url =")
        else line
        for line in lines
    )
    + "\n"
)
PY

exec alembic upgrade head
