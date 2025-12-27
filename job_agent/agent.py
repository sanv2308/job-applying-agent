"""
Main job application agent orchestrator.
Coordinates all components to automate the job application process.
"""
from typing import List, Optional, Dict
from pathlib import Path

from .models import Resume, JobPosting, Application, MatchResult
from .parsers import JobParser, ResumeParser
from .matcher import ResumeMatcher
from .submitter import ApplicationSubmitter
from .config import AgentConfig, DEFAULT_CONFIG
from .utils.helpers import (
    save_application_to_file,
    export_results_to_csv,
    format_match_summary,
    filter_applications_by_score,
    sort_applications_by_score
)


class JobApplicationAgent:
    """
    Main agent for automating job applications.

    This class orchestrates the entire job application process:
    1. Parse resume
    2. Parse job postings
    3. Match resume to jobs
    4. Generate applications with cover letters
    5. Submit applications
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the job application agent.

        Args:
            config: AgentConfig object (uses DEFAULT_CONFIG if None)
        """
        self.config = config or DEFAULT_CONFIG

        # Validate configuration
        errors = self.config.validate()
        if errors:
            raise ValueError(f"Invalid configuration: {', '.join(errors)}")

        # Initialize components
        self.job_parser = JobParser()
        self.resume_parser = ResumeParser()
        self.matcher = ResumeMatcher(
            api_key=self.config.anthropic_api_key,
            use_ai=self.config.use_ai_matching
        )
        self.submitter = ApplicationSubmitter(
            api_key=self.config.anthropic_api_key,
            use_ai=self.config.generate_cover_letters,
            headless=self.config.headless_browser
        )

        # State
        self.resume: Optional[Resume] = None
        self.jobs: List[JobPosting] = []
        self.applications: List[Application] = []

    def load_resume(self, resume_path: str) -> Resume:
        """
        Load and parse resume.

        Args:
            resume_path: Path to resume file

        Returns:
            Parsed Resume object
        """
        print(f"Loading resume from: {resume_path}")
        self.resume = self.resume_parser.parse_from_file(resume_path)
        print(f"Resume loaded for: {self.resume.name}")
        return self.resume

    def add_job_from_file(self, job_path: str) -> List[JobPosting]:
        """
        Load job posting(s) from file.

        Args:
            job_path: Path to job file (JSON, TXT, or HTML)

        Returns:
            List of added JobPosting objects
        """
        from .utils.helpers import load_jobs_from_file

        jobs = load_jobs_from_file(job_path)
        self.jobs.extend(jobs)
        print(f"Loaded {len(jobs)} job(s) from {job_path}")
        return jobs

    def add_job_from_url(self, url: str) -> JobPosting:
        """
        Fetch and parse job posting from URL.

        Args:
            url: URL of job posting

        Returns:
            Parsed JobPosting object
        """
        print(f"Fetching job from URL: {url}")
        job = self.job_parser.parse_from_url(url)
        self.jobs.append(job)
        print(f"Added job: {job.title} at {job.company}")
        return job

    def add_job_from_text(self, text: str, url: str = "", company: str = "") -> JobPosting:
        """
        Parse job posting from text.

        Args:
            text: Job posting text
            url: Job posting URL (optional)
            company: Company name (optional)

        Returns:
            Parsed JobPosting object
        """
        job = self.job_parser.parse_from_text(text, url=url, company=company)
        self.jobs.append(job)
        print(f"Added job: {job.title} at {job.company}")
        return job

    def match_jobs(self, min_score: Optional[float] = None) -> List[MatchResult]:
        """
        Match resume to all loaded jobs.

        Args:
            min_score: Minimum match score (uses config value if None)

        Returns:
            List of MatchResult objects, sorted by score (descending)
        """
        if not self.resume:
            raise ValueError("No resume loaded. Call load_resume() first.")

        if not self.jobs:
            raise ValueError("No jobs loaded. Add jobs first.")

        min_score = min_score or self.config.min_match_score

        print(f"\nMatching resume to {len(self.jobs)} job(s)...")
        print(f"Minimum match score: {min_score * 100}%\n")

        results = self.matcher.match_multiple(self.resume, self.jobs, min_score)

        print(f"Found {len([r for r in results if r.is_qualified])} qualified matches")

        return results

    def create_applications(
        self,
        match_results: Optional[List[MatchResult]] = None,
        min_score: Optional[float] = None
    ) -> List[Application]:
        """
        Create applications from match results.

        Args:
            match_results: List of MatchResult objects (if None, runs matching first)
            min_score: Minimum match score for creating applications

        Returns:
            List of Application objects
        """
        if match_results is None:
            match_results = self.match_jobs(min_score)

        min_score = min_score or self.config.min_match_score

        # Filter by score
        qualified_results = [r for r in match_results if r.match_score >= min_score]

        print(f"\nCreating applications for {len(qualified_results)} qualified positions...\n")

        applications = []
        for result in qualified_results:
            app = self.submitter.create_application(
                job=result.job,
                resume=self.resume,
                match_result=result,
                generate_cover_letter=self.config.generate_cover_letters
            )
            applications.append(app)

            print(f"Created application: {app.job.title} at {app.job.company}")
            print(f"  Match: {result.get_match_percentage()}% | {result.recommendation}\n")

        self.applications.extend(applications)
        return applications

    def submit_applications(
        self,
        applications: Optional[List[Application]] = None,
        method: Optional[str] = None,
        auto_submit: bool = False
    ) -> List[Application]:
        """
        Submit applications.

        Args:
            applications: List of Application objects (uses all if None)
            method: Submission method (uses config value if None)
            auto_submit: Only auto-submit applications above threshold

        Returns:
            List of submitted Application objects
        """
        if applications is None:
            applications = self.applications

        if not applications:
            raise ValueError("No applications to submit")

        method = method or self.config.submission_method

        # Filter for auto-submit if enabled
        if auto_submit:
            threshold = self.config.auto_submit_threshold
            applications = [
                app for app in applications
                if app.match_result.match_score >= threshold
            ]
            print(f"Auto-submitting {len(applications)} applications above {threshold * 100}% threshold")

        # Apply daily limit
        if len(applications) > self.config.max_applications_per_day:
            print(f"Limiting to {self.config.max_applications_per_day} applications per day")
            applications = applications[:self.config.max_applications_per_day]

        # Submit
        submitted = self.submitter.batch_submit(applications, method=method)

        return submitted

    def run(self, resume_path: str, job_sources: List[str], auto_submit: bool = False) -> Dict:
        """
        Run the complete job application pipeline.

        Args:
            resume_path: Path to resume file
            job_sources: List of job file paths or URLs
            auto_submit: Whether to automatically submit qualifying applications

        Returns:
            Dictionary with results summary
        """
        print("\n" + "="*60)
        print("JOB APPLICATION AGENT - STARTING")
        print("="*60 + "\n")

        # 1. Load resume
        self.load_resume(resume_path)

        # 2. Load jobs
        print("\nLoading jobs...")
        for source in job_sources:
            try:
                if source.startswith('http'):
                    self.add_job_from_url(source)
                else:
                    self.add_job_from_file(source)
            except Exception as e:
                print(f"Error loading {source}: {e}")

        # 3. Match jobs
        match_results = self.match_jobs()

        # 4. Create applications
        applications = self.create_applications(match_results)

        # 5. Submit applications
        if auto_submit or self.config.submission_method != 'manual':
            submitted_apps = self.submit_applications(applications, auto_submit=auto_submit)
        else:
            # Save for manual submission
            print("\nPreparing applications for manual submission...")
            for app in applications:
                filepath = save_application_to_file(app, self.config.output_dir)
                print(f"Saved: {filepath}")
            submitted_apps = applications

        # 6. Export results
        csv_path = Path(self.config.output_dir) / f"results_{Path(resume_path).stem}.csv"
        export_results_to_csv(applications, str(csv_path))
        print(f"\nResults exported to: {csv_path}")

        # Summary
        summary = {
            'total_jobs': len(self.jobs),
            'qualified_matches': len([r for r in match_results if r.is_qualified]),
            'applications_created': len(applications),
            'applications_submitted': len([a for a in submitted_apps if a.status.value == 'submitted']),
            'average_match_score': sum(r.match_score for r in match_results) / len(match_results) if match_results else 0
        }

        print("\n" + "="*60)
        print("JOB APPLICATION AGENT - COMPLETED")
        print("="*60)
        print(f"Total jobs analyzed: {summary['total_jobs']}")
        print(f"Qualified matches: {summary['qualified_matches']}")
        print(f"Applications created: {summary['applications_created']}")
        print(f"Applications submitted: {summary['applications_submitted']}")
        print(f"Average match score: {summary['average_match_score']*100:.1f}%")
        print("="*60 + "\n")

        return summary

    def get_summary(self) -> str:
        """
        Get a summary of the current state.

        Returns:
            Summary string
        """
        summary = f"""
Job Application Agent Summary
{'='*60}

Resume: {self.resume.name if self.resume else 'Not loaded'}
Jobs loaded: {len(self.jobs)}
Applications created: {len(self.applications)}

Configuration:
  - AI Matching: {self.config.use_ai_matching}
  - Min Match Score: {self.config.min_match_score * 100}%
  - Auto Submit Threshold: {self.config.auto_submit_threshold * 100}%
  - Submission Method: {self.config.submission_method}
  - Max Applications/Day: {self.config.max_applications_per_day}
"""
        return summary
