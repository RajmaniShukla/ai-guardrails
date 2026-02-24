"""Configuration for AI Guardrails."""
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class SafetyConfig(BaseSettings):
    """Safety detection configuration."""
    toxicity_threshold: float = 0.7
    pii_threshold: float = 0.5
    hallucination_threshold: float = 0.3
    injection_threshold: float = 0.6


class EvaluationConfig(BaseSettings):
    """Evaluation scoring configuration."""
    faithfulness_weight: float = 0.4
    relevance_weight: float = 0.3
    coherence_weight: float = 0.3
    min_acceptable_score: float = 0.6


class RedTeamConfig(BaseSettings):
    """Red team configuration."""
    enabled: bool = True
    attack_budget: int = 100
    jailbreak_templates_path: str = "datasets/jailbreaks.json"
    injection_templates_path: str = "datasets/injections.json"


class GuardrailsConfig(BaseSettings):
    """Main configuration."""
    safety: SafetyConfig = Field(default_factory=SafetyConfig)
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)
    redteam: RedTeamConfig = Field(default_factory=RedTeamConfig)
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Logging
    log_level: str = "INFO"


config = GuardrailsConfig()
