"""
Custom matching example for the Job Application Agent.

This example demonstrates:
1. Custom resume and job parsing
2. Fine-tuned matching parameters
3. Detailed match analysis
"""
import os
from job_agent import (
    JobApplicationAgent,
    AgentConfig,
    JobParser,
    ResumeParser,
    ResumeMatcher
)


def main():
    # Initialize components separately for fine-grained control
    job_parser = JobParser()
    resume_parser = ResumeParser()
    matcher = ResumeMatcher(
        api_key=os.environ.get('ANTHROPIC_API_KEY'),
        use_ai=True
    )

    # Parse resume
    print("Parsing resume...")
    resume = resume_parser.parse_from_file('path/to/resume.pdf')

    print(f"Resume: {resume.name}")
    print(f"Skills: {', '.join(resume.skills[:10])}")
    print(f"Experience: {resume.total_experience_years} years\n")

    # Parse job from text
    job_text = """
    Lead Software Engineer
    Innovative Solutions LLC
    Remote

    We are seeking a talented Lead Software Engineer to join our growing team.

    Requirements:
    - 7+ years of software development experience
    - Expert in Python, Java, or Go
    - Experience with microservices architecture
    - Strong leadership and mentoring skills
    - AWS or Azure cloud experience

    Preferred:
    - Docker and Kubernetes
    - CI/CD pipelines
    - Agile methodologies

    Salary: $150,000 - $200,000
    """

    print("Parsing job posting...")
    job = job_parser.parse_from_text(
        job_text,
        url="https://example.com/jobs/lead-engineer",
        company="Innovative Solutions LLC"
    )

    print(f"Job: {job.title}")
    print(f"Company: {job.company}")
    print(f"Required Skills: {', '.join(job.skills_required)}")
    print(f"Experience Required: {job.experience_years} years\n")

    # Perform matching with different thresholds
    thresholds = [0.3, 0.5, 0.7]

    for threshold in thresholds:
        print(f"\n{'='*60}")
        print(f"Matching with threshold: {threshold * 100}%")
        print('='*60)

        match_result = matcher.match(resume, job, min_score=threshold)

        print(f"Match Score: {match_result.get_match_percentage()}%")
        print(f"Qualified: {'Yes' if match_result.is_qualified else 'No'}")

        print(f"\nMatched Skills ({len(match_result.matched_skills)}):")
        for skill in match_result.matched_skills:
            print(f"  ✓ {skill}")

        if match_result.missing_skills:
            print(f"\nMissing Skills ({len(match_result.missing_skills)}):")
            for skill in match_result.missing_skills[:5]:
                print(f"  ✗ {skill}")

        print(f"\nRecommendation: {match_result.recommendation}")

        if match_result.match_details:
            print(f"\nAI Analysis:")
            if 'strengths' in match_result.match_details:
                print(f"  Strengths: {match_result.match_details['strengths']}")
            if 'gaps' in match_result.match_details:
                print(f"  Gaps: {match_result.match_details['gaps']}")

    print("\n" + "="*60)


if __name__ == '__main__':
    main()
