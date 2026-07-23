from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from vidnest_extractor import VidnestExtractor

app = FastAPI(title="VidNest Extractor API")

# Allow CORS so your Next.js frontend can fetch the streams directly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production to your Vercel URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

extractor = VidnestExtractor()

from fastapi.responses import FileResponse

@app.get("/")
def read_root():
    return {"status": "online", "message": "VidNest Extractor API is running.", "tester": "/test"}

@app.get("/test")
def serve_test_player():
    return FileResponse('test_player.html')

@app.get("/health")
def health_check():
    """Endpoint for CronJob to keep Render free tier awake"""
    return {"status": "ok"}

@app.get("/extract/movie/{tmdb_id}")
async def get_movie(tmdb_id: str):
    try:
        streams = await extractor.extract_movie(tmdb_id)
        if not streams:
            raise HTTPException(status_code=404, detail="No streams found")
        return {"tmdb_id": tmdb_id, "type": "movie", "streams": streams}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/extract/tv/{tmdb_id}/{season}/{episode}")
async def get_tv(tmdb_id: str, season: str, episode: str):
    try:
        streams = await extractor.extract_tv(tmdb_id, season, episode)
        if not streams:
            raise HTTPException(status_code=404, detail="No streams found")
        return {"tmdb_id": tmdb_id, "season": season, "episode": episode, "type": "tv", "streams": streams}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
