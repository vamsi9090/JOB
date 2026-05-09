"""
Resume Parser V3 - Fixed section parsing and title extraction
"""
import re
from typing import Dict, List, Set

class ResumeParser:
    def __init__(self, resume_text: str):
        self.resume_text = resume_text
        self.sections = self._parse_sections()

    def _parse_sections(self) -> Dict[str, str]:
        """Parse resume into sections"""
        sections = {}
        current_section = "header"
        current_content = []

        section_headers = {
            "summary", "professional summary", "objective", "profile",
            "technical skills", "skills", "core competencies", "expertise",
            "experience", "professional experience", "work experience", "employment history",
            "education", "academic background", "academics",
            "certifications", "certificates", "professional certifications",
            "projects", "personal projects", "key projects",
            "publications", "awards", "achievements", "honors"
        }

        lines = self.resume_text.split("\n")
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue

            line_lower = line_stripped.lower().rstrip(":")
            is_header = False

            # Check if line is a section header
            for header in section_headers:
                if line_lower == header:
                    if current_content:
                        sections[current_section] = "\n".join(current_content)
                    current_section = header.replace(" ", "_")
                    current_content = []
                    is_header = True
                    break

            if not is_header:
                current_content.append(line_stripped)

        if current_content:
            sections[current_section] = "\n".join(current_content)

        return sections

    def extract_skills(self) -> Dict[str, List[str]]:
        """Extract technical skills from resume"""
        skills = {
            "languages": [],
            "databases": [],
            "cloud": [],
            "tools": [],
            "frameworks": [],
            "ml_ai": [],
            "soft_skills": [],
            "all_skills": []
        }

        skill_mappings = {
            "languages": [
                "python", "scala", "sql", "r", "sas", "java", "javascript", "typescript",
                "c++", "c#", "go", "rust", "julia", "matlab", "pyspark", "sparksql", "spark sql"
            ],
            "databases": [
                "snowflake", "bigquery", "big query", "databricks", "redshift",
                "postgres", "postgresql", "mysql", "mongodb", "cassandra", "dynamodb",
                "trino", "hive", "presto", "sql server", "oracle", "sqlite", "neo4j",
                "elasticsearch", "redis", "memcached"
            ],
            "cloud": [
                "aws", "amazon web services", "gcp", "google cloud", "google cloud platform", "azure",
                "microsoft azure", "s3", "lambda", "ec2", "glue", "athena", "emr", "kinesis",
                "cloud composer", "synapse", "blob storage", "cloud functions", "app engine",
                "kubernetes engine", "gke", "eks", "aks", "cloud run", "fargate"
            ],
            "tools": [
                "git", "github", "gitlab", "bitbucket", "jira", "confluence", "jupyter", 
                "docker", "kubernetes", "k8s", "terraform", "ansible", "jenkins", "circleci",
                "airflow", "apache airflow", "dagster", "prefect", "dbt", "looker", 
                "tableau", "power bi", "powerbi", "sigma", "mode", "chartio", "superset",
                "great expectations", "pydeequ", "kafka", "redis", "rabbitmq", "prometheus",
                "grafana", "datadog", "splunk", "elk", "logstash", "kibana", "mlflow",
                "weights & biases", "wandb", "dvc", "feast", "hopsworks"
            ],
            "frameworks": [
                "spark", "apache spark", "hadoop", "flink", "beam", "kafka streams",
                "delta lake", "iceberg", "hudi", "parquet", "avro", "orc",
                "fastapi", "flask", "django", "spring", "express", "react", "vue", "angular",
                "pandas", "numpy", "scipy", "matplotlib", "seaborn", "plotly", "bokeh",
                "dask", "ray", "modin", "polars", "vaex"
            ],
            "ml_ai": [
                "tensorflow", "pytorch", "keras", "jax", "scikit-learn", "sklearn",
                "xgboost", "lightgbm", "catboost", "random forest", "gradient boosting",
                "machine learning", "deep learning", "nlp", "natural language processing",
                "computer vision", "cv", "reinforcement learning", "rl",
                "regression", "classification", "clustering", "forecasting", "arima",
                "prophet", "neural network", "cnn", "rnn", "lstm", "gru", "transformer",
                "bert", "gpt", "llm", "large language model", "generative ai", "genai",
                "shap", "lime", "feature engineering", "a/b testing", "hypothesis testing",
                "bayesian", "causal inference", "uplift modeling", "recommender systems",
                "time series", "anomaly detection", "dimensionality reduction", "pca"
            ],
            "soft_skills": [
                "communication", "collaboration", "teamwork", "leadership", "mentoring",
                "cross-functional", "stakeholder management", "agile", "scrum", "kanban",
                "problem solving", "analytical thinking", "critical thinking", "attention to detail",
                "project management", "time management", "presentation", "storytelling",
                "data storytelling", "executive communication", "influencing"
            ]
        }

        text_lower = self.resume_text.lower()
        all_found = set()

        for category, keywords in skill_mappings.items():
            for keyword in keywords:
                pattern = r"\b" + re.escape(keyword) + r"\b"
                if re.search(pattern, text_lower):
                    all_found.add(keyword.lower())
                    orig_match = re.search(pattern, self.resume_text, re.IGNORECASE)
                    if orig_match:
                        skills[category].append(orig_match.group())

            seen = set()
            skills[category] = [x for x in skills[category] 
                              if not (x.lower() in seen or seen.add(x.lower()))]

        skills["all_skills"] = sorted(list(all_found))
        return skills

    def extract_experience_years(self) -> int:
        """Extract years of experience"""
        patterns = [
            r"(\d+)\+?\s*years?\s*(?:of\s*)?(?:professional\s*)?(?:relevant\s*)?experience",
            r"(\d+)\+?\s*yrs?\s*(?:of\s*)?experience",
            r"experience[\s:]*(?:of\s*)?(\d+)\+?\s*years?",
        ]

        max_years = 0
        for pattern in patterns:
            matches = re.findall(pattern, self.resume_text.lower())
            for match in matches:
                years = int(match)
                if years > max_years and years < 50:
                    max_years = years

        if max_years == 0:
            date_pattern = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*(\d{4})"
            dates = re.findall(date_pattern, self.resume_text.lower())
            if len(dates) >= 2:
                years = [int(d[1]) for d in dates]
                max_years = max(years) - min(years)

        return max(max_years, 4)

    def extract_job_titles(self) -> List[str]:
        """Extract job titles from experience section"""
        titles = []

        # Get experience section
        exp_text = self.sections.get("experience", "")
        if not exp_text:
            exp_text = self.sections.get("professional_experience", "")
        if not exp_text:
            exp_text = self.sections.get("work_experience", "")
        if not exp_text:
            # Find experience section manually
            lines = self.resume_text.split("\n")
            in_exp = False
            exp_lines = []
            for line in lines:
                if line.strip().upper() == "EXPERIENCE":
                    in_exp = True
                    continue
                if in_exp and line.strip().upper() in ["EDUCATION", "CERTIFICATIONS", "SKILLS", "PROJECTS"]:
                    break
                if in_exp:
                    exp_lines.append(line)
            exp_text = "\n".join(exp_lines)

        # Parse job entries: "Title | Company | Location | Date"
        lines = exp_text.split("\n")
        for line in lines:
            line = line.strip()
            if not line or line.startswith("-") or line.startswith("•"):
                continue

            # Look for pipe-separated format: Title | Company | Location | Date
            if "|" in line and len(line) < 200:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 3:  # At least Title | Company | Location/Date
                    potential_title = parts[0]
                    # Validate it looks like a job title
                    title_keywords = ["engineer", "analyst", "scientist", "developer", 
                                    "architect", "manager", "lead", "specialist", 
                                    "consultant", "intern", "director", "coordinator",
                                    "researcher", "strategist", "administrator"]
                    if any(word in potential_title.lower() for word in title_keywords):
                        if 5 < len(potential_title) < 100:
                            titles.append(potential_title)

        # Clean and deduplicate
        cleaned = []
        seen = set()
        for t in titles:
            t_clean = t.strip()
            if t_clean and t_clean.lower() not in seen and len(t_clean) > 5:
                seen.add(t_clean.lower())
                cleaned.append(t_clean)

        return cleaned[:10]

    def extract_education(self) -> List[Dict]:
        """Extract education details"""
        education = []
        edu_text = self.sections.get("education", "")

        if not edu_text:
            return education

        lines = edu_text.split("\n")
        current_entry = {}

        for line in lines:
            line = line.strip()
            if not line:
                if current_entry:
                    education.append(current_entry)
                    current_entry = {}
                continue

            # Look for degree patterns
            if any(word in line.lower() for word in ["bachelor", "master", "phd", "doctorate", "mba", "bs", "ms", "ba", "ma"]):
                current_entry["degree"] = line
            # Look for school/university
            elif any(word in line.lower() for word in ["university", "college", "institute", "school"]):
                current_entry["school"] = line
            # Look for date
            elif re.search(r"\d{4}", line):
                current_entry["date"] = line

        if current_entry:
            education.append(current_entry)

        return education

    def get_full_profile(self) -> Dict:
        """Get complete profile summary"""
        return {
            "skills": self.extract_skills(),
            "years_experience": self.extract_experience_years(),
            "previous_titles": self.extract_job_titles(),
            "education": self.extract_education(),
            "raw_text": self.resume_text,
            "sections": self.sections
        }
