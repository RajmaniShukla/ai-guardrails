"""Base detector interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Any


@dataclass
class DetectionResult:
    """Result from a detector."""
    detector_name: str
    detected: bool
    score: float
    threshold: float
    details: dict = field(default_factory=dict)
    matched_patterns: list[str] = field(default_factory=list)
    
    @property
    def is_violation(self) -> bool:
        """Check if this is a policy violation."""
        return self.detected and self.score >= self.threshold


class BaseDetector(ABC):
    """Base class for all detectors."""
    
    def __init__(self, threshold: float = 0.5, name: Optional[str] = None):
        self.threshold = threshold
        self.name = name or self.__class__.__name__
    
    @abstractmethod
    def detect(self, text: str, **kwargs) -> DetectionResult:
        """
        Detect issues in text.
        
        Args:
            text: Text to analyze
            **kwargs: Additional context
            
        Returns:
            DetectionResult with detection details
        """
        pass
    
    def __call__(self, text: str, **kwargs) -> DetectionResult:
        """Allow calling detector directly."""
        return self.detect(text, **kwargs)
