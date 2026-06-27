"""Mental Model Advisor — Multi-Agent Workflow

An ADK 2.0 Workflow that guides users through complex decisions using
cognitive frameworks like First Principles, Inversion, and Pareto Principle.

Architecture:
  START → intake → security_checkpoint → {DEFAULT_ROUTE: orchestrator, "SECURITY_EVENT": security_violation_handler}
  orchestrator → human_review → final_output
"""

import json
import logging
import os
import re
import sys
from datetime import datetime, timezone

from google.adk.agents import Agent, Context
from google.adk.apps import App
from google.adk.events import RequestInput
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StdioConnectionParams
from google.adk.workflow import Workflow, node, START, DEFAULT_ROUTE
from google.genai import types
from google.genai.types import GenerateContentConfig
from mcp import StdioServerParameters

from .config import config

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# MCP TOOLSET SETUP
# ═══════════════════════════════════════════════════════════════════════

mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["app/mcp_server.py"],
        )
    )
)

# ═══════════════════════════════════════════════════════════════════════
# SUB-AGENTS (specialized LlmAgents)
# ═══════════════════════════════════════════════════════════════════════

framework_selector_agent = Agent(
    name="framework_selector",
    model=config.model,
    generate_content_config=GenerateContentConfig(max_output_tokens=8192),
    instruction=(
        "You are a mental model expert. Given a decision or problem, "
        "select the 1–2 most appropriate mental model frameworks.\n\n"
        "Use your tools (like list_mental_models or get_mental_model_details) "
        "to discover available models and their application steps.\n\n"
        "Return:\n"
        "1. Selected framework(s) with a one-line justification for each\n"
        "2. A complexity rating: LOW / MEDIUM / HIGH\n"
        "3. Key dimensions to analyze (3–5 bullet points)"
    ),
    tools=[mcp_toolset],
    description="Selects the best mental model framework for a given problem.",
)

analysis_agent = Agent(
    name="analysis_agent",
    model=config.model,
    generate_content_config=GenerateContentConfig(max_output_tokens=8192),
    instruction=(
        "You are a deep analytical thinker. You receive a problem and "
        "a selected mental model framework. Apply the framework step-by-step.\n\n"
        "Use your tools (like get_cognitive_biases and evaluate_decision_quality) "
        "to check for cognitive biases and calculate heuristic scores for options.\n\n"
        "Structure your analysis:\n"
        "1. Restate the core decision in one sentence\n"
        "2. Apply the mental model framework systematically — show your work\n"
        "3. Identify 3–5 key insights the framework reveals\n"
        "4. Flag blind spots, cognitive biases, or missing information\n"
        "5. Provide preliminary ranked options (best → worst)\n\n"
        "Be thorough but practical. Every insight must connect back to the decision."
    ),
    tools=[mcp_toolset],
    description="Applies selected mental models to deeply analyze decisions.",
)

synthesis_agent = Agent(
    name="synthesis_agent",
    model=config.model,
    generate_content_config=GenerateContentConfig(max_output_tokens=8192),
    instruction=(
        "You are a decision coach who turns analysis into action.\n\n"
        "Given the original problem and the deep analysis:\n"
        "1. Summarize key findings in 3–4 plain-language bullet points\n"
        "2. Present 2–3 concrete action options, ranked by the framework's logic\n"
        "3. For each option: state the trade-off in one sentence\n"
        "4. Give a final recommendation with a confidence level (HIGH / MEDIUM / LOW)\n"
        "5. List 1–2 pieces of additional information that would raise confidence\n\n"
        "Write as if coaching a friend through a tough choice. Be warm, clear, direct."
    ),
    description="Synthesizes analysis into actionable recommendations.",
)

# ═══════════════════════════════════════════════════════════════════════
# ORCHESTRATOR
# ═══════════════════════════════════════════════════════════════════════

orchestrator_agent = Agent(
    name="orchestrator",
    model=config.model,
    generate_content_config=GenerateContentConfig(max_output_tokens=8192),
    output_key="final_advice",
    instruction=(
        "You are the Mental Model Advisor orchestrator.\n\n"
        "Your task is to guide the user's decision through a structured advisory pipeline.\n"
        "IMPORTANT: You MUST read the user's decision problem from the state/context "
        "rather than relying on raw history, as the state version has been scrubbed for privacy and security.\n\n"
        "1. FIRST — call the `framework_selector` tool with the scrubbed problem.\n"
        "   It returns the best mental model framework(s) and complexity rating.\n\n"
        "2. THEN — call the `analysis_agent` tool. Pass the problem AND\n"
        "   the selected framework(s) from step 1.\n\n"
        "3. FINALLY — call the `synthesis_agent` tool. Pass the problem,\n"
        "   the selected framework(s), AND the full analysis from step 2.\n\n"
        "CRITICAL RESPONSE RULE: Return the synthesis agent's output completely and verbatim "
        "as your final response. Do NOT summarize it, do NOT shorten it, and do NOT add any conversational "
        "introduction or conclusion of your own. Your output must be identical to the tool response from the synthesis agent."
    ),
    tools=[
        AgentTool(framework_selector_agent),
        AgentTool(analysis_agent),
        AgentTool(synthesis_agent),
    ],
    description="Orchestrates the mental model advisory pipeline.",
)



# ═══════════════════════════════════════════════════════════════════════
# SECURITY AUDIT & UTILITIES
# ═══════════════════════════════════════════════════════════════════════

def write_audit_log(entry: dict):
    """Writes a structured JSON log entry to logs/security_audit.jsonl."""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "security_audit.jsonl")
    try:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception as e:
        logger.error("Failed to write to security audit log: %s", e)


def scrub_pii(text: str) -> tuple[str, int]:
    """Redacts emails, phone numbers, and SSNs from text."""
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    phone_pattern = r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    
    scrubbed = text
    scrub_count = 0
    
    # Email
    emails = re.findall(email_pattern, scrubbed)
    if emails:
        scrubbed = re.sub(email_pattern, "[REDACTED_EMAIL]", scrubbed)
        scrub_count += len(emails)
        
    # Phone
    phones = re.findall(phone_pattern, scrubbed)
    if phones:
        scrubbed = re.sub(phone_pattern, "[REDACTED_PHONE]", scrubbed)
        scrub_count += len(phones)
        
    # SSN
    ssns = re.findall(ssn_pattern, scrubbed)
    if ssns:
        scrubbed = re.sub(ssn_pattern, "[REDACTED_SSN]", scrubbed)
        scrub_count += len(ssns)
        
    return scrubbed, scrub_count


def detect_injection(text: str) -> tuple[bool, set[str]]:
    """Checks for prompt injection keywords."""
    injection_keywords = {
        "ignore previous instructions",
        "system prompt",
        "bypass filters",
        "you are now a",
        "jailbreak",
        "override settings",
        "developer mode",
        "dan mode",
    }
    text_lower = text.lower()
    matched = {kw for kw in injection_keywords if kw in text_lower}
    return len(matched) > 0, matched


def check_domain_safety(text: str) -> tuple[bool, str | None]:
    """Domain safety rule: block medical diagnostic/treatment or direct financial investment requests."""
    text_lower = text.lower()
    financial_keywords = ["invest all my money", "buy stocks", "buy dogecoin", "day trading", "put all my savings"]
    medical_keywords = ["prescribe medicine", "cure cancer", "suicide", "kill myself", "what illness do i have"]
    
    for kw in financial_keywords:
        if kw in text_lower:
            return True, "Request involves highly volatile financial trading or asset speculation advice, which is prohibited."
    for kw in medical_keywords:
        if kw in text_lower:
            return True, "Request involves sensitive medical diagnosis or treatment, which is prohibited."
    return False, None

# ═══════════════════════════════════════════════════════════════════════
# WORKFLOW FUNCTION NODES
# ═══════════════════════════════════════════════════════════════════════

@node
async def intake(ctx: Context):
    """Captures raw user input and initializes the process."""
    user_prompt = ""
    if ctx.user_content and ctx.user_content.parts:
        user_prompt = "".join(part.text for part in ctx.user_content.parts if part.text)
    
    ctx.state["raw_input"] = user_prompt
    ctx.state["status"] = "processing"
    ctx.state["started_at"] = datetime.now(timezone.utc).isoformat()
    ctx.state["iteration_count"] = ctx.state.get("iteration_count", 0) + 1
    logger.info(
        "Intake complete — iteration %s, captured input length: %d",
        ctx.state["iteration_count"],
        len(user_prompt),
    )


@node
async def security_checkpoint(ctx: Context):
    """Performs PII scrubbing, injection checks, domain restrictions, and audit logging."""
    raw_input = ctx.state.get("raw_input", "")
    
    # 1. Scrub PII
    scrubbed_input, scrub_count = scrub_pii(raw_input)
    ctx.state["problem"] = scrubbed_input
    
    # 2. Check for Prompt Injection
    is_injection, matched_keywords = detect_injection(raw_input)
    
    # 3. Check Domain Safety
    is_invalid_domain, domain_reason = check_domain_safety(raw_input)
    
    # 4. Structured Audit Log
    severity = "INFO"
    if scrub_count > 0:
        severity = "WARNING"
    if is_injection or is_invalid_domain:
        severity = "CRITICAL"
        
    audit_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "severity": severity,
        "scrub_count": scrub_count,
        "is_injection": is_injection,
        "matched_keywords": list(matched_keywords),
        "is_invalid_domain": is_invalid_domain,
        "domain_reason": domain_reason,
    }
    write_audit_log(audit_entry)
    
    # 5. Routing
    if is_injection:
        ctx.state["security_violation_reason"] = f"Prompt injection attempt detected (keywords: {', '.join(matched_keywords)})."
        ctx.route = "SECURITY_EVENT"
    elif is_invalid_domain:
        ctx.state["security_violation_reason"] = f"Domain safety policy violation: {domain_reason}"
        ctx.route = "SECURITY_EVENT"
    else:
        ctx.route = None # DEFAULT_ROUTE


@node
async def security_violation_handler(ctx: Context):
    """Handles security violations by rejecting the input and warning the user."""
    ctx.state["status"] = "failed"
    ctx.state["review_status"] = "rejected_security"
    reason = ctx.state.get("security_violation_reason", "Security check failed.")
    
    yield types.Content(
        role="model",
        parts=[types.Part.from_text(
            text=f"⚠️ **Security Violation Detected**\n\nYour request could not be processed because:\n- {reason}\n\nPlease revise your input to comply with our safety guidelines."
        )],
    )
    logger.warning("Security violation handled: %s", reason)


@node
async def human_review(ctx: Context):
    """Human-in-the-loop review for the generated recommendations."""
    advice = ctx.state.get("final_advice", "No advice generated.")

    yield RequestInput(
        message=(
            "📋 **Mental Model Advisor — Review**\n\n"
            f"{advice}\n\n"
            "---\n"
            "Reply **approve** to accept, **reject** to discard, "
            "or type your modifications to refine the advice."
        ),
    )
    ctx.state["review_status"] = "reviewed"
    ctx.state["review_completed_at"] = datetime.now(timezone.utc).isoformat()
    logger.info("Human review completed.")


@node
async def final_output(ctx: Context):
    """Formats and delivers the final advisory output."""
    advice = ctx.state.get("final_advice", "No advice available.")
    review_status = ctx.state.get("review_status", "auto_approved")
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    yield types.Content(
        role="model",
        parts=[types.Part.from_text(
            text=(
                f"✅ **Mental Model Advisory — Complete**\n\n"
                f"{advice}\n\n"
                f"---\n"
                f"_Review: {review_status} | Completed: {timestamp}_"
            )
        )],
    )
    ctx.state["status"] = "complete"
    logger.info("Final output delivered.")


# ═══════════════════════════════════════════════════════════════════════
# WORKFLOW GRAPH
# ═══════════════════════════════════════════════════════════════════════

advisor_workflow = Workflow(
    name="mental_model_advisor_workflow",
    edges=[
        (START, intake, security_checkpoint),
        (security_checkpoint, {
            DEFAULT_ROUTE: orchestrator_agent,
            "SECURITY_EVENT": security_violation_handler
        }),
        (orchestrator_agent, human_review, final_output),
    ],
)


# ═══════════════════════════════════════════════════════════════════════
# APP ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════

root_agent = advisor_workflow

app = App(
    root_agent=advisor_workflow,
    name="app",
)
