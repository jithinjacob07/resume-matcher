# Resume Matcher: NLP resume-to-job matching

Upload a resume (PDF, DOCX or TXT) and paste a job description. Resume Matcher scores the match from 0 to 100, separates **required** skills from **nice-to-haves**, shows which ones are missing, and suggests what to fix.

It's built with **FastAPI and scikit-learn**, shipped as a **Docker** image, scanned with **Trivy**, and deployed to **AWS App Runner** through **GitHub Actions** and **Terraform**.

## How the score works

```mermaid
flowchart LR
    R[Resume file] --> X[Text extraction<br/>pypdf · python-docx]
    J[Job description] --> S[Split into required<br/>and nice-to-have]
    X --> K[Skill extraction<br/>50+ skills, aliases]
    S --> K
    X --> T[TF-IDF cosine similarity]
    J --> T
    K --> C[Skill coverage<br/>required count double]
    C --> F["Score = 70% coverage + 30% similarity"]
    T --> F
```

1. **Text extraction**: reads PDFs and Word documents, rejecting files over 5 MB and scanned images with no text.
2. **Section split**: everything after "nice to have", "preferred", "good to have" and similar phrases counts as optional.
3. **Skill extraction**: a curated taxonomy maps aliases to one skill (`js`, `ecmascript` → JavaScript; `k8s`, `eks` → Kubernetes). Boundary-aware regexes stop `Java` matching inside `JavaScript`, and `Go` only counts with a capital G.
4. **Coverage**: required skills carry double weight.
5. **Similarity**: TF-IDF with unigrams and bigrams plus cosine similarity rewards a resume that uses the job's language.

## Features

- Upload a file or paste text, from a clean responsive web UI
- JSON API with OpenAPI docs at `/docs`
- 12 unit and API tests, covering alias mapping, word boundaries and file uploads
- Multi-stage, non-root Docker image with a healthcheck
- CI: ruff lint, pytest, Terraform validate, Docker build, Trivy vulnerability scan and a smoke test against the running container
- CD: GitHub OIDC → push to ECR → App Runner deploys automatically on HTTPS, scaling from 1 to 3 instances

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8080
```

Open http://localhost:8080, or run it with Docker:

```bash
docker build -t resume-matcher .
docker run -p 8080:8080 resume-matcher
```

## API

```bash
curl -X POST localhost:8080/api/match -H "Content-Type: application/json" -d '{
  "resume": "Python developer, Docker, AWS, REST APIs with Django",
  "job": "We need Python, Docker and Kubernetes. Nice to have: Terraform"
}'
```

```json
{
  "score": 46,
  "verdict": "Partial match",
  "matched_required": ["Docker", "Python"],
  "missing_required": ["Kubernetes"],
  "missing_optional": ["Terraform"],
  "suggestions": ["Add evidence of Kubernetes: a project, course or certification that uses it.", "..."]
}
```

| Method | Path | Body |
|---|---|---|
| POST | `/api/match` | JSON `{resume, job}` |
| POST | `/api/match/file` | multipart: `resume` file + `job` text |
| GET | `/health` | n/a |

## Deploy to AWS

```bash
cd terraform
terraform init && terraform apply
# push a first image so App Runner has something to run:
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin <registry>
docker build -t <ecr_repository_url>:latest .. && docker push <ecr_repository_url>:latest
```

Then add the GitHub secret `AWS_PUSH_ROLE_ARN` (from the Terraform output) and the variable `DEPLOY_ENABLED=true`. Every push to `main` now goes live at the `app_url` output. If you already deployed TaskFlow API in the same AWS account, run `terraform apply -var create_github_oidc_provider=false`.

App Runner costs a few dollars a month while running. Run `terraform destroy` when you're done.

## Tests

```bash
pytest -v
```

## Author

**Jithin Jacob Mathew**, B.Tech CSE, VIT Bhopal · [GitHub](https://github.com/jithinjacob07)
