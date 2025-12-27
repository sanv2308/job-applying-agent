"""
Data models for the job application agent.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum


class JobType(Enum):
    """Job type enumeration."""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    REMOTE = "remote"


class ApplicationStatus(Enum):
    """Application status enumeration."""
    PENDING = "pending"
    SUBMITTED = "submitted"
    REVIEWING = "reviewing"
    MATCHED = "matched"
    NOT_MATCHED = "not_matched"
    REJECTED = "rejected"
    ERROR = "error"


@dataclass
class JobPosting:
    """Represents a job posting."""
    title: str
    company: str
    description: str
    requirements: List[str]
    location: str
    job_type: JobType
    url: str
    salary_range: Optional[str] = None
    posted_date: Optional[datetime] = None
    skills_required: List[str] = field(default_factory=list)
    experience_years: Optional[int] = None
    additional_info: Dict[str, any] = field(default_factory=dict)

    def __post_init__(self):
        """Ensure job_type is JobType enum."""
        if isinstance(self.job_type, str):
            self.job_type = JobType(self.job_type)


@dataclass
class Resume:
    """Represents a candidate's resume."""
    name: str
    email: str
    phone: str
    summary: str
    skills: List[str]
    experience: List[Dict[str, any]]
    education: List[Dict[str, any]]
    certifications: List[str] = field(default_factory=list)
    projects: List[Dict[str, any]] = field(default_factory=list)
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    total_experience_years: int = 0

    def get_all_skills(self) -> List[str]:
        """Get all skills in lowercase for matching."""
        return [skill.lower() for skill in self.skills]

    def get_experience_summary(self) -> str:
        """Generate a summary of work experience."""
        if not self.experience:
            return "No work experience listed."

        summary_parts = []
        for exp in self.experience:
            title = exp.get('title', 'Unknown')
            company = exp.get('company', 'Unknown')
            duration = exp.get('duration', 'Unknown duration')
            summary_parts.append(f"{title} at {company} ({duration})")

        return "; ".join(summary_parts)


@dataclass
class MatchResult:
    """Represents the result of matching a resume to a job."""
    job: JobPosting
    resume: Resume
    match_score: float  # 0.0 to 1.0
    matched_skills: List[str]
    missing_skills: List[str]
    is_qualified: bool
    recommendation: str
    match_details: Dict[str, any] = field(default_factory=dict)

    def get_match_percentage(self) -> int:
        """Get match score as a percentage."""
        return int(self.match_score * 100)


@dataclass
class Application:
    """Represents a job application."""
    job: JobPosting
    resume: Resume
    match_result: MatchResult
    status: ApplicationStatus
    applied_at: Optional[datetime] = None
    cover_letter: Optional[str] = None
    custom_answers: Dict[str, str] = field(default_factory=dict)
    application_id: Optional[str] = None
    notes: str = ""

    def __post_init__(self):
        """Ensure status is ApplicationStatus enum."""
        if isinstance(self.status, str):
            self.status = ApplicationStatus(self.status)

        if self.applied_at is None and self.status == ApplicationStatus.SUBMITTED:
            self.applied_at = datetime.now()
