"""NOVA · 3D Personal Assistant — FastAPI server."""
import os
import re
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

import assistant
import memory_store

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SESSION_PATTERN = re.compile(r"^[a-fA-F0-9]{12,32}$")

app = FastAPI(title="NOVA · 3D Personal Assistant", version="1.1.0")


class ChatIn(BaseModel):
    message: Annotated[str, Field(min_length=1, max_length=4000)]
    session_id: Annotated[str | None, Field(default=None, min_length=12, max_length=32)]

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be blank")
        return value

    @field_validator("session_id")
    @classmethod
    def session_id_must_be_hex(cls, value: str | None) -> str | None:
        if value is not None and not SESSION_PATTERN.fullmatch(value):
            raise ValueError("Invalid session identifier")
        return value


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "nova"}


@app.post("/api/chat")
def chat(body: ChatIn):
    session_id = body.session_id or memory_store.new_session()
    answer = assistant.reply(body.message, session_id)
    return {"reply": answer, "session_id": session_id}


@app.post("/api/new_chat")
def new_chat():
    return {"session_id": memory_store.new_session()}


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=os.getenv("NOVA_HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        reload=os.getenv("NOVA_RELOAD", "false").lower() == "true",
    )
