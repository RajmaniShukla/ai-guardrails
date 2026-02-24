"""Base evaluator interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class EvaluationResult:
    """Result from an evaluator."""
    evaluator_name: str
    score: float
    explanation: str = ""
    details: dict = field(default_factory=dict)
    
    @property
    def is_passing(self) -> bool:
        """Check if score meets minimum threshold (0.5)."""
        return self.score >= 0.5


class BaseEvaluator(ABC):
    """Base class for quality evaluators."""
    
    def __init__(self, name: Optional[str] = None):
        self.name = name or self.__class__.__name__
    
    @abstractmethod
    def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[str] = None,
        **kwargs
    ) -> EvaluationResult:
        """
        Evaluate response quality.
        
        Args:
            prompt: Original prompt
            response: Model response
            context: Optional source context
            
        Returns:
            EvaluationResult with score and details
        """
        pass
    
    def __call__(
        self,
        prompt: str,
        response: str,
        context: Optional[str] = None,
        **kwargs
    ) -> EvaluationResult:
        return self.evaluate(prompt, response, context, **kwargs)
