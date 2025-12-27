"""
Configuration management for the job application agent.
"""
import os
from dataclasses import dataclass, field
from typing import Optional, Dict, List
import json


@dataclass
class AgentConfig:
    """Configuration for the job application agent."""

    # API Keys
    anthropic_api_key: Optional[str] = None

    # Matching settings
    use_ai_matching: bool = True
    min_match_score: float = 0.3
    auto_submit_threshold: float = 0.8

    # Application settings
    generate_cover_letters: bool = True
    submission_method: str = 'manual'  # 'manual', 'api', 'web', 'email'

    # File paths
    resume_path: Optional[str] = None
    output_dir: str = './applications'

    # Job search settings
    job_sources: List[str] = field(default_factory=list)
    search_keywords: List[str] = field(default_factory=list)
    excluded_companies: List[str] = field(default_factory=list)

    # Additional settings
    max_applications_per_day: int = 10
    headless_browser: bool = True
    debug_mode: bool = False

    def __post_init__(self):
        """Initialize configuration from environment variables if not set."""
        if self.anthropic_api_key is None:
            self.anthropic_api_key = os.environ.get('ANTHROPIC_API_KEY')

        # Create output directory if it doesn't exist
        if self.output_dir:
            os.makedirs(self.output_dir, exist_ok=True)

    @classmethod
    def from_file(cls, config_path: str) -> 'AgentConfig':
        """
        Load configuration from a JSON file.

        Args:
            config_path: Path to configuration file

        Returns:
            AgentConfig object
        """
        with open(config_path, 'r') as f:
            data = json.load(f)

        return cls(**data)

    @classmethod
    def from_dict(cls, data: Dict) -> 'AgentConfig':
        """
        Create configuration from a dictionary.

        Args:
            data: Configuration dictionary

        Returns:
            AgentConfig object
        """
        return cls(**data)

    def to_dict(self) -> Dict:
        """
        Convert configuration to dictionary.

        Returns:
            Configuration as dictionary
        """
        return {
            'anthropic_api_key': self.anthropic_api_key,
            'use_ai_matching': self.use_ai_matching,
            'min_match_score': self.min_match_score,
            'auto_submit_threshold': self.auto_submit_threshold,
            'generate_cover_letters': self.generate_cover_letters,
            'submission_method': self.submission_method,
            'resume_path': self.resume_path,
            'output_dir': self.output_dir,
            'job_sources': self.job_sources,
            'search_keywords': self.search_keywords,
            'excluded_companies': self.excluded_companies,
            'max_applications_per_day': self.max_applications_per_day,
            'headless_browser': self.headless_browser,
            'debug_mode': self.debug_mode
        }

    def save(self, config_path: str):
        """
        Save configuration to a JSON file.

        Args:
            config_path: Path to save configuration
        """
        # Don't save API key to file for security
        config_dict = self.to_dict()
        config_dict['anthropic_api_key'] = None

        with open(config_path, 'w') as f:
            json.dump(config_dict, f, indent=2)

    def validate(self) -> List[str]:
        """
        Validate configuration settings.

        Returns:
            List of validation errors (empty if valid)
        """
        errors = []

        if self.min_match_score < 0 or self.min_match_score > 1:
            errors.append("min_match_score must be between 0 and 1")

        if self.auto_submit_threshold < 0 or self.auto_submit_threshold > 1:
            errors.append("auto_submit_threshold must be between 0 and 1")

        if self.submission_method not in ['manual', 'api', 'web', 'email']:
            errors.append("submission_method must be one of: manual, api, web, email")

        if self.max_applications_per_day < 1:
            errors.append("max_applications_per_day must be at least 1")

        if self.use_ai_matching and not self.anthropic_api_key:
            errors.append("anthropic_api_key required when use_ai_matching is True")

        return errors


# Default configuration
DEFAULT_CONFIG = AgentConfig(
    use_ai_matching=True,
    min_match_score=0.3,
    auto_submit_threshold=0.8,
    generate_cover_letters=True,
    submission_method='manual',
    output_dir='./applications',
    max_applications_per_day=10,
    headless_browser=True,
    debug_mode=False
)
