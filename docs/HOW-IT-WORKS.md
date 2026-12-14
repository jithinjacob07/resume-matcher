# How it works (interview notes)

## "What does it do, and why did you build it?"

Job seekers send the same resume everywhere and can't tell what's missing for a particular role. This tool compares a resume with a job description, scores the match, and lists the required skills that are missing, so you know what to add or learn. I built the NLP part with scikit-learn and deployed it on AWS with a full CI/CD pipeline.

## The NLP, step by step

| Step | Code | What to say |
|---|---|---|
| Extract text | `matcher/extract.py` | pypdf for PDFs, python-docx for Word. It fails clearly on scanned images (no text layer). OCR with Tesseract would be the next step. |
| Split the job | `split_job()` | A regex finds the first "nice to have" or "preferred" style phrase. Everything before it is required. |
| Find skills | `find_skills()` | A curated taxonomy, not free keywords, because synonyms matter: `k8s` = Kubernetes. The regex uses look-arounds instead of `\b` because `\b` breaks on `C++` and `CI/CD`. |
| Coverage | `match()` | Required skills count twice. Coverage = matched weight ÷ total weight. |
| Similarity | `text_similarity()` | TF-IDF turns each document into a vector of weighted words. Rare, specific words weigh more than common ones. Cosine similarity measures the angle between the vectors: 1 means the same direction, 0 means nothing in common. Bigrams capture phrases like "machine learning". |
| Final score | `match()` | 70% coverage + 30% similarity. Raw TF-IDF cosine between two real documents rarely goes above 0.5, so I rescale it to 0–1. |

**Why not just use an LLM or embeddings?** TF-IDF plus a taxonomy is fast, free, deterministic and explainable: I can say exactly why a skill is missing. As an upgrade I'd add sentence embeddings (for example `all-MiniLM-L6-v2`) for semantic similarity, so "built REST services" also matches "API development".

**Known limits:** a skill mentioned once counts the same as a skill used for years. Skills outside the taxonomy aren't detected. A sentence starting with "Go" counts as the Go language.

## DevOps parts

- **Docker**: multi-stage build, so wheels are built in one stage and only installed in the final image. It runs as a non-root user and has a healthcheck.
- **CI**: lint → tests → Terraform validate → build → **Trivy** scans the image and fails on critical CVEs that have a fix → the container is started and `/health` and `/api/match` are called.
- **CD**: GitHub logs in to AWS with **OIDC** (short-lived credentials, no stored keys) and pushes the image to **ECR**. **App Runner** has auto-deploy on, so a new `:latest` image is rolled out automatically, with HTTPS and autoscaling from 1 to 3 instances.
- **App Runner vs ECS**: App Runner is simpler (no VPC, load balancer or cluster to manage) and fits a single stateless web app. ECS gives more control. I used ECS in my TaskFlow project to show both.

## Commands

```bash
pytest -v
uvicorn app.main:app --reload --port 8080
docker build -t resume-matcher . && docker run -p 8080:8080 resume-matcher
trivy image resume-matcher
```
