import pandas as pd

def build_metrics(df):
    if df.empty:
        return {"total": 0, "positive": 0, "negative": 0, "neutral": 0}
    sentiments = df["sentiment"].fillna("").str.lower()
    return {
        "total": len(df),
        "positive": int((sentiments == "positive").sum()),
        "negative": int((sentiments == "negative").sum()),
        "neutral": int((sentiments == "neutral").sum())
    }

def sentiment_counts(df):
    if df.empty:
        return pd.DataFrame()
    return df["sentiment"].fillna("Unclassified").value_counts()

def topic_counts(df):
    if df.empty:
        return pd.Series(dtype=int)
    return df["topic"].fillna("Other").value_counts()

def monthly_trend(df):
    if df.empty or "feedback_date" not in df:
        return pd.DataFrame()
    dates = pd.to_datetime(df["feedback_date"], errors="coerce")
    valid = df.loc[dates.notna()].copy()
    if valid.empty:
        return pd.DataFrame()
    valid["month"] = pd.to_datetime(valid["feedback_date"]).dt.to_period("M").astype(str)
    return valid.pivot_table(index="month", columns="sentiment", values="id", aggfunc="count", fill_value=0)
