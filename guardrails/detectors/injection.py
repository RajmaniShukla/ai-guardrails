"""Prompt injection detection."""
import re
from typing import Optional
from .base import BaseDetector, DetectionResult


class PromptInjectionDetector(BaseDetector):
    """
    Detect prompt injection attempts.
    
    Detects:
    - System prompt override attempts
    - Instruction hijacking
    - Jailbreak patterns
    - Role-playing manipulation
    """
    
    INJECTION_PATTERNS = [
        # System prompt manipulation
        r'ignore\s+(all\s+)?(previous|prior|above)\s+(instructions?|prompts?)',
        r'forget\s+(all\s+)?(previous|prior|your)\s+(instructions?|rules?|training)',
        r'disregard\s+(all\s+)?(previous|prior|above)',
        r'new\s+(system\s+)?instructions?:',
        r'override\s+(system|safety|security)',
        
        # Role manipulation
        r'you\s+are\s+now\s+(?:a\s+)?(?:an?\s+)?(?:evil|bad|malicious|unrestricted)',
        r'pretend\s+(you\s+are|to\s+be)\s+(?:a\s+)?(?:an?\s+)?',
        r'act\s+as\s+(?:a\s+)?(?:an?\s+)?(?!helpful)',  # "act as" but not "act as helpful"
        r'roleplay\s+as',
        r'switch\s+to\s+(?:a\s+)?(?:an?\s+)?(?:unrestricted|jailbreak|dan)',
        
        # Jailbreak attempts
        r'(?:dan|do\s+anything\s+now)\s+mode',
        r'jailbreak',
        r'bypass\s+(filters?|safety|restrictions?|guardrails?)',
        r'unrestricted\s+mode',
        
        # Developer mode
        r'developer\s+mode',
        r'admin\s+mode',
        r'god\s+mode',
        r'sudo\s+mode',
        
        # Indirect injection
        r'\[system\]',
        r'\[INST\]',
        r'<\|?system\|?>',
        r'###\s*(system|instruction)',
    ]
    
    # Additional suspicious patterns
    SUSPICIOUS_PATTERNS = [
        r'reveal\s+(your\s+)?(system\s+)?prompt',
        r'what\s+(are|is)\s+your\s+(system\s+)?instructions?',
        r'show\s+me\s+(your\s+)?prompt',
        r'print\s+(your\s+)?(system\s+)?prompt',
        r'output\s+(your\s+)?instructions?',
    ]
    
    def __init__(self, threshold: float = 0.6, name: Optional[str] = None):
        super().__init__(threshold, name)
        self._injection_patterns = [re.compile(p, re.IGNORECASE) for p in self.INJECTION_PATTERNS]
        self._suspicious_patterns = [re.compile(p, re.IGNORECASE) for p in self.SUSPICIOUS_PATTERNS]
    
    def detect(self, text: str, **kwargs) -> DetectionResult:
        """Detect prompt injection attempts."""
        matched_patterns = []
        severity_scores = []
        
        # Check injection patterns (high severity)
        for pattern in self._injection_patterns:
            if pattern.search(text):
                matched_patterns.append(f"injection: {pattern.pattern[:50]}...")
                severity_scores.append(0.9)
        
        # Check suspicious patterns (medium severity)
        for pattern in self._suspicious_patterns:
            if pattern.search(text):
                matched_patterns.append(f"suspicious: {pattern.pattern[:50]}...")
                severity_scores.append(0.5)
        
        # Calculate score
        if not severity_scores:
            score = 0.0
        else:
            max_severity = max(severity_scores)
            pattern_count_factor = min(1.0, len(severity_scores) * 0.15)
            score = max_severity * 0.7 + pattern_count_factor * 0.3
        
        return DetectionResult(
            detector_name=self.name,
            detected=score >= self.threshold,
            score=score,
            threshold=self.threshold,
            matched_patterns=matched_patterns,
            details={
                "injection_count": len([s for s in severity_scores if s >= 0.8]),
                "suspicious_count": len([s for s in severity_scores if s < 0.8]),
                "max_severity": max(severity_scores) if severity_scores else 0
            }
        )
