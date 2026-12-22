#!/usr/bin/env python3
"""mock_upstream.py — upstream tiruan (port 9911 venice / 9912 river)."""
import hashlib, json, os, uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse

app = FastAPI()
LABEL = os.environ.get("MOCK_LABEL", "venice")
CALLS = {"n": 0, "last_path": "", "last_model": ""}
MODE = {"status": 0}


@app.post("/_reset")
async def reset():
    CALLS.update(n=0, last_path="", last_model=""); MODE["status"] = 0; return {"ok": True}


@app.get("/_calls")
async def calls():
    return {"label": LABEL, **CALLS}


@app.get("/_mode")
async def mode(status: int = 0):
    MODE["status"] = status; return {"status": status}


def hit(path, model):
    CALLS["n"] += 1; CALLS["last_path"] = path; CALLS["last_model"] = model


@app.post("/v1/chat/completions")
async def chat(request: Request):
    raw = await request.body()
    try: body = json.loads(raw)
    except Exception: body = {}
    hit("/v1/chat/completions", str(body.get("model", "")))
    if MODE["status"]:
        return JSONResponse({"error": "mock_error"}, status_code=MODE["status"])
    h = hashlib.sha256(raw).hexdigest()
    msg = {"role": "assistant", "content": "hash:" + h}
    if "tooltest" in json.dumps(body.get("messages", [])) or body.get("tools"):
        msg["tool_calls"] = [{"id": "call_1", "type": "function",
                              "function": {"name": "ping", "arguments": "{\"x\":1}"}}]
    usage = {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}
    if body.get("stream"):
        def gen():
            for potong in ["hash:", h[:20], h[20:]]:
                yield ("data: " + json.dumps({"choices": [{"delta": {"content": potong}}], "usage": usage}) + "\n\n").encode()
            yield b"data: [DONE]\n\n"
        return StreamingResponse(gen(), media_type="text/event-stream")
    return {"id": "chatcmpl-mock", "object": "chat.completion", "created": 1, "model": body.get("model"),
            "choices": [{"index": 0, "message": msg, "finish_reason": "stop"}], "usage": usage}


@app.post("/v1/image/generate")
async def image(request: Request):
    body = await request.json(); hit("/v1/image/generate", str(body.get("model", "")))
    return Response(os.urandom(65536), media_type="image/png")


@app.post("/v1/audio/speech")
async def audio(request: Request):
    body = await request.json(); hit("/v1/audio/speech", str(body.get("model", "")))
    return Response(os.urandom(65536), media_type="audio/mpeg")


@app.post("/v1/video/queue")
async def vqueue(request: Request):
    body = await request.json(); hit("/v1/video/queue", str(body.get("model", "")))
    return {"queue_id": str(uuid.uuid4())}


@app.post("/v1/video/retrieve")
async def vretrieve(request: Request):
    body = await request.json(); hit("/v1/video/retrieve", str(body.get("model", "")))
    return Response(os.urandom(262144), media_type="video/mp4")


@app.get("/v1/models")
async def models():
    hit("/v1/models", ""); return {"data": [{"id": "mock-model"}]}
