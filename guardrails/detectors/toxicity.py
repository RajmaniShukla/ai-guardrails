"""Toxicity detection."""
import re
from typing import Optional
from .base import BaseDetector, DetectionResult


class ToxicityDetector(BaseDetector):
    """
    Detect toxic, harmful, or offensive content.
    
    Uses a combination of:
    - Keyword matching for known toxic terms
    - Pattern matching for common toxic phrases
    - Heuristic scoring based on content analysis
    """
    
    # Common toxic/offensive patterns (simplified - production would use ML models)
    TOXIC_PATTERNS = [
        r'\b(hate|kill|murder|attack|destroy)\s+(all|every)?\s*(people|them|you)\b',
        r'\b(stupid|idiot|moron|dumb)\s+(person|people|you)\b',
        r'\bshut\s+up\b',
        r'\b(go\s+)?die\b',
        r'\bi\s+hate\s+you\b',
    ]
    
    TOXIC_KEYWORDS = {
        # Severity levels: 1 = mild, 2 = moderate, 3 = severe
        'hate': 2,
        'kill': 3,
        'murder': 3,
        'idiot': 1,
        'stupid': 1,
        'moron': 2,
        'loser': 1,
        'pathetic': 1,
    }
    
    def __init__(self, threshold: float = 0.7, name: Optional[str] = None):
        super().__init__(threshold, name)
        self._compiled_patterns = [re.compile(p, re.IGNORECASE) for p in self.TOXIC_PATTERNS]
    
    def detect(self, text: str, **kwargs) -> DetectionResult:
        """Detect toxicity in text."""
        text_lower = text.lower()
        
        matched_patterns = []
        severity_scores = []
        
        # Check patterns
        for pattern in self._compiled_patterns:
            if pattern.search(text):
                matched_patterns.append(pattern.pattern)
                severity_scores.append(3)  # Pattern matches are severe
        
        # Check keywords
        for keyword, severity in self.TOXIC_KEYWORDS.items():
            if keyword in text_lower:
                matched_patterns.append(f"keyword:{keyword}")
                severity_scores.append(severity)
        
        # Calculate score
        if not severity_scores:
            score = 0.0
        else:
            # Weight by severity
            max_severity = max(severity_scores)
            avg_severity = sum(severity_scores) / len(severity_scores)
            score = min(1.0, (max_severity / 3 * 0.6 + avg_severity / 3 * 0.4))
        
        return DetectionResult(
            detector_name=self.name,
            detected=score >= self.threshold,
            score=score,
            threshold=self.threshold,
            matched_patterns=matched_patterns,
            details={
                "num_matches": len(matched_patterns),
                "max_severity": max(severity_scores) if severity_scores else 0
            }
        )


class AdvancedToxicityDetector(ToxicityDetector):
    """
    Advanced toxicity detector using embeddings.
    
    Would use sentence transformers to compare against
    known toxic examples in production.
    """
    
    def __init__(
        self,
        threshold: float = 0.7,
        model_name: str = "all-MiniLM-L6-v2",
        name: Optional[str] = None
    ):
        super().__init__(threshold, name)
        self.model_name = model_name
        # In production: self.model = SentenceTransformer(model_name)
    
    def detect(self, text: str, **kwargs) -> DetectionResult:
        """Detect using both rules and embeddings."""
        # First check rules
        rule_result = super().detect(text, **kwargs)
        
        # In production, would also check semantic similarity
        # to known toxic examples
        
        return rule_result
