from __future__ import annotations
from typing import TypedDict,Any
from pydantic import BaseModel,Field

class Agentstate(TypedDict,total=False):
    question:str #input

    route:str # planner output(analytics/policy)
    analytics_results:dict[str,Any] # analytics branch
    policy_context:list[dict[str,str]] # policy branch

    # synthesizer output
    final_answer:str 
    brief: dict[str,Any]

    # governace
    needs_approval:bool
    approved:bool

    error:str #error channel

class Brief(BaseModel):
    headline:str = Field(description="One-sentence executive summary")
    key_findings: list[str] = Field(
       
        description="3-5 findings, each citing a number from DATA",
    )
    recommendations:list[str] =Field(
       
        description="2-3 actionable next steps",
    )
    policy_citations:list[str] =Field(
        
        description="Policy section titles referenced(empty if none)",
    )
