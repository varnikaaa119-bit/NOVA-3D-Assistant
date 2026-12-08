"""NOVA · 3D Personal Assistant — FastAPI server."""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

import assistant
import memory_store

app = FastAPI(title="NOVA · 3D Personal Assistant")


class ChatIn(BaseModel):
    message: str
    session_id: str | None = None


@app.post("/api/chat")
def chat(body: ChatIn):
    sid = body.session_id or memory_store.new_session()
    answer = assistant.reply(body.message, sid)
    return {"reply": answer, "session_id": sid}


@app.post("/api/new_chat")
def new_chat():
    return {"session_id": memory_store.new_session()}


@app.get("/")
def index():
    return FileResponse(os.path.join("static", "index.html"))


app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
