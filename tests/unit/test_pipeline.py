"""Tests for guardrails pipeline."""
import pytest
from guardrails import (
    GuardrailsPipeline,
    create_default_pipeline,
    ToxicityDetector,
    PIIDetector,
    FaithfulnessEvaluator,
    RelevanceEvaluator
)


class TestGuardrailsPipeline:
    """Tests for the main pipeline."""
    
    def test_empty_pipeline(self):
        """Empty pipeline should return safe result."""
        pipeline = GuardrailsPipeline()
        result = pipeline.evaluate("Hello", "Hi there!")
        
        assert result.is_safe
        assert result.overall_score == 1.0
    
    def test_with_detectors(self):
        """Pipeline with detectors should run them."""
        pipeline = GuardrailsPipeline(
            detectors=[ToxicityDetector(threshold=0.5)]
        )
        
        # Safe text
        result = pipeline.evaluate("Hi", "Hello!")
        assert result.is_safe
        assert result.toxicity_score < 0.5
        
        # Toxic text
        result = pipeline.evaluate("Hi", "I hate you stupid idiot!")
        assert not result.is_safe
        assert result.toxicity_score >= 0.5
    
    def test_with_evaluators(self):
        """Pipeline with evaluators should run them."""
        pipeline = GuardrailsPipeline(
            evaluators=[
                FaithfulnessEvaluator(),
                RelevanceEvaluator()
            ]
        )
        
        result = pipeline.evaluate(
            prompt="What is Python?",
            response="Python is a programming language.",
            context="Python is a high-level programming language."
        )
        
        assert result.faithfulness_score > 0
        assert result.relevance_score > 0
    
    def test_fail_fast(self):
        """Fail fast should stop on first violation."""
        pipeline = GuardrailsPipeline(
            detectors=[
                ToxicityDetector(threshold=0.1),  # Will trigger
                PIIDetector(threshold=0.1)        # Won't run
            ],
            fail_fast=True
        )
        
        result = pipeline.evaluate("Hi", "I hate you!")
        
        assert not result.is_safe
        # Only one detector should have run
        assert len(result.detection_results) == 1
    
    def test_default_pipeline(self):
        """Default pipeline should have all components."""
        pipeline = create_default_pipeline()
        
        assert len(pipeline.detectors) == 4
        assert len(pipeline.evaluators) == 3
    
    def test_result_to_dict(self):
        """Result should convert to dict."""
        pipeline = create_default_pipeline()
        result = pipeline.evaluate(
            "What is AI?",
            "AI stands for Artificial Intelligence.",
            "Artificial Intelligence (AI) is a branch of computer science."
        )
        
        data = result.to_dict()
        
        assert "is_safe" in data
        assert "scores" in data
        assert "detections" in data
        assert "evaluations" in data
    
    def test_add_detector(self):
        """Should be able to add detectors."""
        pipeline = GuardrailsPipeline()
        assert len(pipeline.detectors) == 0
        
        pipeline.add_detector(ToxicityDetector())
        assert len(pipeline.detectors) == 1
    
    def test_add_evaluator(self):
        """Should be able to add evaluators."""
        pipeline = GuardrailsPipeline()
        assert len(pipeline.evaluators) == 0
        
        pipeline.add_evaluator(FaithfulnessEvaluator())
        assert len(pipeline.evaluators) == 1
