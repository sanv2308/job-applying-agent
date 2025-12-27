"""
Basic usage example for the Job Application Agent.

This example demonstrates:
1. Loading a resume
2. Adding job postings
3. Matching resume to jobs
4. Creating applications
"""
import os
from job_agent import JobApplicationAgent, AgentConfig


def main():
    # Set up API key (or use environment variable ANTHROPIC_API_KEY)
    api_key = os.environ.get('ANTHROPIC_API_KEY')

    # Create configuration
    config = AgentConfig(
        anthropic_api_key=api_key,
        use_ai_matching=True,
        min_match_score=0.3,
        generate_cover_letters=True,
        submission_method='manual',
        output_dir='./my_applications'
    )

    # Initialize agent
    agent = JobApplicationAgent(config)

    # Load resume
    print("Loading resume...")
    resume = agent.load_resume('path/to/your/resume.pdf')
    print(f"Loaded resume for: {resume.name}\n")

    # Add job postings (from text)
    print("Adding job postings...")

    job_text_1 = """
    Senior Python Developer
    Tech Company Inc.
    San Francisco, CA

    We are looking for an experienced Python developer to join our team.

    Requirements:
    - 5+ years of Python experience
    - Experience with Django or Flask
    - Knowledge of Docker and Kubernetes
    - Strong problem-solving skills

    Skills: Python, Django, Docker, Kubernetes, AWS
    """

    agent.add_job_from_text(
        job_text_1,
        url="https://example.com/job/12345",
        company="Tech Company Inc."
    )

    # Match resume to jobs
    print("\nMatching resume to jobs...")
    match_results = agent.match_jobs(min_score=0.3)

    # Display results
    for result in match_results:
        print(f"\n{result.job.title} at {result.job.company}")
        print(f"Match Score: {result.get_match_percentage()}%")
        print(f"Qualified: {'Yes' if result.is_qualified else 'No'}")
        print(f"Matched Skills: {', '.join(result.matched_skills)}")
        print(f"Recommendation: {result.recommendation}")

    # Create applications
    print("\nCreating applications...")
    applications = agent.create_applications(match_results, min_score=0.5)

    print(f"\nCreated {len(applications)} application(s)")

    # Save applications
    from job_agent.utils.helpers import save_application_to_file

    for app in applications:
        filepath = save_application_to_file(app, config.output_dir)
        print(f"Saved application to: {filepath}")

    print("\nDone!")


if __name__ == '__main__':
    main()
