import os
from fastapi import FastAPI, Header, HTTPException
import yt_dlp

app = FastAPI()
API_KEY = os.getenv("API_KEY", "NEXOR_3481fsghsh62ghs")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stream")
def get_stream(url: str, x_api_key: str = Header(default="")):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            "title": info.get("title"),
            "stream_url": info.get("url"),
        }
