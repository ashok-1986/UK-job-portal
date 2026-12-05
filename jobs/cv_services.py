"""
CV processing services: parse CV, extract skills, match against job description.
"""
import re
import io
from dataclasses import dataclass
from typing import List, Dict, Optional, Set, Tuple
from collections import Counter

import fitz  # pymupdf
from docx import Document
from django.conf import settings

# Skills taxonomy - can be extended or loaded from DB
SKILL_TAXONOMY = {
    "programming": [
        "python", "javascript", "typescript", "java", "c#", "c++", "go", "rust",
        "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "sql",
        "html", "css", "sass", "less", "graphql", "rest", "grpc", "soap"
    ],
    "frameworks": [
        "django", "flask", "fastapi", "spring", "spring boot", "express", "nestjs",
        "react", "vue", "angular", "svelte", "next.js", "nuxt", "remix",
        "laravel", "symfony", "rails", "django rest framework", "gin", "echo"
    ],
    "cloud": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
        "helm", "terraform", "ansible", "terraform", "cloudformation",
        "lambda", "ec2", "s3", "rds", "dynamodb", "ecs", "eks", "aks", "gke"
    ],
    "data": [
        "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
        "kafka", "spark", "hadoop", "airflow", "dbt", "snowflake", "bigquery",
        "pandas", "numpy", "scipy", "scikit-learn", "tensorflow", "pytorch",
        "keras", "xgboost", "lightgbm", "catboost", "mlflow", "kubeflow"
    ],
    "tools": [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence", "jenkins",
        "circleci", "github actions", "gitlab ci", "jenkins", "argo", "argo cd",
        "prometheus", "grafana", "datadog", "new relic", "sentry", "elk"
    ],
    "soft": [
        "agile", "scrum", "kanban", "leadership", "mentoring", "communication",
        "problem solving", "critical thinking", "teamwork", "stakeholder management"
    ],
}

# Flatten for quick lookup
ALL_SKILLS = {skill.lower() for skills in SKILL_TAXONOMY.values() for skill in skills}


@dataclass
class ParsedCV:
    """Parsed CV content."""
    text: str
    skills_found: List[str]
    experience_years: Optional[int]
    education: List[str]
    roles: List[str]


@dataclass
class JDAnalysis:
    """Job description analysis."""
    text: str
    required_skills: List[str]
    preferred_skills: List[str]
    responsibilities: List[str]
    requirements: List[str]


@dataclass
class CVMatchResult:
    """Result of CV vs JD matching."""
    match_score: int  # 0-100
    matched_skills: List[str]
    missing_skills: List[str]
    matched_required: List[str]
    missing_required: List[str]
    matched_preferred: List[str]
    missing_preferred: List[str]
    tailored_cv_draft: str


class CVParser:
    """Parse CV files (PDF, DOCX, TXT) into structured text."""

    @staticmethod
    def parse_pdf(file_bytes: bytes) -> str:
        """Extract text from PDF using PyMuPDF."""
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)

    @staticmethod
    def parse_docx(file_bytes: bytes) -> str:
        """Extract text from DOCX."""
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    @staticmethod
    def parse_txt(file_bytes: bytes) -> str:
        """Extract text from TXT."""
        return file_bytes.decode("utf-8", errors="ignore")

    @classmethod
    def parse(cls, file_bytes: bytes, filename: str) -> str:
        """Parse file based on extension."""
        ext = filename.lower().split(".")[-1]
        if ext == "pdf":
            return cls.parse_pdf(file_bytes)
        elif ext in ("docx", "doc"):
            return cls.parse_docx(file_bytes)
        elif ext in ("txt", "md"):
            return cls.parse_txt(file_bytes)
        else:
            raise ValueError(f"Unsupported file format: {ext}")


class SkillExtractor:
    """Extract skills from text using taxonomy matching."""

    @staticmethod
    def extract(text: str) -> List[str]:
        """Extract known skills from text."""
        text_lower = text.lower()
        found = set()
        for skill in ALL_SKILLS:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.add(skill)
        return sorted(found)

    @staticmethod
    def categorize(skills: List[str]) -> Dict[str, List[str]]:
        """Categorize skills by taxonomy."""
        categorized = {cat: [] for cat in SKILL_TAXONOMY}
        for skill in skills:
            for cat, skills_list in SKILL_TAXONOMY.items():
                if skill.lower() in [s.lower() for s in skills_list]:
                    categorized[cat].append(skill)
                    break
            else:
                # Uncategorized
                if "other" not in categorized:
                    categorized["other"] = []
                categorized["other"].append(skill)
        return {k: v for k, v in categorized.items() if v}


class JDParser:
    """Parse job description into structured sections."""

    SECTION_PATTERNS = {
        "requirements": [
            r"(?i)requirements?:", r"(?i)what you.ll need:", r"(?i)must have:",
            r"(?i)essential:", r"(?i)required:", r"(?i)qualifications?:"
        ],
        "preferred": [
            r"(?i)preferred:", r"(?i)nice to have:", r"(?i)bonus:",
            r"(?i)desirable:", r"(?i)plus:", r"(?i)advantage:"
        ],
        "responsibilities": [
            r"(?i)responsibilities:", r"(?i)what you.ll do:", r"(?i)duties:",
            r"(?i)key responsibilities:", r"(?i)role overview:"
        ],
    }

    @classmethod
    def parse(cls, jd_text: str) -> JDAnalysis:
        text = jd_text.strip()
        sections = {}

        # Split by common section headers
        for section, patterns in cls.SECTION_PATTERNS.items():
            content = cls._extract_section(text, patterns)
            if content:
                sections[section] = content

        # Extract skills from each section
        required_skills = SkillExtractor.extract(sections.get("requirements", ""))
        preferred_skills = SkillExtractor.extract(sections.get("preferred", ""))
        responsibilities = SkillExtractor.extract(sections.get("responsibilities", ""))

        # If no explicit sections found, extract from full text
        if not required_skills and not preferred_skills:
            all_skills = SkillExtractor.extract(text)
            # Heuristic: first half = required, second half = preferred
            mid = len(all_skills) // 2
            required_skills = all_skills[:mid]
            preferred_skills = all_skills[mid:]

        return JDAnalysis(
            text=text,
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            responsibilities=[],  # Could extract more detail
            requirements=sections.get("requirements", "").split("\n")[:10]
        )

    @staticmethod
    def _extract_section(text: str, patterns: List[str]) -> str:
        """Extract text between matched header and next header."""
        text_lower = text.lower()
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                start = match.end()
                # Find next section header
                next_header = len(text)
                for pats in JDParser.SECTION_PATTERNS.values():
                    for p in pats:
                        m = re.search(p, text_lower[start:])
                        if m:
                            next_header = min(next_header, start + m.start())
                return text[start:next_header].strip()
        return ""


class CVMatcher:
    """Match CV against JD and generate tailored output."""

    def __init__(self):
        self.skill_extractor = SkillExtractor()

    def match(self, cv_text: str, jd: JDAnalysis) -> CVMatchResult:
        """Match CV against JD."""
        cv_skills = self.skill_extractor.extract(cv_text)

        # Match required skills
        required_set = set(s.lower() for s in jd.required_skills)
        cv_skills_lower = set(s.lower() for s in cv_text.lower().split())
        cv_skills_set = set(self.skill_extractor.extract(cv_text))

        matched_required = [s for s in jd.required_skills if s.lower() in cv_skills_set]
        missing_required = [s for s in jd.required_skills if s.lower() not in cv_skills_set]

        # Match preferred
        matched_preferred = [s for s in jd.preferred_skills if s.lower() in cv_skills_set]
        missing_preferred = [s for s in jd.preferred_skills if s.lower() not in cv_skills_set]

        # Overall matched skills
        matched_skills = list(set(matched_required + matched_preferred))
        missing_skills = list(set(missing_required + missing_preferred))

        # Calculate match score
        total_required = len(jd.required_skills) or 1
        required_score = len(matched_required) / total_required * 70  # 70% weight

        total_preferred = len(jd.preferred_skills) or 1
        preferred_score = len(matched_preferred) / total_preferred * 30  # 30% weight

        match_score = int(required_score + preferred_score)
        match_score = max(0, min(100, match_score))

        # Generate tailored CV draft
        tailored_draft = self._generate_tailored_cv(
            cv_text=matched_skills,
            jd_required=jd.required_skills,
            matched=matched_required,
            missing=missing_required
        )

        return CVMatchResult(
            match_score=match_score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            matched_required=matched_required,
            missing_required=missing_required,
            matched_preferred=matched_preferred,
            missing_preferred=missing_preferred,
            tailored_cv_draft=tailored_draft
        )

    def _generate_tailored_cv(self, cv_text: str, jd_required: List[str],
                              matched: List[str], missing: List[str]) -> str:
        """Generate a tailored CV draft highlighting matches and gaps."""
        cv_skills = self.extract(cv_text)
        core_skills = {'python', 'django', 'aws', 'sql', 'react', 'kubernetes', 'docker', 'postgresql'}
        core_matched = len([s for s in cv_skills if s.lower() in core_skills])

    def _generate_tailored_cv(self, cv_text: str, jd_required: List[str],
                              matched: List[str], missing: List[str]) -> str:
        """Generate a tailored CV draft highlighting matches and gaps."""
        cv_skills = self.extract(cv_text)
        core_skills = {'python', 'django', 'aws', 'sql', 'react', 'kubernetes', 'docker', 'postgresql'}
        core_matched = len([s for s in cv_skills if s.lower() in core_skills])

        lines = [
            "TAILORED CV DRAFT",
            "=" * 50,
            "",
            "PROFESSIONAL SUMMARY",
            f"Experienced professional with {len(cv_skills)} relevant skills matching the target role. "
            f"Strong match on {core_matched} core requirements.",
            "",
            "KEY STRENGTHS (Matched Requirements)",
        ]
        for skill in matched[:10]:
            lines.append(f"  ✓ {skill}")

        if missing:
            lines.extend([
                "",
                "AREAS TO HIGHLIGHT / UPSKILL (Missing Requirements)",
            ])
            for skill in missing[:10]:
                lines.append(f"  □ {skill} — Consider adding relevant project or certification")

        lines.extend([
            "",
            "RECOMMENDED ACTIONS",
            "1. Add missing keywords to your CV skills section",
            "2. Quantify achievements with metrics (%, £, time saved)",
            "3. Tailor each application to the specific job description",
            "4. Prepare STAR examples for each required skill",
            "",
            "---",
            "Generated by UK Sponsorship Portal CV Pack",
        ])
        return "\n".join(lines)

    def extract(self, text: str) -> List[str]:
        """Extract skills from text."""
        return SkillExtractor.extract(text)