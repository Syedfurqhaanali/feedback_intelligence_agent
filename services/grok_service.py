import json
import os
import re

import pandas as pd
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def _client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
    return Groq(api_key=key)


def _generate(prompt, instruction="You are a helpful assistant."):
    response = _client().chat.completions.create(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "system", "content": instruction}, {"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return response.choices[0].message.content or ""


def normalize_sentiment(value):
    """Return one canonical dashboard label for common model variations."""
    if value is None:
        return "Unknown"
    text = str(value).strip().lower()
    # Exact values and common descriptive variants from LLM JSON.
    if re.search(r"\bpositive\b", text):
        return "Positive"
    if re.search(r"\bnegative\b", text):
        return "Negative"
    if re.search(r"\bneutral\b", text):
        return "Neutral"
    return "Unknown"


def analyze_feedback(feedback):
    prompt = f"""Analyze this customer feedback. Return ONLY valid JSON with exactly these keys:
    sentiment (Positive, Negative, or Neutral), topic (short category), urgency (Low, Medium, or High),
    summary (one sentence), issue (specific issue or None), recommended_action (short action).

    Feedback: {feedback}
    """
    result = _generate(prompt, "You are a careful customer feedback analyst. Return valid JSON only.")
    try:
        data = json.loads(result)
    except json.JSONDecodeError:
        start, end = result.find("{"), result.rfind("}")
        try:
            data = json.loads(result[start:end + 1]) if start >= 0 and end > start else {}
        except json.JSONDecodeError:
            data = {}
    # Normalize here so SQLite never receives lowercase, padded, or verbose
    # sentiment labels that the dashboard's exact comparisons cannot count.
    sentiment = normalize_sentiment(data.get("sentiment"))
    if sentiment == "Unknown":
        # Some model responses contain a usable sentiment but malformed JSON.
        match = re.search(r"[\"']?sentiment[\"']?\s*[:=]\s*[\"']?(positive|negative|neutral)\b", result, re.I)
        if match:
            sentiment = normalize_sentiment(match.group(1))

    return {
        "sentiment": sentiment,
        "topic": str(data.get("topic", data.get("category", "Other"))),
        "urgency": str(data.get("urgency", data.get("priority", "Medium"))),
        "summary": str(data.get("summary", result[:500])),
        "issue": str(data.get("issue", "Not specified")),
        "recommended_action": str(data.get("recommended_action", "Review manually")),
    }


def ask_grok(question, current=None, memory_context=None):
    if isinstance(current, pd.DataFrame):
        rows = current.tail(100).fillna("").to_dict(orient="records")
    else:
        rows = current or []
    prompt = f"""Answer the business user's question using only the evidence below.
    State when evidence is insufficient; do not invent counts or causes.

    SAVED FEEDBACK (latest up to 100 records):
    {json.dumps(rows, ensure_ascii=False, default=str)}

    HINDSIGHT MEMORY:
    {json.dumps(memory_context or [], ensure_ascii=False, default=str)}

    QUESTION: {question}
    """
    return _generate(prompt, "You are a customer feedback intelligence analyst. Be evidence-grounded and concise.")
