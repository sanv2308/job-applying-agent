"""
Application submitter module.
Handles submitting job applications through various methods.
"""
import os
import anthropic
from typing import Dict, Optional, List
from datetime import datetime
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from ..models import Application, Resume, JobPosting, MatchResult, ApplicationStatus


class ApplicationSubmitter:
    """Handles submitting job applications."""

    def __init__(self, api_key: Optional[str] = None, use_ai: bool = True, headless: bool = True):
        """
        Initialize the application submitter.

        Args:
            api_key: Anthropic API key for generating cover letters
            use_ai: Whether to use AI for cover letter generation
            headless: Run browser in headless mode for automation
        """
        self.use_ai = use_ai
        self.headless = headless
        self.client = None

        if use_ai:
            api_key = api_key or os.environ.get('ANTHROPIC_API_KEY')
            if api_key:
                self.client = anthropic.Anthropic(api_key=api_key)
            else:
                print("Warning: No API key provided. Cover letter generation disabled.")
                self.use_ai = False

    def create_application(
        self,
        job: JobPosting,
        resume: Resume,
        match_result: MatchResult,
        generate_cover_letter: bool = True
    ) -> Application:
        """
        Create an application object.

        Args:
            job: JobPosting object
            resume: Resume object
            match_result: MatchResult from matching
            generate_cover_letter: Whether to generate a cover letter

        Returns:
            Application object
        """
        cover_letter = None
        if generate_cover_letter and self.use_ai:
            cover_letter = self.generate_cover_letter(job, resume, match_result)

        return Application(
            job=job,
            resume=resume,
            match_result=match_result,
            status=ApplicationStatus.PENDING,
            cover_letter=cover_letter,
            applied_at=None
        )

    def generate_cover_letter(self, job: JobPosting, resume: Resume, match_result: MatchResult) -> str:
        """
        Generate a personalized cover letter using AI.

        Args:
            job: JobPosting object
            resume: Resume object
            match_result: MatchResult object

        Returns:
            Generated cover letter text
        """
        if not self.client:
            return self._generate_template_cover_letter(job, resume)

        prompt = f"""Generate a professional cover letter for the following job application.

JOB DETAILS:
Position: {job.title}
Company: {job.company}
Location: {job.location}
Required Skills: {', '.join(job.skills_required[:5])}

CANDIDATE DETAILS:
Name: {resume.name}
Summary: {resume.summary}
Skills: {', '.join(resume.skills[:10])}
Experience: {resume.get_experience_summary()}

MATCH ANALYSIS:
Match Score: {match_result.get_match_percentage()}%
Matched Skills: {', '.join(match_result.matched_skills[:5])}
Recommendation: {match_result.recommendation}

Generate a concise, professional cover letter (3-4 paragraphs) that:
1. Expresses enthusiasm for the role
2. Highlights relevant skills and experience
3. Explains why the candidate is a great fit
4. Includes a strong closing

Format: Standard business letter format without address headers."""

        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            cover_letter = message.content[0].text.strip()
            return cover_letter

        except Exception as e:
            print(f"Error generating cover letter: {e}")
            return self._generate_template_cover_letter(job, resume)

    def _generate_template_cover_letter(self, job: JobPosting, resume: Resume) -> str:
        """Generate a basic template cover letter."""
        return f"""Dear Hiring Manager,

I am writing to express my strong interest in the {job.title} position at {job.company}. With my background in {', '.join(resume.skills[:3])}, I am confident that I would be a valuable addition to your team.

{resume.summary}

I have {resume.total_experience_years} years of experience in the field, and I am particularly excited about this opportunity because it aligns perfectly with my skills and career goals. I believe my expertise in {', '.join(resume.skills[:5])} makes me well-suited for this role.

Thank you for considering my application. I look forward to the opportunity to discuss how I can contribute to {job.company}'s success.

Sincerely,
{resume.name}"""

    def submit_application(
        self,
        application: Application,
        method: str = 'api',
        api_endpoint: Optional[str] = None,
        credentials: Optional[Dict[str, str]] = None
    ) -> Application:
        """
        Submit a job application.

        Args:
            application: Application object to submit
            method: Submission method ('api', 'web', 'email', or 'manual')
            api_endpoint: API endpoint for 'api' method
            credentials: Login credentials for 'web' method

        Returns:
            Updated Application object with submission status
        """
        try:
            if method == 'api':
                success = self._submit_via_api(application, api_endpoint)
            elif method == 'web':
                success = self._submit_via_web(application, credentials)
            elif method == 'email':
                success = self._submit_via_email(application)
            elif method == 'manual':
                success = self._prepare_for_manual_submission(application)
            else:
                raise ValueError(f"Unknown submission method: {method}")

            if success:
                application.status = ApplicationStatus.SUBMITTED
                application.applied_at = datetime.now()
                application.notes += f"\nSubmitted via {method} on {datetime.now().isoformat()}"
            else:
                application.status = ApplicationStatus.ERROR
                application.notes += f"\nSubmission failed via {method}"

        except Exception as e:
            application.status = ApplicationStatus.ERROR
            application.notes += f"\nError: {str(e)}"
            print(f"Error submitting application: {e}")

        return application

    def _submit_via_api(self, application: Application, api_endpoint: Optional[str]) -> bool:
        """Submit application via API."""
        if not api_endpoint:
            print("No API endpoint provided")
            return False

        try:
            payload = {
                'job_id': application.job.url,
                'applicant_name': application.resume.name,
                'applicant_email': application.resume.email,
                'applicant_phone': application.resume.phone,
                'cover_letter': application.cover_letter,
                'resume_url': application.resume.portfolio_url or '',
            }

            response = requests.post(
                api_endpoint,
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )

            if response.status_code in [200, 201]:
                application.application_id = response.json().get('application_id')
                return True
            else:
                print(f"API submission failed: {response.status_code}")
                return False

        except Exception as e:
            print(f"API submission error: {e}")
            return False

    def _submit_via_web(self, application: Application, credentials: Optional[Dict[str, str]]) -> bool:
        """Submit application via web form using Selenium."""
        print("Web form submission requires manual intervention or specific form selectors.")
        print(f"Job URL: {application.job.url}")
        print("This is a placeholder for web automation logic.")

        # In a real implementation, you would:
        # 1. Initialize Selenium WebDriver
        # 2. Navigate to the job posting URL
        # 3. Fill out the application form
        # 4. Upload resume/cover letter
        # 5. Submit the form

        # For now, return False to indicate manual intervention needed
        return False

    def _submit_via_email(self, application: Application) -> bool:
        """Prepare application for email submission."""
        print("Email submission requires email configuration.")
        print(f"Would send application to: {application.job.company}")
        print("This is a placeholder for email logic.")

        # In a real implementation, you would:
        # 1. Configure SMTP settings
        # 2. Create email with cover letter and resume attachment
        # 3. Send to the appropriate HR email address

        return False

    def _prepare_for_manual_submission(self, application: Application) -> bool:
        """Prepare materials for manual submission."""
        print("\n" + "="*60)
        print("APPLICATION READY FOR MANUAL SUBMISSION")
        print("="*60)
        print(f"\nJob: {application.job.title} at {application.job.company}")
        print(f"URL: {application.job.url}")
        print(f"\nMatch Score: {application.match_result.get_match_percentage()}%")
        print(f"Recommendation: {application.match_result.recommendation}")
        print(f"\nCover Letter:\n{application.cover_letter}")
        print("\n" + "="*60)

        # Save to file
        filename = f"application_{application.job.company}_{application.job.title}.txt"
        filename = filename.replace(' ', '_').replace('/', '_')

        with open(filename, 'w') as f:
            f.write(f"Job Application for {application.job.title}\n")
            f.write(f"Company: {application.job.company}\n")
            f.write(f"URL: {application.job.url}\n")
            f.write(f"\nMatch Score: {application.match_result.get_match_percentage()}%\n")
            f.write(f"\nCover Letter:\n{application.cover_letter}\n")

        print(f"\nApplication saved to: {filename}")
        return True

    def batch_submit(
        self,
        applications: List[Application],
        method: str = 'manual',
        min_score: float = 0.6,
        **kwargs
    ) -> List[Application]:
        """
        Submit multiple applications in batch.

        Args:
            applications: List of Application objects
            method: Submission method
            min_score: Only submit applications with match score >= this value
            **kwargs: Additional arguments for submit_application

        Returns:
            List of updated Application objects
        """
        filtered_apps = [app for app in applications if app.match_result.match_score >= min_score]

        print(f"\nBatch submitting {len(filtered_apps)} applications (out of {len(applications)} total)")
        print(f"Minimum score threshold: {min_score * 100}%\n")

        submitted_apps = []
        for i, app in enumerate(filtered_apps, 1):
            print(f"\nProcessing {i}/{len(filtered_apps)}: {app.job.title} at {app.job.company}")
            updated_app = self.submit_application(app, method=method, **kwargs)
            submitted_apps.append(updated_app)

        return submitted_apps
