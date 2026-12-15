
from __future__ import annotations

from langgraph.graph import StateGraph, START, END

from app.state import Agentstate
from app.nodes import (
    planner_node,
    analytics_node,
    policy_node,
    synthesizer_node,
    approval_node,
)


def _after_planner(state: Agentstate) -> str:

    if state.get("error"):
        return "end"
    return state.get("route", "analytics")


def _after_executor(state: Agentstate) -> str:
    
    if state.get("error"):
        return "end"
    return "synthesizer"


def _after_synthesizer(state: Agentstate) -> str:
    
    if state.get("error"):
        return "end"
    return "approval"


def build_graph():
    
    builder = StateGraph(Agentstate)

    builder.add_node("planner", planner_node)
    builder.add_node("analytics", analytics_node)
    builder.add_node("policy", policy_node)
    builder.add_node("synthesizer", synthesizer_node)
    builder.add_node("approval", approval_node)

    builder.add_edge(START, "planner")

    builder.add_conditional_edges(
        "planner",
        _after_planner,
        {"analytics": "analytics", "policy": "policy", "end": END},
    )

    builder.add_conditional_edges(
        "analytics",
        _after_executor,
        {"synthesizer": "synthesizer", "end": END},
    )

    builder.add_conditional_edges(
        "policy",
        _after_executor,
        {"synthesizer": "synthesizer", "end": END},
    )

    builder.add_conditional_edges(
        "synthesizer",
        _after_synthesizer,
        {"approval": "approval", "end": END},
    )

    builder.add_edge("approval", END)

    return builder.compile()


graph = build_graph()