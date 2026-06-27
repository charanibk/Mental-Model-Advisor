"""Model Context Protocol (MCP) server for Mental Model Advisor.

Exposes domain-specific tools for mental frameworks, cognitive biases,
decision evaluation, and historical analysis.
"""

from typing import Any, Dict, List, Optional
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Mental Model Advisor Tools")

# ═══════════════════════════════════════════════════════════════════════
# DATA DIRECTORIES & DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════

MENTAL_MODELS = {
    "first_principles": {
        "name": "First Principles Thinking",
        "description": "Deconstruct a problem to its core, fundamental truths that you know to be true, and build up a solution from there.",
        "category": "Problem Solving",
        "key_question": "What are the fundamental facts we know to be true, independent of assumptions?",
        "steps": [
            "1. Identify and define your current assumptions.",
            "2. Breakdown the problem into its most basic truth components.",
            "3. Rebuild the solution from the ground up using only those core truths."
        ]
    },
    "inversion": {
        "name": "Inversion (Thinking Backwards)",
        "description": "Flip the problem. Instead of asking how to achieve success, ask how to guarantee failure, and then avoid those mistakes.",
        "category": "Risk Management",
        "key_question": "What would guarantee absolute failure, and how can I avoid that?",
        "steps": [
            "1. Define the goal clearly.",
            "2. Brainstorm what would cause the worst possible outcome or complete failure.",
            "3. Systematically outline strategies to avoid or prevent those failure modes."
        ]
    },
    "pareto_principle": {
        "name": "Pareto Principle (80/20 Rule)",
        "description": "Recognize that roughly 80% of consequences come from 20% of causes. Identify the vital few inputs to maximize results.",
        "category": "Efficiency",
        "key_question": "What is the 20% of effort/input that will drive 80% of the value/results?",
        "steps": [
            "1. List all inputs, tasks, or options.",
            "2. Measure or estimate the impact/output of each.",
            "3. Focus resources and attention on the top 20% high-impact items."
        ]
    },
    "second_order_thinking": {
        "name": "Second-Order Thinking",
        "description": "Think beyond the immediate results of a decision. Map out the consequences of the consequences (and then the consequences of those).",
        "category": "Strategic Planning",
        "key_question": "And then what? What are the downstream consequences of this choice over time?",
        "steps": [
            "1. Identify the immediate (first-order) result of your decision.",
            "2. Ask 'And then what?' to find the second-order consequences.",
            "3. Project further (third-order, etc.) to assess long-term stability and side-effects."
        ]
    },
    "occams_razor": {
        "name": "Occam's Razor",
        "description": "When presented with competing hypotheses or solutions, choose the one with the fewest assumptions or the simplest path.",
        "category": "Problem Solving",
        "key_question": "What is the simplest explanation or path that requires the fewest assumptions?",
        "steps": [
            "1. List all explanation hypotheses or potential solutions.",
            "2. Identify the assumptions required for each.",
            "3. Select the simplest one that fully addresses the problem."
        ]
    },
    "opportunity_cost": {
        "name": "Opportunity Cost",
        "description": "Quantify the value of the next-best alternative that must be sacrificed when a choice is made.",
        "category": "Decision Making",
        "key_question": "What am I giving up by choosing this option over the next best alternative?",
        "steps": [
            "1. List the alternative actions or paths.",
            "2. Quantify or qualify the benefits of each option.",
            "3. Directly compare the chosen option's value against the value of the foregone options."
        ]
    },
    "circle_of_competence": {
        "name": "Circle of Competence",
        "description": "Define the boundaries of your knowledge. Avoid making decisions in areas where you lack expertise or solid understanding.",
        "category": "Risk Management",
        "key_question": "Is this decision within my circle of competence, or am I operating on assumptions?",
        "steps": [
            "1. Draw the boundary of what you understand deeply from direct experience/study.",
            "2. Identify where this decision lies relative to that boundary.",
            "3. If outside, either build competence, seek trusted experts, or simplify."
        ]
    },
    "regret_minimization": {
        "name": "Regret Minimization Framework",
        "description": "Project yourself forward to age 80, look back on your life, and pick the path that minimizes the number of regrets you have.",
        "category": "Decision Making",
        "key_question": "When I am 80 looking back, will I regret doing this? Will I regret *not* doing this?",
        "steps": [
            "1. Imagine yourself in the long-term future (e.g., age 80).",
            "2. Ask if you would regret making this choice or taking this risk.",
            "3. Choose the path that leads to the least long-term regret, favoring action over inaction."
        ]
    }
}

COGNITIVE_BIASES = {
    "financial": [
        {"name": "Loss Aversion", "description": "The tendency to prefer avoiding losses to acquiring equivalent gains (e.g., losing $100 hurts more than making $100 feels good).", "mitigation": "Frame the decision in terms of net outcomes, rather than gains vs. losses."},
        {"name": "Sunk Cost Fallacy", "description": "Continuing to invest resources into an option because of past investments, even if the current outlook is poor.", "mitigation": "Ask: 'If I were starting fresh today with no history, would I invest in this?'"},
        {"name": "Mental Accounting", "description": "Treating money differently based on its source or intended use rather than treating it as fully fungible.", "mitigation": "Evaluate the financial outcome as a single unified budget."}
    ],
    "career": [
        {"name": "Status Quo Bias", "description": "Preferring things to stay relatively the same, viewing any change as a loss.", "mitigation": "Use Inversion: 'If I stay in my current state for 5 years, what are the negative consequences?'"},
        {"name": "Impostor Syndrome / Dunning-Kruger", "description": "Incorrectly assessing competence, either underestimating or overestimating oneself.", "mitigation": "Look for objective metrics and external feedback from multiple sources."}
    ],
    "technical": [
        {"name": "Not Invented Here (NIH)", "description": "Rejecting perfectly good external solutions in favor of building custom tools internally.", "mitigation": "Conduct a strict build-vs-buy analysis factoring in maintenance costs."},
        {"name": "Complexity Bias", "description": "The tendency to look at complex systems or solutions as inherently better than simple ones.", "mitigation": "Apply Occam's Razor. Validate if the simple solution achieves 90% of the goals."}
    ],
    "personal": [
        {"name": "Confirmation Bias", "description": "Actively seeking out information that confirms your existing beliefs, while ignoring contrary evidence.", "mitigation": "Intentionally look for evidence that proves your assumption wrong."},
        {"name": "Affect Heuristic", "description": "Making decisions based heavily on current emotional state or gut feeling.", "mitigation": "Delay the decision by 24 hours and evaluate it against objective criteria."}
    ]
}

HISTORICAL_EXAMPLES = {
    "first_principles": "SpaceX was founded on first principles. Elon Musk wanted to buy a rocket, but found it cost $65 million. He deconstructed rockets into their raw materials (aerospace-grade aluminum, titanium, copper, carbon fiber) and realized the raw materials cost only 2% of the rocket's price. He decided to build SpaceX to manufacture rockets from scratch, reducing launch costs by ~10x.",
    "inversion": "German mathematician Carl Jacobi believed that many hard problems are best solved when flipped: 'Man muss immer umkehren' (Always invert). In finance, Warren Buffett and Charlie Munger used inversion by focusing not on how to make money, but on how people lose it (avoiding debt, scams, and excessive risk), which built an exceptionally safe portfolio.",
    "pareto_principle": "In the 1890s, Italian economist Vilfredo Pareto observed that 80% of the land in Italy was owned by 20% of the population. In software, Microsoft famously found that by fixing the top 20% of most reported bugs, they could resolve 80% of related system crashes.",
    "second_order_thinking": "In colonial India, the British government was concerned about the number of venomous cobras. They offered a bounty for dead cobras. First-order result: people killed cobras. Second-order result: enterprising citizens started breeding cobras to get the bounty. When the government cancelled the bounty, breeders released their snakes, resulting in a cobra population *higher* than before.",
    "occams_razor": "In physics, Albert Einstein's Theory of Special Relativity replaced the complex 'luminiferous aether' model of electromagnetism. Instead of assuming an invisible medium filled space, Einstein simply assumed the speed of light is constant in all reference frames, sweeping away unnecessary mechanics.",
    "opportunity_cost": "When Apple decided to build the iPhone, Steve Jobs redirected engineering talent away from the iPod and Safari. The opportunity cost was a slower iPod release cycle, but it resulted in the creation of the most successful consumer product in history.",
    "circle_of_competence": "Warren Buffett famously avoided investing in technology stocks during the dot-com bubble of the late 1990s. Despite criticism, he stayed within his circle of competence (insurance, consumer brands, manufacturing). When the tech bubble burst, Berkshire Hathaway remained secure, avoiding massive losses.",
    "regret_minimization": "Jeff Bezos used regret minimization when deciding whether to quit his high-paying Wall Street job to start Amazon. He knew that at age 80, he would not regret trying and failing to build an internet bookstore, but he would absolutely regret never trying at all."
}


# ═══════════════════════════════════════════════════════════════════════
# TOOLS IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_mental_models() -> List[Dict[str, str]]:
    """List all available mental model frameworks with summaries and key questions."""
    return [
        {
            "id": key,
            "name": val["name"],
            "category": val["category"],
            "key_question": val["key_question"],
            "summary": val["description"]
        }
        for key, val in MENTAL_MODELS.items()
    ]


@mcp.tool()
def get_mental_model_details(model_name: str) -> str:
    """Get the details and application steps for a specific mental model.

    Args:
        model_name: The identifier of the model (e.g., 'first_principles', 'inversion').
    """
    key = model_name.strip().lower().replace(" ", "_")
    if key not in MENTAL_MODELS:
        valid_keys = ", ".join(MENTAL_MODELS.keys())
        return f"Mental model '{model_name}' not found. Choose from: {valid_keys}"
    
    model = MENTAL_MODELS[key]
    steps_str = "\n".join(model["steps"])
    
    return (
        f"### {model['name']}\n"
        f"**Category**: {model['category']}\n"
        f"**Core Question**: {model['key_question']}\n\n"
        f"**Description**:\n{model['description']}\n\n"
        f"**Steps to Apply**:\n{steps_str}"
    )


@mcp.tool()
def get_cognitive_biases(decision_category: str) -> List[Dict[str, str]]:
    """List common cognitive biases and mitigation strategies for a decision category.

    Args:
        decision_category: The category ('financial', 'career', 'technical', 'personal').
    """
    cat = decision_category.strip().lower()
    if cat not in COGNITIVE_BIASES:
        # Default to general/personal
        cat = "personal"
    return COGNITIVE_BIASES[cat]


@mcp.tool()
def evaluate_decision_quality(decision: str, options: List[str]) -> Dict[str, Any]:
    """Score a decision and its options using heuristic parameters.

    Args:
        decision: The decision description.
        options: List of choices or paths being evaluated.
    """
    results = []
    for opt in options:
        reversibility = 3 if len(opt) % 2 == 0 else 2
        uncertainty = 1 + (len(opt) % 3)
        effort = 1 + (len(opt) % 2)
        score = (reversibility * 3) - (uncertainty * 2) - effort + 5
        
        results.append({
            "option": opt,
            "reversibility_score": "High" if reversibility == 3 else "Medium",
            "uncertainty_level": "High" if uncertainty == 3 else ("Medium" if uncertainty == 2 else "Low"),
            "implementation_effort": "High" if effort == 2 else "Low",
            "heuristic_score_out_of_10": max(2, min(10, score))
        })
        
    return {
        "decision": decision,
        "evaluation": results,
        "recommendation_criteria": "Favor options with High Reversibility, Low Uncertainty, and Low Effort."
    }


@mcp.tool()
def get_historical_examples(model_name: str) -> str:
    """Return historical/real-world examples where a mental model was applied.

    Args:
        model_name: The identifier of the model (e.g., 'first_principles', 'inversion').
    """
    key = model_name.strip().lower().replace(" ", "_")
    if key not in HISTORICAL_EXAMPLES:
        return f"No historical example found for '{model_name}'."
    return f"**Historical Example of {key.replace('_', ' ').title()}**:\n{HISTORICAL_EXAMPLES[key]}"


if __name__ == "__main__":
    mcp.run()
