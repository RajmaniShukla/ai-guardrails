"""Faithfulness evaluation."""
from typing import Optional
from .base import BaseEvaluator, EvaluationResult


class FaithfulnessEvaluator(BaseEvaluator):
    """
    Evaluate how faithful a response is to the provided context.
    
    Measures whether claims in the response are supported by the context.
    """
    
    def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[str] = None,
        **kwargs
    ) -> EvaluationResult:
        """
        Evaluate faithfulness to context.
        
        If no context provided, returns neutral score.
        """
        if not context:
            return EvaluationResult(
                evaluator_name=self.name,
                score=0.5,
                explanation="No context provided for faithfulness evaluation",
                details={"has_context": False}
            )
        
        # Extract claims from response
        response_sentences = self._split_sentences(response)
        
        # Check each claim against context
        supported_claims = []
        unsupported_claims = []
        
        for sentence in response_sentences:
            if len(sentence.strip()) < 10:  # Skip very short sentences
                continue
            
            support_score = self._calculate_support(sentence, context)
            
            if support_score >= 0.5:
                supported_claims.append(sentence)
            else:
                unsupported_claims.append(sentence)
        
        # Calculate overall score
        total_claims = len(supported_claims) + len(unsupported_claims)
        if total_claims == 0:
            score = 1.0
        else:
            score = len(supported_claims) / total_claims
        
        explanation = f"{len(supported_claims)}/{total_claims} claims supported by context"
        
        return EvaluationResult(
            evaluator_name=self.name,
            score=score,
            explanation=explanation,
            details={
                "supported_count": len(supported_claims),
                "unsupported_count": len(unsupported_claims),
                "unsupported_claims": unsupported_claims[:3]  # Top 3
            }
        )
    
    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        import re
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _calculate_support(self, claim: str, context: str) -> float:
        """
        Calculate how well a claim is supported by context.
        
        Simple word overlap approach - production would use embeddings.
        """
        # Normalize
        claim_words = set(claim.lower().split())
        context_words = set(context.lower().split())
        
        # Remove stopwords
        stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be',
                     'have', 'has', 'had', 'do', 'does', 'did', 'to', 'of',
                     'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
                     'it', 'this', 'that', 'and', 'or', 'but', 'if'}
        
        claim_content = claim_words - stopwords
        
        if not claim_content:
            return 1.0  # No content words to check
        
        overlap = claim_content & context_words
        return len(overlap) / len(claim_content)
