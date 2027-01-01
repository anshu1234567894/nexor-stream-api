import base64
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
import yt_dlp

COOKIE_FILE = Path("cookies.txt")
app = FastAPI(title="Nexor Stream API")


def setup_cookies() -> str | None:
    """Railway Variables (COOKIES या YT_COOKIES) से cookies.txt बनाता है।"""
    raw = (os.getenv("COOKIES") or os.getenv("YT_COOKIES") or "").strip()
    if not raw:
        return None

    # अगर वैल्यू Base64 में है तो decode करें
    if not raw.startswith("# Netscape"):
        try:
            decoded = base64.b64decode(raw, validate=True).decode("utf-8")
            if "# Netscape" in decoded or "\t" in decoded:
                raw = decoded
        except Exception:
            pass

    COOKIE_FILE.write_text(raw, encoding="utf-8")
    return str(COOKIE_FILE)


YT_COOKIE_PATH = setup_cookies()


def build_ydl_opts(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "format": "bestaudio/best",
        "noplaylist": True,
    }
    if YT_COOKIE_PATH and Path(YT_COOKIE_PATH).exists():
        opts["cookiefile"] = YT_COOKIE_PATH
    if extra:
        opts.update(extra)
    return opts


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "cookies_loaded": bool(YT_COOKIE_PATH and Path(YT_COOKIE_PATH).exists()),
    }


@app.get("/stream")
def get_stream(url: str = Query(..., min_length=5)) -> dict[str, Any]:
    try:
        with yt_dlp.YoutubeDL(build_ydl_opts()) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Stream error: {exc}") from exc

    stream_url = info.get("url")
    if not stream_url:
        raise HTTPException(status_code=500, detail="Stream URL not found")

    return {
        "title": info.get("title"),
        "duration": info.get("duration"),
        "stream_url": stream_url,
    }
