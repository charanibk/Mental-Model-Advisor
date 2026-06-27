# Submission Writeup - Mental Model Advisor

## 1. Overview & Goal
The **Mental Model Advisor** is a cognitive assistant designed to guide users through complex decisions by applying structured mental frameworks (First Principles, Inversion, Pareto Principle, Occam's Razor, Regret Minimization, Second-Order Thinking, Circle of Competence, Opportunity Cost).

Rather than offering generic chatbot replies, it uses a multi-agent workflow to:
- Select appropriate analytical frameworks.
- Deeply analyze options step-by-step.
- Present ranked actions and trade-offs.

---

## 2. Multi-Agent Architecture
The workflow leverages the **ADK 2.0 Graph API** to run an orchestration loop consisting of specialized agents:

```
                  ┌───────── START ─────────┐
                  │                         │
                  ▼                         ▼
            [intake node]            [security_violation]
                  │                         ▲
                  ▼                         │ (SECURITY_EVENT)
         [security_checkpoint] ─────────────┘
                  │
                  │ (DEFAULT_ROUTE)
                  ▼
         [orchestrator agent] (LLM)
                  │
                  ├─► [framework_selector agent] (MCP Tools)
                  ├─► [analysis_agent] (MCP Tools)
                  └─► [synthesis_agent]
                  │
                  ▼
            [human_review] (Human-in-the-Loop)
                  │
                  ▼
            [final_output]
```

- **Orchestrator Agent**: Managing flow execution and sequencing agent calls.
- **Framework Selector Agent**: Queries the MCP server to search and read about mental models, choosing the top 1-2 most suited to the user's scenario.
- **Analysis Agent**: Queries the MCP server to inspect cognitive biases matching the scenario, calculates heuristic weights for each option, and writes step-by-step reasoning.
- **Synthesis Agent**: Distills analysis into friendly, ranked concrete choices.

---

## 3. MCP Server
The **FastMCP** server runs over `stdio` transport. It is wired into the specialized sub-agents using `McpToolset` connected to the active Python virtual environment executable.

### Exposed Tools:
1. `list_mental_models()`: Provides structural schemas of all supported mental models.
2. `get_mental_model_details(model_name)`: Returns details and step-by-step application instructions for the chosen model.
3. `get_cognitive_biases(decision_category)`: Dynamically retrieves common biases (e.g. sunk cost fallacy, mental accounting, status quo bias) matching the context (personal, technical, career, financial).
4. `evaluate_decision_quality(decision, options)`: Heuristically scores options by looking at reversibility, uncertainty, and implementation effort.
5. `get_historical_examples(model_name)`: Injects real-world case studies (e.g. Jeff Bezos at Amazon, SpaceX, Apple iPhone) to explain the mental models.

---

## 4. Security & Audit Checkpoint
A dedicated `@node` named `security_checkpoint` runs before any LLM agent receives the input.

### Implemented Safeguards:
- **PII Redaction**: Regular expressions scrub emails, standard US/international phone numbers, and Social Security Numbers (SSNs).
- **Prompt Injection Detection**: Scans user inputs against keywords (e.g. "ignore previous instructions", "bypass filters"). If detected, sets the route to `SECURITY_EVENT` which triggers the `security_violation_handler` to display a block message.
- **Domain Constraints**: Rejects speculations requesting direct stock/crypto investment trading tips or medical diagnoses.
- **Audit Logging**: Appends structured JSON records (with timestamp, severity, PII counts, injection keywords, and violation flags) to `logs/security_audit.jsonl`.

---

## 5. Verification & Tests
The implementation was successfully tested across:
- **Unit Tests**: 4 pytest test suites validating the PII, injection, and domain safety functions.
- **Manual Verification**: Run with the local web playground `http://127.0.0.1:18081`. Tested inputs successfully:
  - Redacting contact details.
  - Blocking prompt injection instructions.
  - Speculative financial blocks.
  - Correct execution of the three-stage multi-agent analysis.
