# -*- coding: utf-8 -*-
"""FastAPI entry point: one endpoint that talks to the local model."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from model import slm

app = FastAPI(title="Clinical Documentation Assistant")

# CORS so the React dev server can also call this API directly, without the Vite proxy.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="message must not be empty")
    try:
        return ChatResponse(reply=slm.generate(message))
    except Exception as exc:  # model download/load can fail (offline, low RAM, ...)
        raise HTTPException(status_code=503, detail=f"Model unavailable: {exc}")
