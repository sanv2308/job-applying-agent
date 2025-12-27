"""
Resume parser module.
Handles parsing resumes from various formats.
"""
import re
import json
from typing import List, Dict, Optional
from pathlib import Path
import PyPDF2
import docx

from ..models import Resume


class ResumeParser:
    """Parser for resumes in various formats."""

    def __init__(self):
        """Initialize the resume parser."""
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = r'(?:\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        self.url_pattern = r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&/=]*)'

    def parse_from_text(self, text: str) -> Resume:
        """
        Parse a resume from plain text.

        Args:
            text: Resume text content

        Returns:
            Resume object
        """
        # Extract basic info
        name = self._extract_name(text)
        email = self._extract_email(text)
        phone = self._extract_phone(text)

        # Extract sections
        summary = self._extract_summary(text)
        skills = self._extract_skills(text)
        experience = self._extract_experience(text)
        education = self._extract_education(text)
        certifications = self._extract_certifications(text)
        projects = self._extract_projects(text)

        # Extract URLs
        linkedin_url = self._extract_linkedin(text)
        portfolio_url = self._extract_portfolio(text)

        # Calculate total experience
        total_experience_years = self._calculate_total_experience(experience)

        return Resume(
            name=name,
            email=email,
            phone=phone,
            summary=summary,
            skills=skills,
            experience=experience,
            education=education,
            certifications=certifications,
            projects=projects,
            linkedin_url=linkedin_url,
            portfolio_url=portfolio_url,
            total_experience_years=total_experience_years
        )

    def parse_from_pdf(self, file_path: str) -> Resume:
        """
        Parse a resume from a PDF file.

        Args:
            file_path: Path to PDF file

        Returns:
            Resume object
        """
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"

        return self.parse_from_text(text)

    def parse_from_docx(self, file_path: str) -> Resume:
        """
        Parse a resume from a DOCX file.

        Args:
            file_path: Path to DOCX file

        Returns:
            Resume object
        """
        doc = docx.Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])

        return self.parse_from_text(text)

    def parse_from_json(self, data: Dict) -> Resume:
        """
        Parse a resume from JSON data.

        Args:
            data: Dictionary containing resume data

        Returns:
            Resume object
        """
        return Resume(
            name=data.get('name', 'Unknown'),
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            summary=data.get('summary', ''),
            skills=data.get('skills', []),
            experience=data.get('experience', []),
            education=data.get('education', []),
            certifications=data.get('certifications', []),
            projects=data.get('projects', []),
            linkedin_url=data.get('linkedin_url'),
            portfolio_url=data.get('portfolio_url'),
            total_experience_years=data.get('total_experience_years', 0)
        )

    def parse_from_file(self, file_path: str) -> Resume:
        """
        Parse a resume from a file (auto-detect format).

        Args:
            file_path: Path to resume file

        Returns:
            Resume object
        """
        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix == '.pdf':
            return self.parse_from_pdf(file_path)
        elif suffix in ['.docx', '.doc']:
            return self.parse_from_docx(file_path)
        elif suffix == '.json':
            with open(file_path, 'r') as f:
                data = json.load(f)
            return self.parse_from_json(data)
        elif suffix == '.txt':
            with open(file_path, 'r') as f:
                text = f.read()
            return self.parse_from_text(text)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def _extract_name(self, text: str) -> str:
        """Extract name from resume (usually first line)."""
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        if lines:
            # First non-empty line is usually the name
            first_line = lines[0]
            # Clean up if it has extra formatting
            if len(first_line.split()) <= 4 and not re.search(r'@|http|www', first_line):
                return first_line

        return "Unknown"

    def _extract_email(self, text: str) -> str:
        """Extract email address."""
        match = re.search(self.email_pattern, text)
        return match.group(0) if match else ""

    def _extract_phone(self, text: str) -> str:
        """Extract phone number."""
        match = re.search(self.phone_pattern, text)
        return match.group(0) if match else ""

    def _extract_summary(self, text: str) -> str:
        """Extract professional summary or objective."""
        patterns = [
            r'(?:Summary|Profile|Objective|About)\s*:?\s*\n(.+?)(?:\n\n|\n[A-Z])',
            r'(?:Professional Summary|Career Summary)\s*:?\s*\n(.+?)(?:\n\n|\n[A-Z])',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                summary = match.group(1).strip()
                # Limit to reasonable length
                return summary[:500]

        # If no explicit summary, take first paragraph after contact info
        lines = text.split('\n')
        for i, line in enumerate(lines[3:], 3):  # Skip first 3 lines (name, contact)
            if len(line.strip()) > 50 and not re.search(r'(?:Skills?|Experience|Education)', line):
                return line.strip()[:500]

        return ""

    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume."""
        skills = []

        # Look for skills section
        skills_match = re.search(
            r'(?:Skills?|Technical Skills?|Core Competencies)\s*:?\s*\n(.+?)(?:\n\n|\n[A-Z][a-z]+ *:)',
            text,
            re.DOTALL | re.IGNORECASE
        )

        if skills_match:
            skills_text = skills_match.group(1)
            # Split by common delimiters
            items = re.split(r'[,;•\n\-\*]', skills_text)
            skills = [item.strip() for item in items if item.strip()]

        return skills

    def _extract_experience(self, text: str) -> List[Dict[str, any]]:
        """Extract work experience."""
        experience = []

        # Look for experience section
        exp_match = re.search(
            r'(?:Experience|Work Experience|Employment History)\s*:?\s*\n(.+?)(?:\n(?:Education|Skills?|Projects?)|$)',
            text,
            re.DOTALL | re.IGNORECASE
        )

        if exp_match:
            exp_text = exp_match.group(1)

            # Try to split into individual jobs
            # Look for patterns like "Company Name" or "Job Title"
            job_blocks = re.split(r'\n(?=[A-Z][^\n]+(?:Inc\.|LLC|Corp\.|Ltd\.|Company)|\d{4}\s*-\s*(?:\d{4}|Present))', exp_text)

            for block in job_blocks[:5]:  # Limit to 5 most recent
                if len(block.strip()) > 20:
                    job_entry = self._parse_job_entry(block)
                    if job_entry:
                        experience.append(job_entry)

        return experience

    def _parse_job_entry(self, text: str) -> Optional[Dict[str, any]]:
        """Parse a single job entry."""
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        if not lines:
            return None

        # First line usually has title and/or company
        title = lines[0] if lines else "Unknown"

        # Look for date range
        duration = ""
        for line in lines:
            date_match = re.search(r'\d{4}\s*-\s*(?:\d{4}|Present|Current)', line, re.IGNORECASE)
            if date_match:
                duration = date_match.group(0)
                break

        # Look for company name
        company = "Unknown"
        for line in lines[1:3]:  # Check first few lines
            if re.search(r'(?:Inc\.|LLC|Corp\.|Ltd\.|Company|Technologies)', line):
                company = line
                break

        # Get description (remaining text)
        description = ' '.join(lines[2:])[:300]

        return {
            'title': title,
            'company': company,
            'duration': duration,
            'description': description
        }

    def _extract_education(self, text: str) -> List[Dict[str, any]]:
        """Extract education."""
        education = []

        # Look for education section
        edu_match = re.search(
            r'(?:Education|Academic Background)\s*:?\s*\n(.+?)(?:\n(?:Experience|Skills?|Projects?)|$)',
            text,
            re.DOTALL | re.IGNORECASE
        )

        if edu_match:
            edu_text = edu_match.group(1)
            blocks = edu_text.split('\n\n')

            for block in blocks[:3]:  # Limit to 3 entries
                if len(block.strip()) > 10:
                    lines = [line.strip() for line in block.split('\n') if line.strip()]

                    degree = lines[0] if lines else "Unknown"
                    institution = lines[1] if len(lines) > 1 else "Unknown"

                    # Look for year
                    year = ""
                    for line in lines:
                        year_match = re.search(r'\b(19|20)\d{2}\b', line)
                        if year_match:
                            year = year_match.group(0)
                            break

                    education.append({
                        'degree': degree,
                        'institution': institution,
                        'year': year
                    })

        return education

    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications."""
        certifications = []

        cert_match = re.search(
            r'(?:Certifications?|Licenses?)\s*:?\s*\n(.+?)(?:\n\n|\n[A-Z][a-z]+ *:)',
            text,
            re.DOTALL | re.IGNORECASE
        )

        if cert_match:
            cert_text = cert_match.group(1)
            items = re.split(r'[\n•\-\*]', cert_text)
            certifications = [item.strip() for item in items if item.strip()]

        return certifications

    def _extract_projects(self, text: str) -> List[Dict[str, any]]:
        """Extract projects."""
        projects = []

        proj_match = re.search(
            r'(?:Projects?|Portfolio)\s*:?\s*\n(.+?)(?:\n(?:Experience|Education|Skills?)|$)',
            text,
            re.DOTALL | re.IGNORECASE
        )

        if proj_match:
            proj_text = proj_match.group(1)
            blocks = proj_text.split('\n\n')

            for block in blocks[:5]:  # Limit to 5 projects
                if len(block.strip()) > 20:
                    lines = [line.strip() for line in block.split('\n') if line.strip()]
                    name = lines[0] if lines else "Unknown"
                    description = ' '.join(lines[1:])[:200]

                    projects.append({
                        'name': name,
                        'description': description
                    })

        return projects

    def _extract_linkedin(self, text: str) -> Optional[str]:
        """Extract LinkedIn URL."""
        linkedin_match = re.search(r'linkedin\.com/in/[\w\-]+', text, re.IGNORECASE)
        if linkedin_match:
            url = linkedin_match.group(0)
            if not url.startswith('http'):
                url = 'https://' + url
            return url
        return None

    def _extract_portfolio(self, text: str) -> Optional[str]:
        """Extract portfolio/website URL."""
        # Look for URLs that aren't LinkedIn or email
        urls = re.findall(self.url_pattern, text)

        for url in urls:
            if 'linkedin' not in url.lower() and 'github' not in url.lower():
                return url

        # Check for github
        github_match = re.search(r'github\.com/[\w\-]+', text, re.IGNORECASE)
        if github_match:
            url = github_match.group(0)
            if not url.startswith('http'):
                url = 'https://' + url
            return url

        return None

    def _calculate_total_experience(self, experience: List[Dict[str, any]]) -> int:
        """Calculate total years of experience."""
        total_years = 0

        for exp in experience:
            duration = exp.get('duration', '')
            # Look for year ranges like "2018 - 2021" or "2020 - Present"
            match = re.search(r'(\d{4})\s*-\s*(?:(\d{4})|Present|Current)', duration, re.IGNORECASE)

            if match:
                start_year = int(match.group(1))
                end_year = int(match.group(2)) if match.group(2) else 2025
                years = max(0, end_year - start_year)
                total_years += years

        return total_years
