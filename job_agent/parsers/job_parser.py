"""
Job posting parser module.
Handles parsing job postings from various sources.
"""
import re
import json
from typing import List, Dict, Optional
from datetime import datetime
from bs4 import BeautifulSoup
import requests

from ..models import JobPosting, JobType


class JobParser:
    """Parser for job postings from various sources."""

    def __init__(self):
        """Initialize the job parser."""
        self.skills_keywords = [
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby',
            'go', 'rust', 'swift', 'kotlin', 'react', 'vue', 'angular', 'node.js',
            'django', 'flask', 'spring', 'docker', 'kubernetes', 'aws', 'azure',
            'gcp', 'sql', 'mongodb', 'postgresql', 'redis', 'git', 'ci/cd',
            'machine learning', 'ai', 'deep learning', 'tensorflow', 'pytorch',
            'data science', 'analytics', 'agile', 'scrum', 'rest api', 'graphql'
        ]

    def parse_from_text(self, text: str, url: str = "", company: str = "") -> JobPosting:
        """
        Parse a job posting from plain text.

        Args:
            text: Job posting text
            url: URL of the job posting
            company: Company name

        Returns:
            JobPosting object
        """
        # Extract title (usually in the first line or capitalized)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        title = lines[0] if lines else "Unknown Position"

        # Extract company if not provided
        if not company:
            company = self._extract_company(text)

        # Extract requirements
        requirements = self._extract_requirements(text)

        # Extract location
        location = self._extract_location(text)

        # Extract job type
        job_type = self._extract_job_type(text)

        # Extract skills
        skills = self._extract_skills(text)

        # Extract salary range
        salary_range = self._extract_salary(text)

        # Extract experience years
        experience_years = self._extract_experience_years(text)

        return JobPosting(
            title=title,
            company=company,
            description=text,
            requirements=requirements,
            location=location,
            job_type=job_type,
            url=url,
            salary_range=salary_range,
            skills_required=skills,
            experience_years=experience_years,
            posted_date=datetime.now()
        )

    def parse_from_html(self, html: str, url: str = "") -> JobPosting:
        """
        Parse a job posting from HTML content.

        Args:
            html: HTML content
            url: URL of the job posting

        Returns:
            JobPosting object
        """
        soup = BeautifulSoup(html, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get text content
        text = soup.get_text(separator='\n')

        # Clean up text
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        clean_text = '\n'.join(lines)

        return self.parse_from_text(clean_text, url=url)

    def parse_from_json(self, data: Dict) -> JobPosting:
        """
        Parse a job posting from JSON data.

        Args:
            data: Dictionary containing job data

        Returns:
            JobPosting object
        """
        job_type_str = data.get('job_type', 'full_time')
        try:
            job_type = JobType(job_type_str)
        except ValueError:
            job_type = JobType.FULL_TIME

        posted_date = data.get('posted_date')
        if posted_date and isinstance(posted_date, str):
            try:
                posted_date = datetime.fromisoformat(posted_date)
            except ValueError:
                posted_date = datetime.now()
        elif not posted_date:
            posted_date = datetime.now()

        return JobPosting(
            title=data.get('title', 'Unknown'),
            company=data.get('company', 'Unknown'),
            description=data.get('description', ''),
            requirements=data.get('requirements', []),
            location=data.get('location', 'Unknown'),
            job_type=job_type,
            url=data.get('url', ''),
            salary_range=data.get('salary_range'),
            posted_date=posted_date,
            skills_required=data.get('skills_required', []),
            experience_years=data.get('experience_years'),
            additional_info=data.get('additional_info', {})
        )

    def parse_from_url(self, url: str, headers: Optional[Dict] = None) -> JobPosting:
        """
        Fetch and parse a job posting from a URL.

        Args:
            url: URL of the job posting
            headers: Optional HTTP headers

        Returns:
            JobPosting object
        """
        if headers is None:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        content_type = response.headers.get('Content-Type', '')

        if 'application/json' in content_type:
            return self.parse_from_json(response.json())
        else:
            return self.parse_from_html(response.text, url=url)

    def _extract_company(self, text: str) -> str:
        """Extract company name from text."""
        # Look for common patterns
        patterns = [
            r'(?:Company|Employer|Organization):\s*(.+)',
            r'(?:at|@)\s+([A-Z][A-Za-z\s&.,]+?)(?:\s+is|\s+seeks|\n)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return "Unknown Company"

    def _extract_requirements(self, text: str) -> List[str]:
        """Extract job requirements from text."""
        requirements = []

        # Look for requirements section
        req_section = re.search(
            r'(?:Requirements?|Qualifications?|What [Ww]e\'re [Ll]ooking [Ff]or):\s*(.+?)(?:\n\n|$)',
            text,
            re.DOTALL | re.IGNORECASE
        )

        if req_section:
            req_text = req_section.group(1)
            # Split by bullet points or newlines
            items = re.split(r'[\n•\-\*]', req_text)
            requirements = [item.strip() for item in items if item.strip()]

        return requirements[:10]  # Limit to 10 most important

    def _extract_location(self, text: str) -> str:
        """Extract location from text."""
        patterns = [
            r'Location:\s*(.+?)(?:\n|$)',
            r'(?:Based in|Located in|Office in)\s+(.+?)(?:\n|,)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2})\b',  # City, STATE
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        # Check for remote
        if re.search(r'\b(?:remote|work from home|wfh)\b', text, re.IGNORECASE):
            return "Remote"

        return "Not specified"

    def _extract_job_type(self, text: str) -> JobType:
        """Extract job type from text."""
        text_lower = text.lower()

        if 'remote' in text_lower or 'work from home' in text_lower:
            return JobType.REMOTE
        elif 'internship' in text_lower or 'intern' in text_lower:
            return JobType.INTERNSHIP
        elif 'contract' in text_lower or 'contractor' in text_lower:
            return JobType.CONTRACT
        elif 'part-time' in text_lower or 'part time' in text_lower:
            return JobType.PART_TIME
        else:
            return JobType.FULL_TIME

    def _extract_skills(self, text: str) -> List[str]:
        """Extract required skills from text."""
        text_lower = text.lower()
        found_skills = []

        for skill in self.skills_keywords:
            if skill.lower() in text_lower:
                found_skills.append(skill)

        return found_skills

    def _extract_salary(self, text: str) -> Optional[str]:
        """Extract salary range from text."""
        patterns = [
            r'\$\s*\d{1,3}(?:,\d{3})*(?:\s*-\s*\$?\s*\d{1,3}(?:,\d{3})*)?(?:\s*(?:per|/)\s*(?:year|annum|yr))?',
            r'\d{1,3}k\s*-\s*\d{1,3}k',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)

        return None

    def _extract_experience_years(self, text: str) -> Optional[int]:
        """Extract required years of experience."""
        patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience:\s*(\d+)\+?\s*(?:years?|yrs?)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))

        return None
