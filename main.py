import os
from fastapi import FastAPI, HTTPException, Query
import yt_dlp

app = FastAPI()
API_KEY = os.getenv("API_KEY", "")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stream/{video_id}")
def get_stream(video_id: str, key: str = Query(default="")):
    if API_KEY and key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    url = f"https://www.youtube.com/watch?v={video_id}"
    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": True,
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get("title"),
                "stream_url": info.get("url"),
                "url": info.get("url"),
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

