"""
Resume-Job matcher module.
Matches resumes to job postings using AI and traditional algorithms.
"""
from typing import List, Dict, Optional
import anthropic
import os

from ..models import Resume, JobPosting, MatchResult


class ResumeMatcher:
    """Matcher for resume-job compatibility."""

    def __init__(self, api_key: Optional[str] = None, use_ai: bool = True):
        """
        Initialize the resume matcher.

        Args:
            api_key: Anthropic API key (if None, reads from ANTHROPIC_API_KEY env var)
            use_ai: Whether to use AI for enhanced matching
        """
        self.use_ai = use_ai
        self.client = None

        if use_ai:
            api_key = api_key or os.environ.get('ANTHROPIC_API_KEY')
            if api_key:
                self.client = anthropic.Anthropic(api_key=api_key)
            else:
                print("Warning: No API key provided. Falling back to rule-based matching.")
                self.use_ai = False

    def match(self, resume: Resume, job: JobPosting, min_score: float = 0.3) -> MatchResult:
        """
        Match a resume to a job posting.

        Args:
            resume: Resume object
            job: JobPosting object
            min_score: Minimum score to consider qualified (0.0 to 1.0)

        Returns:
            MatchResult object
        """
        # Calculate basic skill match
        matched_skills, missing_skills = self._match_skills(resume, job)
        skill_score = self._calculate_skill_score(matched_skills, job.skills_required)

        # Calculate experience match
        experience_score = self._calculate_experience_score(resume, job)

        # Calculate base score (weighted average)
        base_score = (skill_score * 0.6) + (experience_score * 0.4)

        # Use AI for enhanced matching if available
        if self.use_ai and self.client:
            try:
                ai_result = self._ai_enhanced_match(resume, job, base_score)
                match_score = ai_result['score']
                recommendation = ai_result['recommendation']
                match_details = ai_result['details']
            except Exception as e:
                print(f"AI matching failed: {e}. Using rule-based score.")
                match_score = base_score
                recommendation = self._generate_recommendation(base_score, matched_skills, missing_skills)
                match_details = {}
        else:
            match_score = base_score
            recommendation = self._generate_recommendation(base_score, matched_skills, missing_skills)
            match_details = {}

        is_qualified = match_score >= min_score

        return MatchResult(
            job=job,
            resume=resume,
            match_score=match_score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            is_qualified=is_qualified,
            recommendation=recommendation,
            match_details=match_details
        )

    def match_multiple(self, resume: Resume, jobs: List[JobPosting], min_score: float = 0.3) -> List[MatchResult]:
        """
        Match a resume to multiple job postings.

        Args:
            resume: Resume object
            jobs: List of JobPosting objects
            min_score: Minimum score to consider qualified

        Returns:
            List of MatchResult objects, sorted by match score (descending)
        """
        results = []

        for job in jobs:
            result = self.match(resume, job, min_score)
            results.append(result)

        # Sort by match score (highest first)
        results.sort(key=lambda x: x.match_score, reverse=True)

        return results

    def _match_skills(self, resume: Resume, job: JobPosting) -> tuple[List[str], List[str]]:
        """Match skills between resume and job."""
        resume_skills = set(skill.lower() for skill in resume.get_all_skills())
        job_skills = set(skill.lower() for skill in job.skills_required)

        matched = []
        missing = []

        for job_skill in job.skills_required:
            job_skill_lower = job_skill.lower()

            # Exact match
            if job_skill_lower in resume_skills:
                matched.append(job_skill)
            # Partial match (e.g., "javascript" in resume matches "js" in job)
            elif any(job_skill_lower in rs or rs in job_skill_lower for rs in resume_skills):
                matched.append(job_skill)
            else:
                missing.append(job_skill)

        return matched, missing

    def _calculate_skill_score(self, matched_skills: List[str], required_skills: List[str]) -> float:
        """Calculate skill match score."""
        if not required_skills:
            return 0.5  # Neutral score if no skills specified

        match_ratio = len(matched_skills) / len(required_skills)
        return min(1.0, match_ratio)

    def _calculate_experience_score(self, resume: Resume, job: JobPosting) -> float:
        """Calculate experience match score."""
        if job.experience_years is None:
            return 0.5  # Neutral score if experience not specified

        if resume.total_experience_years >= job.experience_years:
            return 1.0
        elif resume.total_experience_years >= job.experience_years * 0.7:
            return 0.8
        elif resume.total_experience_years >= job.experience_years * 0.5:
            return 0.6
        else:
            return 0.4

    def _generate_recommendation(self, score: float, matched_skills: List[str], missing_skills: List[str]) -> str:
        """Generate recommendation based on match score."""
        if score >= 0.8:
            return f"Excellent match! You have {len(matched_skills)} matching skills. Highly recommended to apply."
        elif score >= 0.6:
            return f"Good match with {len(matched_skills)} matching skills. Consider applying."
        elif score >= 0.4:
            recommendation = f"Moderate match. You're missing {len(missing_skills)} key skills: {', '.join(missing_skills[:3])}."
            if len(missing_skills) > 3:
                recommendation += f" and {len(missing_skills) - 3} more."
            return recommendation
        else:
            return f"Low match. You're missing many required skills. May not be the best fit."

    def _ai_enhanced_match(self, resume: Resume, job: JobPosting, base_score: float) -> Dict:
        """Use AI to enhance matching with deeper analysis."""
        if not self.client:
            raise ValueError("AI client not initialized")

        prompt = f"""Analyze the following resume and job posting to determine compatibility.

RESUME:
Name: {resume.name}
Summary: {resume.summary}
Skills: {', '.join(resume.skills)}
Experience: {resume.get_experience_summary()}
Total Experience: {resume.total_experience_years} years

JOB POSTING:
Title: {job.title}
Company: {job.company}
Required Skills: {', '.join(job.skills_required)}
Required Experience: {job.experience_years} years
Requirements: {' '.join(job.requirements[:3])}

Base matching score (0.0-1.0): {base_score:.2f}

Please analyze:
1. How well does this candidate's experience align with the job requirements?
2. Are there transferable skills not captured in the base score?
3. Does the candidate's background suggest they could succeed in this role?
4. What are the key strengths and gaps?

Provide your response in this exact format:
SCORE: [a number between 0.0 and 1.0]
STRENGTHS: [brief list of key strengths]
GAPS: [brief list of gaps or concerns]
RECOMMENDATION: [one sentence recommendation]"""

        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text

            # Parse the response
            score_match = None
            strengths = ""
            gaps = ""
            recommendation = ""

            for line in response_text.split('\n'):
                if line.startswith('SCORE:'):
                    try:
                        score_match = float(line.split(':')[1].strip())
                    except (ValueError, IndexError):
                        score_match = base_score
                elif line.startswith('STRENGTHS:'):
                    strengths = line.split(':', 1)[1].strip()
                elif line.startswith('GAPS:'):
                    gaps = line.split(':', 1)[1].strip()
                elif line.startswith('RECOMMENDATION:'):
                    recommendation = line.split(':', 1)[1].strip()

            # Validate and adjust AI score to be within reasonable range of base score
            if score_match is None:
                score_match = base_score
            else:
                # Don't let AI deviate too much from base score
                score_match = max(base_score - 0.2, min(base_score + 0.2, score_match))
                score_match = max(0.0, min(1.0, score_match))

            return {
                'score': score_match,
                'recommendation': recommendation or self._generate_recommendation(score_match, [], []),
                'details': {
                    'strengths': strengths,
                    'gaps': gaps,
                    'ai_analysis': response_text
                }
            }

        except Exception as e:
            print(f"Error in AI matching: {e}")
            # Fall back to base score
            return {
                'score': base_score,
                'recommendation': self._generate_recommendation(base_score, [], []),
                'details': {'error': str(e)}
            }
