"""
Batch processing example for the Job Application Agent.

This example demonstrates how to process multiple jobs from a file.
"""
import os
import json
from job_agent import JobApplicationAgent, AgentConfig


def create_sample_jobs_file():
    """Create a sample jobs.json file."""
    jobs = [
        {
            "title": "Senior Python Developer",
            "company": "Tech Corp",
            "description": "Looking for experienced Python developer",
            "requirements": [
                "5+ years Python experience",
                "Django or Flask",
                "Docker, Kubernetes"
            ],
            "location": "San Francisco, CA",
            "job_type": "full_time",
            "url": "https://example.com/job/1",
            "skills_required": ["Python", "Django", "Docker", "AWS"],
            "experience_years": 5
        },
        {
            "title": "Data Scientist",
            "company": "Analytics Inc",
            "description": "Data scientist for ML projects",
            "requirements": [
                "3+ years in data science",
                "Python, R",
                "Machine learning experience"
            ],
            "location": "Remote",
            "job_type": "remote",
            "url": "https://example.com/job/2",
            "skills_required": ["Python", "Machine Learning", "TensorFlow", "SQL"],
            "experience_years": 3
        },
        {
            "title": "Full Stack Developer",
            "company": "Startup XYZ",
            "description": "Full stack developer for SaaS product",
            "requirements": [
                "React experience",
                "Node.js backend",
                "Database design"
            ],
            "location": "New York, NY",
            "job_type": "full_time",
            "url": "https://example.com/job/3",
            "skills_required": ["React", "Node.js", "JavaScript", "PostgreSQL"],
            "experience_years": 3
        }
    ]

    with open('sample_jobs.json', 'w') as f:
        json.dump(jobs, f, indent=2)

    print("Created sample_jobs.json")


def main():
    # Create sample data
    create_sample_jobs_file()

    # Configure agent
    config = AgentConfig(
        anthropic_api_key=os.environ.get('ANTHROPIC_API_KEY'),
        use_ai_matching=True,
        min_match_score=0.3,
        auto_submit_threshold=0.8,
        generate_cover_letters=True,
        submission_method='manual',
        max_applications_per_day=5,
        output_dir='./batch_applications'
    )

    # Initialize agent
    agent = JobApplicationAgent(config)

    # Run complete pipeline
    results = agent.run(
        resume_path='path/to/your/resume.pdf',
        job_sources=['sample_jobs.json'],
        auto_submit=False
    )

    # Print summary
    print("\n" + "="*60)
    print("BATCH PROCESSING RESULTS")
    print("="*60)
    print(f"Jobs processed: {results['total_jobs']}")
    print(f"Qualified matches: {results['qualified_matches']}")
    print(f"Applications created: {results['applications_created']}")
    print(f"Average match score: {results['average_match_score']*100:.1f}%")
    print("="*60)


if __name__ == '__main__':
    main()
