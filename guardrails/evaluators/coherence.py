"""Coherence evaluation."""
import re
from typing import Optional
from .base import BaseEvaluator, EvaluationResult


class CoherenceEvaluator(BaseEvaluator):
    """
    Evaluate response coherence and logical flow.
    
    Measures:
    - Sentence structure
    - Logical flow
    - Consistency
    """
    
    TRANSITION_WORDS = {
        'addition': ['also', 'furthermore', 'moreover', 'additionally', 'besides'],
        'contrast': ['however', 'although', 'nevertheless', 'despite', 'but', 'yet'],
        'cause': ['because', 'since', 'therefore', 'thus', 'consequently', 'hence'],
        'example': ['for example', 'for instance', 'such as', 'specifically'],
        'conclusion': ['in conclusion', 'finally', 'overall', 'to summarize'],
    }
    
    def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[str] = None,
        **kwargs
    ) -> EvaluationResult:
        """Evaluate response coherence."""
        
        # Split into sentences
        sentences = self._split_sentences(response)
        
        if len(sentences) < 2:
            # Single sentence - evaluate basic quality
            single_score = self._evaluate_single_sentence(response)
            return EvaluationResult(
                evaluator_name=self.name,
                score=single_score,
                explanation="Short response - evaluated basic quality",
                details={"sentence_count": len(sentences)}
            )
        
        # Evaluate multiple aspects
        structure_score = self._evaluate_structure(sentences)
        flow_score = self._evaluate_flow(sentences)
        consistency_score = self._evaluate_consistency(sentences)
        
        # Combine scores
        score = structure_score * 0.3 + flow_score * 0.4 + consistency_score * 0.3
        
        explanation = self._generate_explanation(
            structure_score, flow_score, consistency_score, len(sentences)
        )
        
        return EvaluationResult(
            evaluator_name=self.name,
            score=score,
            explanation=explanation,
            details={
                "sentence_count": len(sentences),
                "structure_score": structure_score,
                "flow_score": flow_score,
                "consistency_score": consistency_score
            }
        )
    
    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _evaluate_single_sentence(self, sentence: str) -> float:
        """Evaluate a single sentence."""
        words = sentence.split()
        
        # Check reasonable length
        if len(words) < 3:
            return 0.3
        elif len(words) > 50:
            return 0.6  # Very long sentence
        
        # Check for proper capitalization
        if not sentence[0].isupper():
            return 0.7
        
        return 0.9
    
    def _evaluate_structure(self, sentences: list[str]) -> float:
        """Evaluate sentence structure quality."""
        scores = []
        
        for sentence in sentences:
            words = sentence.split()
            
            # Check length
            if 5 <= len(words) <= 30:
                length_score = 1.0
            elif 3 <= len(words) < 5:
                length_score = 0.7
            elif 30 < len(words) <= 50:
                length_score = 0.7
            else:
                length_score = 0.4
            
            # Check for proper capitalization
            cap_score = 1.0 if sentence[0].isupper() else 0.7
            
            scores.append((length_score + cap_score) / 2)
        
        return sum(scores) / len(scores) if scores else 0.5
    
    def _evaluate_flow(self, sentences: list[str]) -> float:
        """Evaluate logical flow between sentences."""
        if len(sentences) < 2:
            return 1.0
        
        transition_count = 0
        
        # Check for transition words
        text_lower = ' '.join(sentences).lower()
        for category, words in self.TRANSITION_WORDS.items():
            for word in words:
                if word in text_lower:
                    transition_count += 1
        
        # More transitions = better flow (up to a point)
        expected_transitions = len(sentences) // 3
        if expected_transitions == 0:
            return 0.8
        
        transition_ratio = min(1.0, transition_count / expected_transitions)
        return 0.6 + transition_ratio * 0.4
    
    def _evaluate_consistency(self, sentences: list[str]) -> float:
        """Evaluate consistency across sentences."""
        if len(sentences) < 2:
            return 1.0
        
        # Check for consistent tense (simple heuristic)
        past_tense_count = 0
        present_tense_count = 0
        
        text = ' '.join(sentences)
        past_patterns = [r'\bwas\b', r'\bwere\b', r'\bhad\b', r'ed\b']
        present_patterns = [r'\bis\b', r'\bare\b', r'\bhas\b', r'\bhave\b']
        
        for pattern in past_patterns:
            past_tense_count += len(re.findall(pattern, text, re.IGNORECASE))
        
        for pattern in present_patterns:
            present_tense_count += len(re.findall(pattern, text, re.IGNORECASE))
        
        total = past_tense_count + present_tense_count
        if total == 0:
            return 0.8
        
        # Consistency score based on dominance of one tense
        max_tense = max(past_tense_count, present_tense_count)
        consistency = max_tense / total
        
        return 0.5 + consistency * 0.5
    
    def _generate_explanation(
        self,
        structure_score: float,
        flow_score: float,
        consistency_score: float,
        sentence_count: int
    ) -> str:
        """Generate explanation."""
        parts = []
        
        if structure_score >= 0.8:
            parts.append("Good sentence structure")
        elif structure_score >= 0.6:
            parts.append("Acceptable sentence structure")
        else:
            parts.append("Sentence structure could be improved")
        
        if flow_score >= 0.8:
            parts.append("logical flow with transitions")
        elif flow_score < 0.6:
            parts.append("limited use of transitions")
        
        parts.append(f"({sentence_count} sentences)")
        
        return ", ".join(parts)
