from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from openai import OpenAI
from app.config import get_settings
from app.rag import retrieve
from app.search import web_search

settings = get_settings()


class ResearchState(TypedDict, total=False):
    question: str
    depth: str
    plan: str
    web_results: list[dict[str, str]]
    documents: list[dict[str, Any]]
    analysis: str
    review: str
    review_passed: bool
    revision_count: int
    answer: str
    sources: list[str]
    agent_trace: list[str]


def _llm(system: str, user: str) -> str:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Copy .env.example to .env and add your key.")
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model=settings.openai_model,
        temperature=0.2,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
    )
    return response.choices[0].message.content or ""


def planner(state: ResearchState) -> dict:
    plan = _llm(
        "You are the Planner agent. Break the research goal into 3-6 answerable questions and specify what evidence is needed. Be concise.",
        f"Goal: {state['question']}\nDepth: {state.get('depth', 'standard')}",
    )
    return {"plan": plan, "agent_trace": state.get("agent_trace", []) + ["Planner"]}


def researcher(state: ResearchState) -> dict:
    queries = [state["question"]]
    # Add one compact query from the plan; keep search bounded.
    plan_lines = [line.strip("- •0123456789. ") for line in state.get("plan", "").splitlines() if len(line.strip()) > 12]
    if plan_lines:
        queries.append(plan_lines[0][:180])
    results: list[dict[str, str]] = []
    seen = set()
    for query in queries:
        for item in web_search(query):
            if item["url"] not in seen:
                seen.add(item["url"])
                results.append(item)
    docs = retrieve(state["question"], top_k=5)
    return {
        "web_results": results,
        "documents": docs,
        "sources": [x["url"] for x in results],
        "agent_trace": state.get("agent_trace", []) + ["Researcher"],
    }


def analyst(state: ResearchState) -> dict:
    evidence = "\n\n".join(
        f"WEB: {x['title']}\nURL: {x['url']}\n{ x['snippet'] }" for x in state.get("web_results", [])
    )
    evidence += "\n\n".join(
        f"DOCUMENT: {x['metadata'].get('filename')} [{x['id']}]\n{x['text']}"
        for x in state.get("documents", [])
    )
    analysis = _llm(
        "You are the Analyst agent. Analyze only the supplied evidence. Separate supported facts, uncertainty, contradictions, and missing evidence. Never invent citations.",
        f"Research plan:\n{state.get('plan','')}\n\nQuestion:\n{state['question']}\n\nEvidence:\n{evidence[:18000]}",
    )
    return {"analysis": analysis, "agent_trace": state.get("agent_trace", []) + ["Analyst"]}


def reviewer(state: ResearchState) -> dict:
    review = _llm(
        "You are the Reviewer agent. Check whether the analysis answers the question, distinguishes evidence from inference, acknowledges gaps, and avoids unsupported factual claims. Start with PASS or NEEDS_REVISION, then explain briefly.",
        f"Question: {state['question']}\nAnalysis:\n{state.get('analysis','')}",
    )
    passed = review.strip().upper().startswith("PASS")
    return {
        "review": review,
        "review_passed": passed,
        "revision_count": state.get("revision_count", 0) + 1,
        "agent_trace": state.get("agent_trace", []) + ["Reviewer"],
    }


def writer(state: ResearchState) -> dict:
    evidence_sources = "\n".join(f"- {url}" for url in state.get("sources", []))
    answer = _llm(
        "You are the Report Writer agent. Write a clear, structured report. Cite web sources inline using their exact URLs from the allowed list. Cite document evidence using its chunk ID. Do not fabricate sources. Clearly label uncertainty and limitations.",
        f"Question: {state['question']}\nDepth: {state.get('depth','standard')}\nAnalysis:\n{state.get('analysis','')}\nReviewer notes:\n{state.get('review','')}\nAllowed web URLs:\n{evidence_sources}",
    )
    return {"answer": answer, "agent_trace": state.get("agent_trace", []) + ["Writer"]}


def _after_review(state: ResearchState) -> str:
    max_revisions = settings.max_review_revisions
    if not state.get("review_passed", False) and state.get("revision_count", 0) <= max_revisions:
        return "revise"
    return "write"


def build_research_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("planner", planner)
    graph.add_node("researcher", researcher)
    graph.add_node("analyst", analyst)
    graph.add_node("reviewer", reviewer)
    graph.add_node("writer", writer)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "analyst")
    graph.add_edge("analyst", "reviewer")
    graph.add_conditional_edges("reviewer", _after_review, {"revise": "analyst", "write": "writer"})
    graph.add_edge("writer", END)
    return graph.compile()
