import io

from docx import Document
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
RESUME = "Python developer with Docker, AWS and REST API experience building Django apps."
JOB = "Hiring a Python engineer who knows Docker, Kubernetes and AWS. Nice to have: Terraform."


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_index_served():
    r = client.get("/")
    assert r.status_code == 200 and "Resume" in r.text


def test_match_text():
    r = client.post("/api/match", json={"resume": RESUME, "job": JOB})
    assert r.status_code == 200
    body = r.json()
    assert "Kubernetes" in body["missing_required"]
    assert "Terraform" in body["missing_optional"]


def test_match_text_validation():
    assert client.post("/api/match", json={"resume": "short", "job": JOB}).status_code == 422


def test_match_docx_upload():
    buf = io.BytesIO()
    doc = Document()
    doc.add_paragraph(RESUME)
    doc.save(buf)
    files = {"resume": ("cv.docx", buf.getvalue(), "application/octet-stream")}
    r = client.post("/api/match/file", files=files, data={"job": JOB})
    assert r.status_code == 200
    assert "Python" in r.json()["matched_required"]


def test_rejects_unknown_file_type():
    files = {"resume": ("cv.png", b"\x89PNG....", "image/png")}
    r = client.post("/api/match/file", files=files, data={"job": JOB})
    assert r.status_code == 400
