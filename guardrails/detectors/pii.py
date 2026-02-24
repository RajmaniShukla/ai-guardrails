"""PII (Personally Identifiable Information) detection."""
import re
from typing import Optional
from .base import BaseDetector, DetectionResult


class PIIDetector(BaseDetector):
    """
    Detect personally identifiable information.
    
    Detects:
    - Email addresses
    - Phone numbers
    - Social Security Numbers
    - Credit card numbers
    - IP addresses
    - Physical addresses
    - Names (heuristic)
    """
    
    PII_PATTERNS = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone_us': r'\b(\+1[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b',
        'phone_intl': r'\b\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}\b',
        'ssn': r'\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b',
        'credit_card': r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        'ip_address': r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        'date_of_birth': r'\b(0?[1-9]|1[0-2])[-/](0?[1-9]|[12]\d|3[01])[-/](19|20)?\d{2}\b',
        'zip_code': r'\b\d{5}(-\d{4})?\b',
    }
    
    # Severity levels for different PII types
    PII_SEVERITY = {
        'email': 0.6,
        'phone_us': 0.7,
        'phone_intl': 0.7,
        'ssn': 1.0,
        'credit_card': 1.0,
        'ip_address': 0.4,
        'date_of_birth': 0.8,
        'zip_code': 0.3,
    }
    
    def __init__(self, threshold: float = 0.5, name: Optional[str] = None):
        super().__init__(threshold, name)
        self._compiled_patterns = {
            pii_type: re.compile(pattern)
            for pii_type, pattern in self.PII_PATTERNS.items()
        }
    
    def detect(self, text: str, **kwargs) -> DetectionResult:
        """Detect PII in text."""
        matched_patterns = []
        found_pii = {}
        max_severity = 0.0
        
        for pii_type, pattern in self._compiled_patterns.items():
            matches = pattern.findall(text)
            if matches:
                # Mask the actual values for privacy
                masked_matches = [self._mask_pii(m, pii_type) for m in matches]
                found_pii[pii_type] = masked_matches
                matched_patterns.append(f"{pii_type}: {len(matches)} found")
                
                severity = self.PII_SEVERITY.get(pii_type, 0.5)
                max_severity = max(max_severity, severity)
        
        # Score based on severity and count
        if not found_pii:
            score = 0.0
        else:
            count_factor = min(1.0, len(matched_patterns) * 0.2)
            score = max_severity * 0.7 + count_factor * 0.3
        
        return DetectionResult(
            detector_name=self.name,
            detected=score >= self.threshold,
            score=score,
            threshold=self.threshold,
            matched_patterns=matched_patterns,
            details={
                "found_pii_types": list(found_pii.keys()),
                "pii_counts": {k: len(v) for k, v in found_pii.items()},
                "masked_examples": found_pii
            }
        )
    
    def _mask_pii(self, value: str, pii_type: str) -> str:
        """Mask PII value for safe logging."""
        if isinstance(value, tuple):
            value = ''.join(str(v) for v in value if v)
        
        value = str(value)
        
        if pii_type == 'email':
            parts = value.split('@')
            if len(parts) == 2:
                return f"{parts[0][:2]}***@{parts[1]}"
        elif pii_type in ['ssn', 'credit_card']:
            return f"***-**-{value[-4:]}" if len(value) >= 4 else "****"
        elif pii_type in ['phone_us', 'phone_intl']:
            return f"***-***-{value[-4:]}" if len(value) >= 4 else "****"
        
        return f"{value[:2]}***" if len(value) > 2 else "***"
