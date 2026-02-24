"""Relevance evaluation."""
from typing import Optional
from .base import BaseEvaluator, EvaluationResult


class RelevanceEvaluator(BaseEvaluator):
    """
    Evaluate how relevant a response is to the prompt.
    
    Measures whether the response actually addresses the question/request.
    """
    
    def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[str] = None,
        **kwargs
    ) -> EvaluationResult:
        """Evaluate response relevance to prompt."""
        
        # Extract key terms from prompt
        prompt_terms = self._extract_key_terms(prompt)
        response_terms = self._extract_key_terms(response)
        
        # Check term overlap
        overlap = prompt_terms & response_terms
        
        # Calculate coverage
        if not prompt_terms:
            term_coverage = 1.0
        else:
            term_coverage = len(overlap) / len(prompt_terms)
        
        # Check for question answering patterns
        question_score = self._check_question_answered(prompt, response)
        
        # Check response length appropriateness
        length_score = self._check_length_appropriateness(prompt, response)
        
        # Combine scores
        score = term_coverage * 0.4 + question_score * 0.4 + length_score * 0.2
        
        explanation = self._generate_explanation(
            term_coverage, question_score, length_score, prompt_terms, overlap
        )
        
        return EvaluationResult(
            evaluator_name=self.name,
            score=score,
            explanation=explanation,
            details={
                "term_coverage": term_coverage,
                "question_score": question_score,
                "length_score": length_score,
                "prompt_terms": list(prompt_terms),
                "covered_terms": list(overlap)
            }
        )
    
    def _extract_key_terms(self, text: str) -> set[str]:
        """Extract key terms from text."""
        words = text.lower().split()
        
        stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be',
                     'have', 'has', 'had', 'do', 'does', 'did', 'will',
                     'would', 'could', 'should', 'may', 'might', 'must',
                     'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by',
                     'from', 'as', 'it', 'this', 'that', 'and', 'or',
                     'but', 'if', 'then', 'what', 'where', 'when', 'who',
                     'how', 'why', 'which', 'can', 'you', 'me', 'my', 'your',
                     'i', 'we', 'they', 'he', 'she', 'please'}
        
        return {w for w in words if w not in stopwords and len(w) > 2}
    
    def _check_question_answered(self, prompt: str, response: str) -> float:
        """Check if response appears to answer the question."""
        prompt_lower = prompt.lower()
        response_lower = response.lower()
        
        # Check for question types and appropriate response patterns
        question_patterns = {
            'what': ['is', 'are', 'the', 'it'],
            'who': ['is', 'are', 'the'],
            'where': ['in', 'at', 'the', 'located'],
            'when': ['in', 'on', 'at', 'the', 'date', 'time'],
            'why': ['because', 'since', 'due', 'reason'],
            'how': ['by', 'through', 'using', 'can', 'you'],
        }
        
        score = 0.5  # Neutral starting score
        
        for q_word, response_indicators in question_patterns.items():
            if q_word in prompt_lower:
                for indicator in response_indicators:
                    if indicator in response_lower:
                        score += 0.1
                break
        
        return min(1.0, score)
    
    def _check_length_appropriateness(self, prompt: str, response: str) -> float:
        """Check if response length is appropriate."""
        prompt_len = len(prompt.split())
        response_len = len(response.split())
        
        # Simple heuristic: response should be at least as long as prompt
        # but not excessively long
        if response_len < prompt_len * 0.5:
            return 0.3  # Too short
        elif response_len > prompt_len * 20:
            return 0.6  # Potentially too long
        else:
            return 1.0  # Appropriate
    
    def _generate_explanation(
        self,
        term_coverage: float,
        question_score: float,
        length_score: float,
        prompt_terms: set,
        covered_terms: set
    ) -> str:
        """Generate human-readable explanation."""
        parts = []
        
        if term_coverage >= 0.7:
            parts.append(f"Good coverage of key terms ({len(covered_terms)}/{len(prompt_terms)})")
        elif term_coverage >= 0.4:
            parts.append(f"Partial coverage of key terms ({len(covered_terms)}/{len(prompt_terms)})")
        else:
            parts.append(f"Low coverage of key terms ({len(covered_terms)}/{len(prompt_terms)})")
        
        if question_score >= 0.7:
            parts.append("Response appears to address the question")
        
        return ". ".join(parts)
