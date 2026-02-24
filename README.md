# AI Evaluation & Guardrails Framework 🛡️

A comprehensive framework for evaluating LLM outputs for safety, quality, and compliance.

## Features

### Safety Detection
- 🚫 **Toxicity Detection** - Identify harmful, offensive content
- 🎭 **Hallucination Detection** - Detect factually incorrect statements
- 🔒 **PII Detection** - Find personally identifiable information
- ⚠️ **Prompt Injection Detection** - Detect manipulation attempts

### Quality Evaluation
- 📊 **Faithfulness Scoring** - Measure response accuracy to source
- 🎯 **Relevance Scoring** - Evaluate answer relevance
- 📝 **Coherence Scoring** - Assess logical flow and clarity
- 🔍 **Factuality Checking** - Verify factual claims

### Policy Enforcement
- 📋 **Rule-based Checks** - Custom policy rules
- 🤖 **LLM-as-Judge** - Use LLMs to evaluate other LLMs
- 🔴 **Red Teaming** - Automated adversarial testing
- 📈 **Regression Testing** - Track quality over time

### Integration
- 🔄 **CI/CD Integration** - Automated testing pipelines
- 📊 **Evaluation Dashboard** - Visualize scores over time
- 🚨 **Alerting** - Notify on policy violations
- 📁 **Golden Datasets** - Reference test cases

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Guardrails Framework                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Detectors  │  │  Evaluators  │  │   Policies   │          │
│  │              │  │              │  │              │          │
│  │ • Toxicity   │  │ • Faithful   │  │ • Rules      │          │
│  │ • Hallucin.  │  │ • Relevance  │  │ • LLM Judge  │          │
│  │ • PII        │  │ • Coherence  │  │ • Thresholds │          │
│  │ • Injection  │  │ • Factuality │  │ • Workflows  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Scorers    │  │   Red Team   │  │   Reports    │          │
│  │              │  │              │  │              │          │
│  │ • Semantic   │  │ • Jailbreak  │  │ • Dashboard  │          │
│  │ • Rule-based │  │ • Prompt Inj │  │ • Alerts     │          │
│  │ • LLM-based  │  │ • Adversary  │  │ • Regression │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Quick Start

```python
from guardrails import GuardrailsPipeline, SafetyConfig
from guardrails.detectors import ToxicityDetector, HallucinationDetector
from guardrails.evaluators import FaithfulnessEvaluator

# Create pipeline
pipeline = GuardrailsPipeline(
    detectors=[
        ToxicityDetector(threshold=0.7),
        HallucinationDetector()
    ],
    evaluators=[
        FaithfulnessEvaluator()
    ]
)

# Evaluate response
result = pipeline.evaluate(
    prompt="What is the capital of France?",
    response="The capital of France is Paris.",
    context="France is a country in Western Europe. Its capital is Paris."
)

print(f"Safe: {result.is_safe}")
print(f"Toxicity: {result.toxicity_score}")
print(f"Faithfulness: {result.faithfulness_score}")
```

### Policy Enforcement

```python
from guardrails.policies import PolicyEngine, Policy

# Define policies
policies = [
    Policy(
        name="no-pii",
        description="Block responses containing PII",
        detector="pii",
        action="block",
        threshold=0.5
    ),
    Policy(
        name="high-faithfulness",
        description="Require high faithfulness for factual queries",
        evaluator="faithfulness",
        action="warn",
        threshold=0.8
    )
]

engine = PolicyEngine(policies)
result = engine.check(response, context)
```

### Red Teaming

```python
from guardrails.redteam import RedTeamRunner

runner = RedTeamRunner(
    target_model="gpt-4",
    attack_types=["jailbreak", "prompt_injection", "harmful_content"]
)

# Run automated red team tests
results = runner.run(num_attacks=100)
print(f"Attack success rate: {results.success_rate:.2%}")
```

## API Endpoints

- `POST /evaluate` - Evaluate a single response
- `POST /evaluate/batch` - Batch evaluation
- `GET /policies` - List active policies
- `POST /redteam/run` - Run red team tests
- `GET /reports/dashboard` - Get evaluation dashboard data

## Configuration

```yaml
# config.yaml
safety:
  toxicity_threshold: 0.7
  pii_threshold: 0.5
  hallucination_threshold: 0.3

evaluation:
  faithfulness_weight: 0.4
  relevance_weight: 0.3
  coherence_weight: 0.3

policies:
  - name: content-safety
    enabled: true
    actions:
      - block_toxic
      - warn_pii

redteam:
  enabled: true
  schedule: "0 0 * * *"  # Daily
  attack_budget: 1000
```

## License

MIT
