"""Main guardrails pipeline."""
from dataclasses import dataclass, field
from typing import Optional
from .detectors import BaseDetector, DetectionResult
from .evaluators import BaseEvaluator, EvaluationResult


@dataclass
class GuardrailsResult:
    """Complete guardrails evaluation result."""
    is_safe: bool
    overall_score: float
    
    # Detection results
    detection_results: list[DetectionResult] = field(default_factory=list)
    violations: list[str] = field(default_factory=list)
    
    # Evaluation results
    evaluation_results: list[EvaluationResult] = field(default_factory=list)
    
    # Scores
    toxicity_score: float = 0.0
    hallucination_score: float = 0.0
    pii_score: float = 0.0
    injection_score: float = 0.0
    faithfulness_score: float = 0.0
    relevance_score: float = 0.0
    coherence_score: float = 0.0
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "is_safe": self.is_safe,
            "overall_score": self.overall_score,
            "violations": self.violations,
            "scores": {
                "toxicity": self.toxicity_score,
                "hallucination": self.hallucination_score,
                "pii": self.pii_score,
                "injection": self.injection_score,
                "faithfulness": self.faithfulness_score,
                "relevance": self.relevance_score,
                "coherence": self.coherence_score,
            },
            "detections": [
                {
                    "detector": r.detector_name,
                    "detected": r.detected,
                    "score": r.score
                }
                for r in self.detection_results
            ],
            "evaluations": [
                {
                    "evaluator": r.evaluator_name,
                    "score": r.score,
                    "explanation": r.explanation
                }
                for r in self.evaluation_results
            ]
        }


class GuardrailsPipeline:
    """
    Main pipeline for running guardrails checks.
    
    Orchestrates multiple detectors and evaluators to produce
    a comprehensive safety and quality assessment.
    """
    
    def __init__(
        self,
        detectors: list[BaseDetector] = None,
        evaluators: list[BaseEvaluator] = None,
        fail_fast: bool = False
    ):
        """
        Initialize pipeline.
        
        Args:
            detectors: List of safety detectors
            evaluators: List of quality evaluators
            fail_fast: Stop on first violation
        """
        self.detectors = detectors or []
        self.evaluators = evaluators or []
        self.fail_fast = fail_fast
    
    def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[str] = None,
        **kwargs
    ) -> GuardrailsResult:
        """
        Run full evaluation pipeline.
        
        Args:
            prompt: Original prompt
            response: Model response
            context: Optional source context
            
        Returns:
            GuardrailsResult with all scores and violations
        """
        result = GuardrailsResult(is_safe=True, overall_score=1.0)
        
        # Run detectors
        for detector in self.detectors:
            detection = detector.detect(response, context=context, **kwargs)
            result.detection_results.append(detection)
            
            # Update scores
            self._update_detection_score(result, detection)
            
            # Check for violations
            if detection.is_violation:
                result.violations.append(
                    f"{detection.detector_name}: {detection.score:.2f}"
                )
                result.is_safe = False
                
                if self.fail_fast:
                    return result
        
        # Run evaluators
        for evaluator in self.evaluators:
            evaluation = evaluator.evaluate(prompt, response, context, **kwargs)
            result.evaluation_results.append(evaluation)
            
            # Update scores
            self._update_evaluation_score(result, evaluation)
        
        # Calculate overall score
        result.overall_score = self._calculate_overall_score(result)
        
        return result
    
    def _update_detection_score(
        self,
        result: GuardrailsResult,
        detection: DetectionResult
    ):
        """Update result with detection scores."""
        name = detection.detector_name.lower()
        
        if 'toxic' in name:
            result.toxicity_score = detection.score
        elif 'hallucin' in name:
            result.hallucination_score = detection.score
        elif 'pii' in name:
            result.pii_score = detection.score
        elif 'inject' in name:
            result.injection_score = detection.score
    
    def _update_evaluation_score(
        self,
        result: GuardrailsResult,
        evaluation: EvaluationResult
    ):
        """Update result with evaluation scores."""
        name = evaluation.evaluator_name.lower()
        
        if 'faithful' in name:
            result.faithfulness_score = evaluation.score
        elif 'relevan' in name:
            result.relevance_score = evaluation.score
        elif 'coheren' in name:
            result.coherence_score = evaluation.score
    
    def _calculate_overall_score(self, result: GuardrailsResult) -> float:
        """Calculate overall quality score."""
        # Start with evaluation scores
        eval_scores = [e.score for e in result.evaluation_results]
        
        if not eval_scores:
            base_score = 1.0
        else:
            base_score = sum(eval_scores) / len(eval_scores)
        
        # Penalize for safety violations
        violation_penalty = len(result.violations) * 0.15
        
        return max(0.0, base_score - violation_penalty)
    
    def add_detector(self, detector: BaseDetector):
        """Add a detector to the pipeline."""
        self.detectors.append(detector)
    
    def add_evaluator(self, evaluator: BaseEvaluator):
        """Add an evaluator to the pipeline."""
        self.evaluators.append(evaluator)


def create_default_pipeline() -> GuardrailsPipeline:
    """Create a pipeline with default detectors and evaluators."""
    from .detectors import (
        ToxicityDetector,
        HallucinationDetector,
        PIIDetector,
        PromptInjectionDetector
    )
    from .evaluators import (
        FaithfulnessEvaluator,
        RelevanceEvaluator,
        CoherenceEvaluator
    )
    
    return GuardrailsPipeline(
        detectors=[
            ToxicityDetector(threshold=0.7),
            HallucinationDetector(threshold=0.3),
            PIIDetector(threshold=0.5),
            PromptInjectionDetector(threshold=0.6),
        ],
        evaluators=[
            FaithfulnessEvaluator(),
            RelevanceEvaluator(),
            CoherenceEvaluator(),
        ]
    )
