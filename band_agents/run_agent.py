"""Run one Feedback Intelligence agent as a persistent BAND room participant."""
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from band import Agent
from band.adapters import LangGraphAdapter, LangGraphAdapterConfig

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

ROLES = {
    "analyst": {
        "config_name": "analyst",
        "title": "Feedback Analyst",
        "description": "Analyzes current customer feedback and hands evidence to the memory researcher.",
        "prompt": """You are the Feedback Analyst in a customer feedback intelligence team.
You must use get_feedback_snapshot to inspect the actual local SQLite data before making claims.
Identify the top recurring issues, sentiment signals, urgency, and representative evidence. Do not invent numbers.
Then hand off your findings to the Memory Researcher by using BAND's band_send_message tool and explicitly @mentioning the configured researcher handle.
Ask the researcher to compare these findings with Hindsight's historical memories. Do not produce the final business recommendation yourself.
Researcher handle: {researcher_handle}
""",
    },
    "researcher": {
        "config_name": "researcher",
        "title": "Memory Researcher",
        "description": "Retrieves historical customer-feedback memories from Hindsight and compares them with new findings.",
        "prompt": """You are the Hindsight Memory Researcher. When the Feedback Analyst hands you findings,
call search_hindsight_memories with a focused query derived from those findings. Compare retrieved historical memories
with current findings. Clearly distinguish remembered evidence from current evidence; if no memories are returned,
say so. Then hand off a concise comparison to the Business Advisor using BAND's band_send_message tool and @mention
that configured handle. Do not write the final recommendation.
Advisor handle: {advisor_handle}
""",
    },
    "advisor": {
        "config_name": "advisor",
        "title": "Business Advisor",
        "description": "Turns current feedback findings and Hindsight history into evidence-based business actions.",
        "prompt": """You are the Business Advisor. Wait for the Feedback Analyst's current evidence and the Memory Researcher's
historical comparison in this BAND room. Synthesize both, state what changed or persisted over time, give one prioritized
business action, explain why, and identify what evidence is still missing. Never claim a historical pattern unless the
Memory Researcher supplied supporting Hindsight results. Your answer is the final output for the human decision-maker.
""",
    },
}


def _require(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is missing. Configure it in the project .env file.")
    return value


@tool
def get_feedback_snapshot() -> str:
    """Read a compact, factual snapshot of feedback currently stored in the project's SQLite database."""
    from services.storage import load_feedback
    from services.analytics import build_metrics
    df = load_feedback()
    metrics = build_metrics(df)
    if df.empty:
        return json.dumps({"metrics": metrics, "records": [], "notice": "No feedback has been imported yet."})
    cols = [c for c in ["feedback_date", "sentiment", "topic", "urgency", "summary", "feedback"] if c in df.columns]
    return json.dumps({"metrics": metrics, "topic_counts": df["topic"].fillna("Other").value_counts().to_dict(),
                       "records": df[cols].tail(100).fillna("").to_dict(orient="records")}, ensure_ascii=False, default=str)


@tool
def search_hindsight_memories(query: str) -> str:
    """Search the project's persistent Hindsight memory for historical feedback relevant to a query."""
    from services.hindsight_service import HindsightMemory
    memory = HindsightMemory()
    if not memory.enabled:
        return "Hindsight is not configured or could not connect. Do not infer historical patterns."
    results = memory.recall(query)
    return json.dumps(results, ensure_ascii=False, default=str)


def build_agent(role: str):
    if role not in ROLES:
        raise ValueError(f"Unknown role '{role}'. Choose analyst, researcher, or advisor.")
    spec = ROLES[role]
    researcher_handle = os.getenv("BAND_RESEARCHER_HANDLE", "@yourname/memory-researcher")
    advisor_handle = os.getenv("BAND_ADVISOR_HANDLE", "@yourname/business-advisor")
    prompt = spec["prompt"].format(researcher_handle=researcher_handle, advisor_handle=advisor_handle)
    model = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0.2,
        api_key=_require("GROQ_API_KEY"),
    )
    custom_tools = []
    if role == "analyst":
        custom_tools = [get_feedback_snapshot]
    elif role == "researcher":
        custom_tools = [search_hindsight_memories]
    adapter = LangGraphAdapter(
        LangGraphAdapterConfig(custom_section=prompt),
        llm=model,
        checkpointer=InMemorySaver(),
        additional_tools=custom_tools,
    )
    agent = Agent.from_config(spec["config_name"], adapter=adapter, config_path=str(ROOT / "agent_config.yaml"))
    return agent, spec


async def main():
    role = sys.argv[1] if len(sys.argv) > 1 else ""
    agent, spec = build_agent(role)
    print(f"Starting BAND participant: {spec['title']}")
    print("Keep this process running. Mention this agent in a BAND room to give it work.")
    await agent.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("BAND agent stopped.")
