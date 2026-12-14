from matcher.engine import find_skills, match, split_job

RESUME = """
Jithin - B.Tech CSE. Built REST APIs with Node.js and Express, React frontends, MongoDB.
Deployed apps on AWS EC2 with Docker. Python, machine learning, NLP chatbot. Git, Linux.
"""

JOB = """
We need a backend engineer with Python, Docker, Kubernetes and AWS experience.
You will build REST APIs and CI/CD pipelines.
Nice to have: Terraform, Go.
"""


def test_aliases_map_to_one_skill():
    assert find_skills("Worked with JS, node and k8s") == {"JavaScript", "Node.js", "Kubernetes"}


def test_word_boundaries():
    # "go" inside "good" or "javascript" inside text should not trigger wrong skills
    assert "Go" not in find_skills("good communication, going forward")
    assert "Java" not in find_skills("JavaScript developer")
    assert "C++" in find_skills("Proficient in C++ and STL")


def test_split_job():
    req, opt = split_job(JOB)
    assert "Kubernetes" in req and "Terraform" in opt


def test_match_reports_missing_required_and_optional():
    r = match(RESUME, JOB)
    assert "Kubernetes" in r.missing_required
    assert "CI/CD" in r.missing_required
    assert set(r.matched_required) >= {"Python", "Docker", "AWS", "REST APIs"}
    assert r.missing_optional == ["Go", "Terraform"]
    assert 0 <= r.score <= 100
    assert r.suggestions


def test_better_resume_scores_higher():
    weak = match("Accountant with Excel and Tally experience.", JOB)
    strong = match(RESUME + " Kubernetes, CI/CD with GitHub Actions, Terraform.", JOB)
    assert strong.score > match(RESUME, JOB).score > weak.score
    assert strong.verdict in {"Strong match", "Good match"}


def test_job_without_known_skills_uses_similarity_only():
    r = match("I love painting landscapes", "Looking for a painter for landscapes")
    assert r.skill_coverage == 0 and r.score > 0
