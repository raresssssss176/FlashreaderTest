"""
server/main.py

Run either of these - both work:

    # from the project root (Flashreader/)
    uvicorn server.main:app --reload

    # from inside Flashreader/server/
    uvicorn main:app --reload

Then open http://127.0.0.1:8000/admin to upload books.
"""

import sys
from pathlib import Path

from dotenv import load_dotenv

# The modules below import as "server.xxx", which only resolves when the
# PROJECT ROOT (the folder containing server/) is on sys.path. uvicorn puts
# the *working directory* there, so launching from inside server/ would
# otherwise fail with "No module named 'server'". Adding the root here makes
# the launch directory irrelevant. Must run before the server.* imports.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / "server" / ".env")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from server.database import engine, ensure_schema  # noqa: E402
from server.models import Base  # noqa: E402
from server.pipeline.analyzer import nlp_status  # noqa: E402
from server.routes import admin, auth, store  # noqa: E402

Base.metadata.create_all(bind=engine)
ensure_schema()

app = FastAPI(title="FlashReader Server API", version="0.2.0")

# The device is on the same LAN, not the same origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(store.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {
        "status": "online",
        "system": "FlashReader Cloud Backend",
        "nlp": nlp_status(),
        "admin_ui": "/admin",
        "docs": "/docs",
    }


if __name__ == "__main__":
    uvicorn.run("server.main:app", host="0.0.0.0", port=8000, reload=True)
