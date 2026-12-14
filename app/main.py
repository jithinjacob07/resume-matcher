from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from matcher.engine import match
from matcher.extract import ExtractionError, extract_text

STATIC = Path(__file__).parent / "static"

app = FastAPI(title="Resume Matcher", version="1.0.0")


class TextMatchRequest(BaseModel):
    resume: str = Field(min_length=20, max_length=50_000)
    job: str = Field(min_length=20, max_length=50_000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/match")
def match_text(body: TextMatchRequest):
    """Match pasted resume text against a job description."""
    return match(body.resume, body.job).to_dict()


@app.post("/api/match/file")
async def match_file(resume: UploadFile = File(...), job: str = Form(..., min_length=20, max_length=50_000)):
    """Match an uploaded resume (PDF, DOCX or TXT) against a job description."""
    data = await resume.read()
    try:
        text = extract_text(resume.filename or "", data)
    except ExtractionError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    return match(text, job).to_dict()


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC / "index.html")
