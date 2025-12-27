"""
Helper utility functions.
"""
import json
import csv
from typing import List, Dict
from datetime import datetime
from pathlib import Path

from ..models import Application, JobPosting, MatchResult


def save_application_to_file(application: Application, output_dir: str = './applications') -> str:
    """
    Save application details to a file.

    Args:
        application: Application object
        output_dir: Directory to save files

    Returns:
        Path to saved file
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Create filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    company = application.job.company.replace(' ', '_')
    title = application.job.title.replace(' ', '_')
    filename = f"{timestamp}_{company}_{title}.txt"
    filepath = Path(output_dir) / filename

    # Write application details
    with open(filepath, 'w') as f:
        f.write(f"Job Application - {application.job.title}\n")
        f.write("=" * 60 + "\n\n")

        f.write(f"Company: {application.job.company}\n")
        f.write(f"Position: {application.job.title}\n")
        f.write(f"Location: {application.job.location}\n")
        f.write(f"Job Type: {application.job.job_type.value}\n")
        f.write(f"URL: {application.job.url}\n\n")

        f.write(f"Match Score: {application.match_result.get_match_percentage()}%\n")
        f.write(f"Status: {application.status.value}\n")
        f.write(f"Qualified: {'Yes' if application.match_result.is_qualified else 'No'}\n\n")

        f.write(f"Matched Skills ({len(application.match_result.matched_skills)}):\n")
        for skill in application.match_result.matched_skills:
            f.write(f"  - {skill}\n")
        f.write("\n")

        if application.match_result.missing_skills:
            f.write(f"Missing Skills ({len(application.match_result.missing_skills)}):\n")
            for skill in application.match_result.missing_skills:
                f.write(f"  - {skill}\n")
            f.write("\n")

        f.write(f"Recommendation:\n{application.match_result.recommendation}\n\n")

        if application.cover_letter:
            f.write("Cover Letter:\n")
            f.write("-" * 60 + "\n")
            f.write(application.cover_letter)
            f.write("\n" + "-" * 60 + "\n\n")

        if application.notes:
            f.write(f"Notes:\n{application.notes}\n\n")

        f.write(f"Generated: {datetime.now().isoformat()}\n")

    return str(filepath)


def load_jobs_from_file(filepath: str) -> List[JobPosting]:
    """
    Load job postings from a JSON file.

    Args:
        filepath: Path to JSON file

    Returns:
        List of JobPosting objects
    """
    from ..parsers import JobParser

    parser = JobParser()
    jobs = []

    with open(filepath, 'r') as f:
        data = json.load(f)

    # Handle both single job and list of jobs
    if isinstance(data, list):
        for job_data in data:
            jobs.append(parser.parse_from_json(job_data))
    else:
        jobs.append(parser.parse_from_json(data))

    return jobs


def export_results_to_csv(applications: List[Application], output_path: str):
    """
    Export application results to CSV file.

    Args:
        applications: List of Application objects
        output_path: Path to output CSV file
    """
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)

        # Header
        writer.writerow([
            'Company',
            'Position',
            'Location',
            'Match Score (%)',
            'Qualified',
            'Matched Skills',
            'Missing Skills',
            'Status',
            'Applied Date',
            'Job URL'
        ])

        # Data rows
        for app in applications:
            writer.writerow([
                app.job.company,
                app.job.title,
                app.job.location,
                app.match_result.get_match_percentage(),
                'Yes' if app.match_result.is_qualified else 'No',
                ', '.join(app.match_result.matched_skills),
                ', '.join(app.match_result.missing_skills),
                app.status.value,
                app.applied_at.isoformat() if app.applied_at else '',
                app.job.url
            ])


def format_match_summary(match_result: MatchResult) -> str:
    """
    Format a match result as a readable summary.

    Args:
        match_result: MatchResult object

    Returns:
        Formatted summary string
    """
    summary = f"""
{'='*60}
Job Match Summary
{'='*60}

Position: {match_result.job.title}
Company: {match_result.job.company}
Location: {match_result.job.location}

Match Score: {match_result.get_match_percentage()}%
Qualified: {'✓ Yes' if match_result.is_qualified else '✗ No'}

Matched Skills ({len(match_result.matched_skills)}):
"""

    for skill in match_result.matched_skills:
        summary += f"  ✓ {skill}\n"

    if match_result.missing_skills:
        summary += f"\nMissing Skills ({len(match_result.missing_skills)}):\n"
        for skill in match_result.missing_skills:
            summary += f"  ✗ {skill}\n"

    summary += f"\nRecommendation:\n{match_result.recommendation}\n"
    summary += "=" * 60

    return summary


def filter_applications_by_score(applications: List[Application], min_score: float) -> List[Application]:
    """
    Filter applications by minimum match score.

    Args:
        applications: List of Application objects
        min_score: Minimum match score (0.0 to 1.0)

    Returns:
        Filtered list of applications
    """
    return [app for app in applications if app.match_result.match_score >= min_score]


def sort_applications_by_score(applications: List[Application], descending: bool = True) -> List[Application]:
    """
    Sort applications by match score.

    Args:
        applications: List of Application objects
        descending: Sort in descending order (highest scores first)

    Returns:
        Sorted list of applications
    """
    return sorted(applications, key=lambda x: x.match_result.match_score, reverse=descending)
