from __future__ import annotations
import json
import re
from pathlib import Path

from langchain_ollama import ChatOllama,OllamaEmbeddings
import numpy as np

# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity

from app.state import Agentstate,Brief
from app.tools import (load_spend,
                       spend_by_supplier,
                       tail_spend,
                       price_variance,
                       contract_compliance,
                       estimate_savings,)

DATA_PATH ="data/spend.csv"
POLICY_PATH ="policies/procurement_policy.md"

ANALYTICS_KEYWORDS = {
    "spend","supplier","vendor","cost","variance","price","tail","contract","compliance","maverick","concentration","top","highest","biggest","off-contract","savings","consolidate",}

POLICY_KEYWORDS = {
    "policy","limit","threshold","approval","rule","guideline","allowed","requires","require","sign-off","signoff","what is our","procedure","process","how much can",}

POLICY_INTENT_PATTERNS = (
    "what is our policy",
    "what is the policy",
    "what does the policy",
    "policy on",
    "policy for",
    "according to policy",
    "is it allowed",
    "what is the threshold",
    "what is the limit",
    "what is the rule",
    "what is the guideline",
    "how much can",
)


def planner_node(state:Agentstate) -> dict:
    # route the question either to policy or analytics using keywords
    # Note : Deterministic on purpose: tested tool calling on qwen2.5:3b —single-tool calls work, but multi-way routing under a long prompt is unreliable at 3B scale.
       
    q= state["question"].lower()

    if any(p in q for p in POLICY_INTENT_PATTERNS):
        return {"route": "policy"}

    a_hits = sum (1 for kw in ANALYTICS_KEYWORDS if kw in q)
    p_hits = sum(1 for kw in POLICY_KEYWORDS if kw in q)

    if p_hits > a_hits: route = "policy"
    else: route = "analytics" #default since its the  higher-value and more frequent question type in procurement.
    return{"route": route}

def analytics_node(state: Agentstate) -> dict:
    try:
        df = load_spend(DATA_PATH)
    except FileNotFoundError:
        return {"error":f"spend CSV not found at {DATA_PATH}"}

    result = {
        "spend_by_supplier": spend_by_supplier(df,top_n=5),
        "tail_spend":tail_spend(df),
        "price_variance":price_variance(df),
        "contract_compliance":contract_compliance(df),

    }

    flagged = result["contract_compliance"]["flagged_categories"]
    by_cat = result["contract_compliance"]["by_category"]
    off_in_flagged = sum(by_cat[c]["off_contract_spend"] for c in flagged if c in by_cat)
    result["savings_estimate"] = estimate_savings(off_in_flagged,rate_pct=5.0)

    return{"analytics_results": result}


def _load_policy_chunks() -> list[dict[str,str]]:
    text = Path(POLICY_PATH).read_text(encoding="utf-8")
    blocks: list[dict[str,str]] = []
    for raw in text.split("\n##")[1:]:
        block = raw.strip()
        if not block: continue
        title = block.splitlines()[0].lstrip("# ").strip()
        blocks.append({"title":title,'text':block})
    return blocks 

_embeddings = OllamaEmbeddings(model="nomic-embed-text")
_policy_index: tuple[list[dict],list[list[float]]] | None=None
# _policy_index: tuple[list[dict],TfidfVectorizer,object] | None = None #TF-IDF index


def _build_policy_index():
    global _policy_index
    if _policy_index is None:
        chunks = _load_policy_chunks()
        # vectorizer =TfidfVectorizer(stop_words="english",ngram_range=(1,2),lowercase=True)
        # matrix = vectorizer.fit_transform([c["text"] for c in chunks])
        # _policy_index = (chunks,vectorizer,matrix)

        matrix = _embeddings.embed_documents([c["text"] for c in chunks])
        _policy_index = (chunks,matrix)
    return _policy_index



def _cosine_scores(query_vec:list[float],matrix:list[list[float]]) -> np.ndarray:
    # gives the cosine similiarity score between one query vector and every row in matrix
    # converting list into np array for keeping things in memory
    q = np.asarray(query_vec,dtype=float)
    m = np.asarray(matrix,dtype=float)

    #normalising
    q_norms = np.linalg.norm(q) or 1.0
    m_norms = np.linalg.norm(m,axis=1)
    m_norms[m_norms==0] = 1.0
    return  (m@q)/(m_norms*q_norms)

def _retrieve(question:str,k:int = 2,min_score:float = 0.72) -> list[dict[str,str]]:
    # chunks,vectorizer,matrix = _build_policy_index()
    chunks,matrix = _build_policy_index()
    
    # q_vec = vectorizer.transform([question]) # convert question into vector
    q_vec = _embeddings.embed_query(question)
   
    # scores = cosine_similarity(q_vec,matrix).flatten() #find cosine similarity and take its scalar product  
    scores = _cosine_scores(q_vec,matrix)
    top_idx = scores.argsort()[::-1][:k]
    return [chunks[i] for i in top_idx if scores[i] >= min_score]


def policy_node(state:Agentstate) -> dict:
    try:
        retrieved = _retrieve(state["question"],k=2)
    except FileNotFoundError:
        return {"error": f"policy file not found at {POLICY_PATH}"}
    return {"policy_context": retrieved} 


_llm = ChatOllama(model="qwen2.5:3b",temperature=0)
_llm_structured = _llm.with_structured_output(Brief)

SYNTH_SYSTEM = """You are a procurement analyst writing an executive brief.

RULES (follow strictly):
1. Use ONLY numbers that appear in the DATA block below. Never compute, round, or restate a number in different units.
2. Do not invent thresholds, percentages, or supplier names.
3. If DATA contains a "note" or disclaimer, reflect it in the brief.
4. Keep findings short (one sentence each) and specific.
5. Cite policy section titles verbatim if provided in POLICY context.
6. Never use superlatives ("highest", "largest", "top", "biggest", "most") unless DATA provides an explicit ranked list and you follow its order.
7. Do not combine fields from different tool outputs. A finding must be traceable to one field. Never attach a supplier name from tail_spend.examples to a category from contract_compliance.
8. If a ranked list exists in DATA, use it for comparisons — do not compare numbers yourself.
9. When comparing values, compare only within the set mentioned in the previous finding; explicitly say 'among flagged categories' if applicable.
10. A superlative claim ("top", "highest", "largest") is ONLY valid if it matches rank 1 in an explicit ranked list in DATA. Never call a category "top" unless it is rank 1 for the metric you name. If no ranked list exists for a metric, do not compare on that metric — state only the value.
11. Do not create redundant findings. If two findings name the same set of categories or the same metric, keep only the more informative one.
12. When citing a savings estimate, quote the exact figures from savings_estimate (point, low, high) rather than saying "explore opportunities".
13. "Maverick spend" and "flagged" mean ONLY categories in flagged_categories.
    Do not list, name, or rank categories from by_category that are below
    the threshold_pct, even as a "lowest" comparison.
14. A recommendation must follow logically from the finding it cites.
    High off-contract % → recommend compliance/renegotiation.
    Low off-contract % (or below threshold) → do NOT recommend renegotiation;
    it is a positive finding, not a problem.
15. The headline must directly answer the QUESTION, not be a generic title.
    If the question asks "which categories...", the headline names the categories.
"""
def _build_analytics_prompt(question:str,ar:dict) -> str:
    return f"""QUESTION: {question}
    DATA (grounded tool outputs — cite these numbers verbatim):{json.dumps(ar, indent=2)}

  Draft an executive brief as a JSON object with these fields:headline (str), key_findings (list[str]), recommendations (list[str]),
  policy_citations (list[str], use [] here — no policy context in this branch).
"""

def _build_policy_prompt(question: str,ctx:list[dict]) -> str:
    rendered = "\n\n".join(
        f"[{c['title']}]\n{c['text']}" for c in ctx
    ) or "(no matching policy sections)"
    return f"""QUESTION: {question}

POLICY CONTEXT (the only source of policy rules you may cite):{rendered}

Answer the question using only the policy context above.
Return a JSON object with these fields:headline (str), key_findings (list[str]), recommendations (list[str]),
policy_citations (list[str] of section titles you referenced).
"""


def synthesizer_node(state:Agentstate) -> dict:
    if state.get("error"): return {"final_answer": f"Cannot synthesize: {state['error']}"}
    try: 
        if state.get("route") =="policy":
            prompt = _build_policy_prompt(state["question"],state.get("policy_context",[]))
        else:
            prompt = _build_analytics_prompt(
                state["question"],state.get("analytics_results",{}))
        brief = _llm_structured.invoke([
            ("system",SYNTH_SYSTEM),("human",prompt)
        ])

        #render a human readable answer from brief
        answer_lines = [brief.headline,""]
        if brief.key_findings:
            answer_lines.append("Key findings:")
            answer_lines.extend(f"- {f}" for f in brief.key_findings)
            answer_lines.append("")
        if brief.recommendations:
            answer_lines.append("Recommendations:")
            answer_lines.extend(f"- {r}" for r in brief.recommendations)
        if brief.policy_citations:
            answer_lines.append("")
            answer_lines.append("Policy sections referenced: " + ", ".join(brief.policy_citations))
        return {
            "brief":brief.model_dump(),
            "final_answer":"\n".join(answer_lines).strip(),}
    except Exception as e:
        return{
           "error": f"synthesizer failed: {type(e).__name__}: {e}",
            "final_answer": "(synthesis failed — see error channel)", 
        }

def approval_node(state: Agentstate) -> dict:
    return {"needs_approval": True,"approved": False}