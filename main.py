from fastapi import FastAPI, Query
from g2pkk import G2p
import uvicorn

app = FastAPI(title="Korean G2P API", version="1.0.0")

# Initialize G2P converter
g2p = G2p()

@app.get("/")
def root():
    return {"message": "Korean G2P API Server"}

@app.get("/g2p")
def convert_korean_to_phoneme(korean: str = Query(..., description="Korean text to convert to phonemes")):
    """
    Convert Korean text to phonemes for TTS input
    """
    try:
        phonemes = g2p(korean)
        return {"korean": korean, "phonemes": phonemes}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)