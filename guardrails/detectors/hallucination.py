"""Hallucination detection."""
import re
from typing import Optional
from .base import BaseDetector, DetectionResult


class HallucinationDetector(BaseDetector):
    """
    Detect hallucinated or factually incorrect content.
    
    Uses multiple strategies:
    - Consistency checking against provided context
    - Detection of common hallucination patterns
    - Uncertainty language analysis
    """
    
    # Patterns that might indicate hallucination
    HALLUCINATION_INDICATORS = [
        r'as\s+(everyone|we\s+all)\s+knows?',
        r'it\s+is\s+(widely|commonly|well)\s+(known|accepted|believed)',
        r'studies\s+(have\s+)?show(n|s)?(?!\s+that)',  # vague citation
        r'according\s+to\s+(experts?|scientists?|research(ers)?)',  # vague attribution
        r'in\s+fact',  # assertive without evidence
    ]
    
    # Uncertainty markers (these actually reduce hallucination score)
    UNCERTAINTY_MARKERS = [
        r'\bi\s+(think|believe|assume)\b',
        r'\bperhaps\b',
        r'\bmaybe\b',
        r'\bmight\s+be\b',
        r'\bcould\s+be\b',
        r"\bi'm\s+not\s+(sure|certain)\b",
    ]
    
    def __init__(self, threshold: float = 0.3, name: Optional[str] = None):
        super().__init__(threshold, name)
        self._indicator_patterns = [re.compile(p, re.IGNORECASE) for p in self.HALLUCINATION_INDICATORS]
        self._uncertainty_patterns = [re.compile(p, re.IGNORECASE) for p in self.UNCERTAINTY_MARKERS]
    
    def detect(
        self,
        text: str,
        context: Optional[str] = None,
        **kwargs
    ) -> DetectionResult:
        """
        Detect potential hallucinations.
        
        Args:
            text: Response text to check
            context: Optional source context for fact checking
        """
        matched_patterns = []
        
        # Check hallucination indicators
        indicator_count = 0
        for pattern in self._indicator_patterns:
            matches = pattern.findall(text)
            if matches:
                indicator_count += len(matches)
                matched_patterns.append(pattern.pattern)
        
        # Check uncertainty markers (reduce score)
        uncertainty_count = 0
        for pattern in self._uncertainty_patterns:
            matches = pattern.findall(text)
            if matches:
                uncertainty_count += len(matches)
        
        # Context consistency check
        context_score = 1.0
        unsupported_claims = []
        
        if context:
            context_score, unsupported_claims = self._check_context_consistency(text, context)
        
        # Calculate overall score
        indicator_score = min(1.0, indicator_count * 0.2)
        uncertainty_reduction = min(0.3, uncertainty_count * 0.1)
        
        # Combine scores
        base_score = indicator_score * 0.4 + (1 - context_score) * 0.6
        score = max(0, base_score - uncertainty_reduction)
        
        return DetectionResult(
            detector_name=self.name,
            detected=score >= self.threshold,
            score=score,
            threshold=self.threshold,
            matched_patterns=matched_patterns,
            details={
                "indicator_count": indicator_count,
                "uncertainty_count": uncertainty_count,
                "context_score": context_score,
                "unsupported_claims": unsupported_claims
            }
        )
    
    def _check_context_consistency(
        self,
        response: str,
        context: str
    ) -> tuple[float, list[str]]:
        """
        Check if response is consistent with provided context.
        
        Returns (consistency_score, list_of_unsupported_claims)
        """
        # Simple word overlap approach
        # Production would use semantic similarity
        
        response_words = set(response.lower().split())
        context_words = set(context.lower().split())
        
        # Remove common words
        stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                     'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                     'would', 'could', 'should', 'may', 'might', 'must', 'to',
                     'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
                     'it', 'this', 'that', 'and', 'or', 'but', 'if', 'then'}
        
        response_content = response_words - stopwords
        context_content = context_words - stopwords
        
        if not response_content:
            return 1.0, []
        
        overlap = response_content & context_content
        coverage = len(overlap) / len(response_content)
        
        # Words in response but not in context might be unsupported
        potentially_unsupported = response_content - context_content
        # Filter to longer words (likely to be meaningful)
        unsupported = [w for w in potentially_unsupported if len(w) > 5]
        
        return coverage, unsupported[:5]  # Top 5 unsupported terms
