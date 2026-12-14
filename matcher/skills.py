"""
Skills taxonomy: canonical skill -> list of ways people write it.
Matching on a curated list is more reliable than raw keywords, because
"JS", "javascript" and "ECMAScript" all mean the same skill.

"exact" lists spellings that only count with exact capitals, for words like "Go"
that are also ordinary English.
"""

SKILLS: dict[str, dict] = {
    # Languages
    "Python": {"aliases": ["python", "python3"], "category": "Languages"},
    "Java": {"aliases": ["java", "java 8", "java 17"], "category": "Languages"},
    "JavaScript": {"aliases": ["javascript", "js", "ecmascript", "es6"], "category": "Languages"},
    "TypeScript": {"aliases": ["typescript", "ts"], "category": "Languages"},
    "C++": {"aliases": ["c++", "cpp"], "category": "Languages"},
    "Go": {"aliases": ["golang", "go lang"], "exact": ["Go"], "category": "Languages"},
    "SQL": {"aliases": ["sql", "t-sql", "pl/sql"], "category": "Languages"},
    "Bash": {"aliases": ["bash", "shell scripting", "shell script", "bash scripting"], "category": "Languages"},
    # Web
    "React": {"aliases": ["react", "react.js", "reactjs"], "category": "Web"},
    "Angular": {"aliases": ["angular", "angularjs"], "category": "Web"},
    "Node.js": {"aliases": ["node", "node.js", "nodejs"], "category": "Web"},
    "Express": {"aliases": ["express", "express.js", "expressjs"], "category": "Web"},
    "Django": {"aliases": ["django"], "category": "Web"},
    "Flask": {"aliases": ["flask"], "category": "Web"},
    "FastAPI": {"aliases": ["fastapi"], "category": "Web"},
    "Spring Boot": {"aliases": ["spring boot", "springboot", "spring"], "category": "Web"},
    "REST APIs": {"aliases": ["rest", "rest api", "rest apis", "restful", "restful api"], "category": "Web"},
    "GraphQL": {"aliases": ["graphql"], "category": "Web"},
    "HTML/CSS": {"aliases": ["html", "css", "html5", "css3"], "category": "Web"},
    # Data
    "MongoDB": {"aliases": ["mongodb", "mongo"], "category": "Databases"},
    "MySQL": {"aliases": ["mysql"], "category": "Databases"},
    "PostgreSQL": {"aliases": ["postgresql", "postgres"], "category": "Databases"},
    "Redis": {"aliases": ["redis"], "category": "Databases"},
    # Cloud & DevOps
    "AWS": {"aliases": ["aws", "amazon web services", "ec2", "s3", "lambda", "ecs", "eks"], "category": "Cloud & DevOps"},
    "Azure": {"aliases": ["azure", "microsoft azure"], "category": "Cloud & DevOps"},
    "GCP": {"aliases": ["gcp", "google cloud"], "category": "Cloud & DevOps"},
    "Docker": {"aliases": ["docker", "containers", "containerization", "dockerfile"], "category": "Cloud & DevOps"},
    "Kubernetes": {"aliases": ["kubernetes", "k8s", "eks", "aks", "gke"], "category": "Cloud & DevOps"},
    "Terraform": {"aliases": ["terraform", "infrastructure as code", "iac"], "category": "Cloud & DevOps"},
    "Ansible": {"aliases": ["ansible"], "category": "Cloud & DevOps"},
    "CI/CD": {
        "aliases": ["ci/cd", "ci cd", "continuous integration", "continuous delivery", "continuous deployment", "pipelines"],
        "category": "Cloud & DevOps",
    },
    "Jenkins": {"aliases": ["jenkins"], "category": "Cloud & DevOps"},
    "GitHub Actions": {"aliases": ["github actions"], "category": "Cloud & DevOps"},
    "Linux": {"aliases": ["linux", "unix", "ubuntu"], "category": "Cloud & DevOps"},
    "Git": {"aliases": ["git", "github", "gitlab", "version control"], "category": "Cloud & DevOps"},
    "Prometheus/Grafana": {"aliases": ["prometheus", "grafana", "monitoring"], "category": "Cloud & DevOps"},
    # ML
    "Machine Learning": {"aliases": ["machine learning", "ml"], "category": "AI & Data"},
    "Deep Learning": {"aliases": ["deep learning", "neural networks", "neural network"], "category": "AI & Data"},
    "NLP": {"aliases": ["nlp", "natural language processing"], "category": "AI & Data"},
    "TensorFlow": {"aliases": ["tensorflow", "keras"], "category": "AI & Data"},
    "PyTorch": {"aliases": ["pytorch", "torch"], "category": "AI & Data"},
    "scikit-learn": {"aliases": ["scikit-learn", "sklearn", "scikit learn"], "category": "AI & Data"},
    "Pandas": {"aliases": ["pandas", "numpy"], "category": "AI & Data"},
    "LLMs": {"aliases": ["llm", "llms", "large language models", "generative ai", "genai", "gen ai"], "category": "AI & Data"},
    # Fundamentals
    "Data Structures & Algorithms": {"aliases": ["data structures", "algorithms", "dsa"], "category": "Fundamentals"},
    "OOP": {"aliases": ["oop", "object oriented", "object-oriented", "oops"], "category": "Fundamentals"},
    "System Design": {"aliases": ["system design", "distributed systems"], "category": "Fundamentals"},
    "Agile": {"aliases": ["agile", "scrum"], "category": "Fundamentals"},
    "Testing": {"aliases": ["unit testing", "unit tests", "pytest", "jest", "junit", "testing"], "category": "Fundamentals"},
}
