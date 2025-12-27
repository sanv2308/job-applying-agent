# Job Application Agent

An intelligent Python agent that automates the job application process by reading job postings, matching them to your resume, and preparing/submitting applications with AI-generated cover letters.

## Features

- **Resume Parsing**: Extract structured data from resumes in PDF, DOCX, TXT, or JSON format
- **Job Posting Parsing**: Parse job postings from text, HTML, JSON, or URLs
- **AI-Powered Matching**: Use Claude AI to intelligently match resumes to job requirements
- **Cover Letter Generation**: Automatically generate personalized cover letters using Claude
- **Application Management**: Track and manage all applications in one place
- **Batch Processing**: Process multiple jobs at once with configurable thresholds
- **Export Results**: Save applications and export results to CSV

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/job-applying-agent.git
cd job-applying-agent

# Install dependencies
pip install -r requirements.txt

# Set up your Anthropic API key
export ANTHROPIC_API_KEY='your-api-key-here'
```

## Quick Start

```python
from job_agent import JobApplicationAgent, AgentConfig

# Initialize the agent
config = AgentConfig(
    use_ai_matching=True,
    min_match_score=0.3,
    generate_cover_letters=True
)
agent = JobApplicationAgent(config)

# Load your resume
agent.load_resume('path/to/resume.pdf')

# Add job postings
agent.add_job_from_url('https://example.com/job-posting')
agent.add_job_from_text(job_description_text)

# Match and create applications
match_results = agent.match_jobs()
applications = agent.create_applications(match_results)

# Results are automatically saved to ./applications/
```

## Usage Examples

### Basic Usage

```python
import os
from job_agent import JobApplicationAgent, AgentConfig

# Configure the agent
config = AgentConfig(
    anthropic_api_key=os.environ.get('ANTHROPIC_API_KEY'),
    use_ai_matching=True,
    min_match_score=0.3,
    generate_cover_letters=True,
    submission_method='manual',
    output_dir='./my_applications'
)

# Initialize and run
agent = JobApplicationAgent(config)
agent.load_resume('resume.pdf')
agent.add_job_from_text(job_description)

# Match and create applications
results = agent.match_jobs()
apps = agent.create_applications(results, min_score=0.5)
```

### Batch Processing

```python
# Process multiple jobs from a file
agent = JobApplicationAgent(config)

results = agent.run(
    resume_path='resume.pdf',
    job_sources=['jobs.json', 'https://example.com/job'],
    auto_submit=False
)

print(f"Processed {results['total_jobs']} jobs")
print(f"Created {results['applications_created']} applications")
```

### Custom Matching

```python
from job_agent import ResumeMatcher, JobParser, ResumeParser

# Initialize components
parser = JobParser()
matcher = ResumeMatcher(use_ai=True)

# Parse and match
resume = ResumeParser().parse_from_file('resume.pdf')
job = parser.parse_from_text(job_description)

# Get detailed match results
match_result = matcher.match(resume, job, min_score=0.5)

print(f"Match Score: {match_result.get_match_percentage()}%")
print(f"Matched Skills: {match_result.matched_skills}")
print(f"Recommendation: {match_result.recommendation}")
```

## Configuration

The agent can be configured using `AgentConfig`:

```python
config = AgentConfig(
    # API Configuration
    anthropic_api_key='your-key',          # Or use ANTHROPIC_API_KEY env var

    # Matching Settings
    use_ai_matching=True,                  # Use AI for enhanced matching
    min_match_score=0.3,                   # Minimum score to consider (0.0-1.0)
    auto_submit_threshold=0.8,             # Auto-submit threshold

    # Application Settings
    generate_cover_letters=True,           # Generate cover letters
    submission_method='manual',            # 'manual', 'api', 'web', 'email'
    max_applications_per_day=10,          # Daily application limit

    # File Settings
    resume_path='path/to/resume.pdf',
    output_dir='./applications',           # Output directory

    # Job Search Settings
    search_keywords=['python', 'remote'],
    excluded_companies=['Company A'],
)
```

## Project Structure

```
job-applying-agent/
├── job_agent/
│   ├── __init__.py
│   ├── agent.py                  # Main orchestrator
│   ├── models.py                 # Data models
│   ├── config.py                 # Configuration management
│   ├── parsers/
│   │   ├── job_parser.py         # Job posting parser
│   │   └── resume_parser.py      # Resume parser
│   ├── matcher/
│   │   └── resume_matcher.py     # Resume-job matcher
│   ├── submitter/
│   │   └── application_submitter.py  # Application submitter
│   └── utils/
│       └── helpers.py            # Utility functions
├── examples/
│   ├── basic_usage.py
│   ├── batch_processing.py
│   └── custom_matching.py
├── requirements.txt
└── README.md
```

## Core Components

### 1. Resume Parser

Parses resumes from multiple formats:

```python
from job_agent.parsers import ResumeParser

parser = ResumeParser()
resume = parser.parse_from_file('resume.pdf')  # PDF, DOCX, TXT, JSON

print(f"Name: {resume.name}")
print(f"Skills: {resume.skills}")
print(f"Experience: {resume.total_experience_years} years")
```

### 2. Job Parser

Parses job postings from various sources:

```python
from job_agent.parsers import JobParser

parser = JobParser()

# From text
job = parser.parse_from_text(job_description)

# From URL
job = parser.parse_from_url('https://example.com/job')

# From JSON
job = parser.parse_from_json(job_data)
```

### 3. Resume Matcher

Matches resumes to jobs using AI:

```python
from job_agent.matcher import ResumeMatcher

matcher = ResumeMatcher(use_ai=True)
match_result = matcher.match(resume, job)

print(f"Match: {match_result.get_match_percentage()}%")
print(f"Qualified: {match_result.is_qualified}")
print(f"Matched Skills: {match_result.matched_skills}")
```

### 4. Application Submitter

Creates and submits applications:

```python
from job_agent.submitter import ApplicationSubmitter

submitter = ApplicationSubmitter(use_ai=True)

# Create application with cover letter
app = submitter.create_application(
    job=job,
    resume=resume,
    match_result=match_result,
    generate_cover_letter=True
)

# Submit (various methods)
submitter.submit_application(app, method='manual')
```

## Data Models

### Resume
- name, email, phone
- summary, skills
- experience, education
- certifications, projects
- linkedin_url, portfolio_url

### JobPosting
- title, company, location
- description, requirements
- skills_required, experience_years
- job_type, salary_range

### MatchResult
- match_score (0.0 to 1.0)
- matched_skills, missing_skills
- is_qualified, recommendation
- match_details (AI analysis)

### Application
- job, resume, match_result
- status, applied_at
- cover_letter, custom_answers

## Advanced Features

### AI-Enhanced Matching

The matcher uses Claude AI to provide deeper analysis beyond simple keyword matching:

- Identifies transferable skills
- Analyzes experience relevance
- Provides detailed strengths and gaps
- Generates actionable recommendations

### Cover Letter Generation

Automatically generates personalized cover letters:

```python
cover_letter = submitter.generate_cover_letter(job, resume, match_result)
```

The AI considers:
- Job requirements and candidate skills
- Match analysis results
- Company and role context
- Professional tone and format

### Batch Submission

Process multiple applications efficiently:

```python
applications = agent.create_applications(match_results)
submitted = agent.submit_applications(
    applications,
    method='manual',
    auto_submit=True  # Only submit high-scoring matches
)
```

## Export and Reporting

### Save Applications

```python
from job_agent.utils.helpers import save_application_to_file

filepath = save_application_to_file(application, './applications')
```

### Export to CSV

```python
from job_agent.utils.helpers import export_results_to_csv

export_results_to_csv(applications, 'results.csv')
```

## Requirements

- Python 3.8+
- anthropic >= 0.40.0
- requests >= 2.31.0
- beautifulsoup4 >= 4.12.0
- PyPDF2 >= 3.0.0
- python-docx >= 1.0.0
- selenium >= 4.15.0 (optional, for web automation)

## Environment Variables

```bash
# Required for AI features
export ANTHROPIC_API_KEY='your-api-key'
```

## Best Practices

1. **Review AI-Generated Content**: Always review cover letters before submission
2. **Set Appropriate Thresholds**: Adjust min_match_score based on your needs
3. **Respect Rate Limits**: Use max_applications_per_day to avoid overwhelming yourself
4. **Keep Resume Updated**: Ensure your resume file is current
5. **Manual Review**: Use 'manual' submission method for final review

## Limitations

- Web form automation requires specific selectors per site
- Email submission requires SMTP configuration
- PDF parsing quality depends on document structure
- AI matching requires valid Anthropic API key

## Contributing

Contributions are welcome! Please feel free to submit pull requests.

## License

MIT License - see LICENSE file for details

## Disclaimer

This tool is designed to assist with job applications. Always review applications before submission and ensure compliance with each platform's terms of service.
