"""
Resume <-> job description matching.

Score = 70% skill coverage (required skills weigh double) + 30% text similarity (TF-IDF cosine).
Skill coverage tells you *what* is missing; text similarity rewards a resume
that talks about the same things the job does.
"""

import re
from dataclasses import asdict, dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.skills import SKILLS

# Phrases that start the "nice to have" part of a job description.
OPTIONAL_MARKERS = re.compile(
    r"(nice to have|good to have|preferred|bonus|plus points?|added advantage|desirable)", re.I
)


def _pattern(alias: str, ignore_case: bool = True) -> re.Pattern:
    # Word boundaries that also work for aliases like "c++" or "ci/cd".
    flags = re.I if ignore_case else 0
    return re.compile(r"(?<![\w+#/.])" + re.escape(alias) + r"(?![\w+#/])", flags)


_PATTERNS = {
    skill: [_pattern(a) for a in info["aliases"]] + [_pattern(a, False) for a in info.get("exact", [])]
    for skill, info in SKILLS.items()
}


def find_skills(text: str) -> set[str]:
    return {skill for skill, pats in _PATTERNS.items() if any(p.search(text) for p in pats)}


def split_job(job: str) -> tuple[str, str]:
    """Return (required part, optional part) of a job description."""
    m = OPTIONAL_MARKERS.search(job)
    if not m:
        return job, ""
    return job[: m.start()], job[m.start() :]


def text_similarity(a: str, b: str) -> float:
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        tfidf = vec.fit_transform([a, b])
    except ValueError:  # empty vocabulary
        return 0.0
    return float(cosine_similarity(tfidf[0], tfidf[1])[0, 0])


@dataclass
class MatchResult:
    score: int
    verdict: str
    skill_coverage: int
    text_similarity: int
    matched_required: list[str]
    missing_required: list[str]
    matched_optional: list[str]
    missing_optional: list[str]
    extra_skills: list[str]
    suggestions: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _verdict(score: int) -> str:
    if score >= 75:
        return "Strong match"
    if score >= 55:
        return "Good match"
    if score >= 35:
        return "Partial match"
    return "Weak match"


def match(resume: str, job: str) -> MatchResult:
    required_text, optional_text = split_job(job)
    resume_skills = find_skills(resume)
    required = find_skills(required_text)
    optional = find_skills(optional_text) - required

    weight_total = 2 * len(required) + len(optional)
    if weight_total:
        got = 2 * len(required & resume_skills) + len(optional & resume_skills)
        coverage = got / weight_total
    else:
        coverage = 0.0

    # TF-IDF cosine between two real documents is usually 0.1-0.5, so stretch it onto 0-1.
    similarity = min(text_similarity(resume, job) / 0.5, 1.0)

    score = round(100 * (0.7 * coverage + 0.3 * similarity)) if weight_total else round(100 * similarity)

    missing_req = sorted(required - resume_skills)
    missing_opt = sorted(optional - resume_skills)
    suggestions = []
    if missing_req:
        suggestions.append(
            f"Add evidence of {', '.join(missing_req[:4])}: a project, course or certification that uses it."
        )
    if missing_opt:
        suggestions.append(f"Nice-to-haves you could pick up: {', '.join(missing_opt[:4])}.")
    if similarity < 0.4:
        suggestions.append("Reuse the job's own wording in your summary and project bullets where it's true.")
    if not suggestions:
        suggestions.append("Your resume covers this role well. Lead with the projects that use the required skills.")

    return MatchResult(
        score=score,
        verdict=_verdict(score),
        skill_coverage=round(100 * coverage),
        text_similarity=round(100 * similarity),
        matched_required=sorted(required & resume_skills),
        missing_required=missing_req,
        matched_optional=sorted(optional & resume_skills),
        missing_optional=missing_opt,
        extra_skills=sorted(resume_skills - required - optional),
        suggestions=suggestions,
    )
