"""
Job Application Agent

An automated agent for reading job postings, matching resumes,
and submitting job applications.
"""

from .models import (
    JobPosting,
    Resume,
    MatchResult,
    Application,
    JobType,
    ApplicationStatus
)
from .parsers import JobParser, ResumeParser
from .matcher import ResumeMatcher
from .submitter import ApplicationSubmitter
from .config import AgentConfig, DEFAULT_CONFIG
from .agent import JobApplicationAgent

__version__ = '1.0.0'

__all__ = [
    'JobApplicationAgent',
    'JobPosting',
    'Resume',
    'MatchResult',
    'Application',
    'JobType',
    'ApplicationStatus',
    'JobParser',
    'ResumeParser',
    'ResumeMatcher',
    'ApplicationSubmitter',
    'AgentConfig',
    'DEFAULT_CONFIG',
]
