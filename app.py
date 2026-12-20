
import os
import uuid
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from services.storage import (
    init_db,
    add_feedback,
    load_feedback,
    update_feedback_analysis,
    delete_all_feedback,
)
from services.analytics import build_metrics
from services.grok_service import (
    analyze_feedback,
    ask_grok,
    normalize_sentiment,
)
from services.hindsight_service import HindsightMemory


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

load_dotenv()

st.set_page_config(
    page_title="Feedback Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()


# ==========================================================
# 2. PREMIUM DARK UI
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --bg: #080d19;
    --panel: #111b2d;
    --panel2: #17243a;
    --border: rgba(148,163,184,.15);
    --muted: #94a3b8;
    --text: #f1f5ff;
    --purple: #8b5cf6;
    --blue: #38bdf8;
    --green: #34d399;
    --red: #fb7185;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 5% 0%, rgba(91,62,180,.16), transparent 35%),
        radial-gradient(ellipse at 95% 5%, rgba(14,165,233,.10), transparent 30%),
        var(--bg);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: rgba(8,13,25,.75);
}

.block-container {
    max-width: 1550px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0d1525,#0a1120);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: -.035em;
}

h1 {
    font-weight: 800 !important;
}

p, label {
    color: #a9b7cc;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#17243a,#101a2c);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 19px;
    min-height: 125px;
}

[data-testid="stMetricLabel"] {
    color: #9aabc4 !important;
}

[data-testid="stMetricValue"] {
    color: #f4f7ff !important;
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
}

.stButton > button,
.stFormSubmitButton > button {
    border-radius: 10px;
    border: 1px solid rgba(139,92,246,.35);
    background: linear-gradient(110deg,#7046d8,#386bd7);
    color: white;
    font-weight: 700;
    padding: .55rem 1rem;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    border-color: #a78bfa;
    color: white;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox [data-baseweb="select"],
.stDateInput input {
    background: #0d1728 !important;
    color: #edf2ff !important;
    border-color: var(--border) !important;
    border-radius: 10px !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stFileUploader"] {
    background: rgba(17,29,49,.65);
    border: 1px dashed rgba(139,92,246,.45);
    border-radius: 14px;
    padding: 12px;
}

[data-testid="stAlert"] {
    border-radius: 13px;
}

hr {
    border-color: var(--border);
}

.hero {
    padding: 28px;
    border: 1px solid rgba(139,92,246,.25);
    border-radius: 22px;
    background: linear-gradient(
        112deg,
        rgba(91,55,171,.26),
        rgba(24,76,122,.19) 58%,
        rgba(16,28,48,.90)
    );
    margin-bottom: 25px;
}

.hero-kicker {
    color: #bda7ff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    color: #f5f6ff;
    font-family: 'Manrope', sans-serif;
    font-size: 30px;
    font-weight: 800;
    margin: 10px 0;
}

.hero-copy {
    color: #aebbd0;
    font-size: 14px;
}

.panel {
    background: linear-gradient(145deg,#131f33,#101829);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 18px;
    margin-bottom: 12px;
}

.panel-title {
    color: #f4f7ff;
    font-family: 'Manrope', sans-serif;
    font-size: 17px;
    font-weight: 800;
}

.panel-description {
    color: #91a0b8;
    font-size: 12px;
    margin-top: 5px;
}

.brand-card {
    padding: 17px;
    border: 1px solid var(--border);
    border-radius: 16px;
    background: linear-gradient(
        135deg,
        rgba(139,92,246,.20),
        rgba(56,189,248,.08)
    );
    margin-bottom: 22px;
}

.brand-name {
    color: white;
    font-family: 'Manrope', sans-serif;
    font-size: 17px;
    font-weight: 800;
}

.brand-caption {
    color: #9eacc3;
    font-size: 11px;
    margin-top: 4px;
}

.status-card {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px;
    margin: 8px 0;
    border-radius: 11px;
    background: rgba(148,163,184,.07);
    border: 1px solid var(--border);
    color: #dbe4f3;
    font-size: 12px;
}

.small-label {
    color: #92a3bc;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.agent-card {
    background: linear-gradient(145deg,#17243a,#101829);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 22px;
    min-height: 190px;
}

.agent-number {
    color: #a78bfa;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
}

.agent-title {
    color: white;
    font-family: 'Manrope', sans-serif;
    font-size: 18px;
    font-weight: 800;
    margin: 12px 0;
}

.agent-description {
    color: #9aabc4;
    font-size: 13px;
    line-height: 1.7;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. SERVICES
# ==========================================================

@st.cache_resource
def get_memory():
    return HindsightMemory()


memory = get_memory()

groq_ready = bool(os.getenv("GROQ_API_KEY"))
hindsight_ready = memory.enabled


def get_data():
    df = load_feedback()

    if not df.empty:
        df["sentiment"] = df["sentiment"].apply(
            normalize_sentiment
        )

    return df


def save_feedback(
    feedback,
    customer,
    source,
    feedback_date,
    analysis,
):
    item = {
        "id": str(uuid.uuid4())[:8],
        "customer": customer,
        "source": source,
        "feedback": feedback,
        "feedback_date": str(feedback_date),
        "sentiment": normalize_sentiment(
            analysis.get("sentiment")
        ),
        "topic": analysis.get("topic", "Other"),
        "urgency": analysis.get("urgency", "Medium"),
        "summary": analysis.get("summary", ""),
        "created_at": datetime.now().isoformat(
            timespec="seconds"
        ),
    }

    add_feedback(item)

    memory_saved = memory.remember_feedback(item)

    return item, memory_saved


def hero(title, description, kicker="CUSTOMER INTELLIGENCE"):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-kicker">{kicker}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-copy">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def section_heading(title, description=None):
    st.subheader(title)

    if description:
        st.caption(description)


def make_chart_layout(height=340):
    return dict(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#cbd5e1"),
        height=height,
        margin=dict(l=15, r=20, t=20, b=20),
        legend=dict(
            orientation="h",
            y=-0.2,
        ),
    )


# ==========================================================
# 4. SIDEBAR NAVIGATION
# ==========================================================

with st.sidebar:

    st.markdown("""
    <div class="brand-card">
        <div class="brand-name">✦ Feedback Intelligence</div>
        <div class="brand-caption">
            AI Customer Insight Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="small-label">Workspace</div>',
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Feedback Explorer",
            "Add Feedback",
            "Import Data",
            "AI Assistant",
            "Memory Centre",
            "BAND Agents",
            "Settings",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown(
        '<div class="small-label">Connected Services</div>',
        unsafe_allow_html=True,
    )

    st.markdown(f"""
    <div class="status-card">
        <span>🟢 Groq Analysis</span>
        <span>{'Ready' if groq_ready else 'Missing key'}</span>
    </div>
    <div class="status-card">
        <span>{'🟢' if hindsight_ready else '🟠'} Hindsight Memory</span>
        <span>{'Connected' if hindsight_ready else 'Unavailable'}</span>
    </div>
    <div class="status-card">
        <span>⚪ BAND Agents</span>
        <span>Not verified</span>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("Feedback Intelligence Agent")
    st.caption("AI-powered customer insight workspace")


# ==========================================================
# 5. DASHBOARD
# ==========================================================

if page == "Dashboard":

    df = get_data()
    metrics = build_metrics(df)

    hero(
        "Understand feedback. Remember patterns. Make better decisions.",
        "Monitor customer sentiment, discover recurring issues "
        "and transform feedback into business intelligence.",
    )

    section_heading(
        "Dashboard Overview",
        "Your customer feedback performance at a glance.",
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Feedback", metrics["total"])
    c2.metric("Positive", metrics["positive"])
    c3.metric("Negative", metrics["negative"])
    c4.metric("Neutral", metrics["neutral"])

    if df.empty:
        st.info(
            "No feedback records yet. Add feedback or import a CSV."
        )

    else:

        # Repair records with missing or invalid sentiment.
        unknown_count = int(
            (df["sentiment"] == "Unknown").sum()
        )

        if unknown_count:

            st.warning(
                f"{unknown_count} record(s) have Unknown sentiment."
            )

            if st.button(
                "Re-analyze Unknown Records",
                type="primary",
            ):

                repaired = 0
                failed = []

                candidates = df[
                    df["sentiment"] == "Unknown"
                ]

                progress = st.progress(0)

                for position, (_, record) in enumerate(
                    candidates.iterrows(),
                    start=1,
                ):

                    try:
                        result = analyze_feedback(
                            str(record["feedback"])
                        )

                        if normalize_sentiment(
                            result.get("sentiment")
                        ) != "Unknown":

                            update_feedback_analysis(
                                str(record["id"]),
                                result,
                            )

                            repaired += 1

                        else:
                            failed.append(str(record["id"]))

                    except Exception as exc:
                        failed.append(
                            f"{record['id']}: {exc}"
                        )

                    progress.progress(
                        position / max(len(candidates), 1)
                    )

                if repaired:
                    st.success(
                        f"Successfully repaired {repaired} records."
                    )
                    st.rerun()

                if failed:
                    st.error(
                        f"{len(failed)} records could not be repaired."
                    )

        st.divider()

        # Prepare sentiment data.
        sentiment_data = (
            df["sentiment"]
            .value_counts()
            .reindex(
                ["Positive", "Negative", "Neutral", "Unknown"],
                fill_value=0,
            )
            .reset_index()
        )

        sentiment_data.columns = [
            "Sentiment",
            "Count",
        ]

        # Prepare topic data.
        topic_data = (
            df["topic"]
            .fillna("Other")
            .value_counts()
            .head(8)
            .sort_values()
            .reset_index()
        )

        topic_data.columns = [
            "Topic",
            "Count",
        ]

        left, right = st.columns(2)

        # SENTIMENT DOUGHNUT
        with left:

            st.markdown("""
            <div class="panel">
                <div class="panel-title">
                    Sentiment Distribution
                </div>
                <div class="panel-description">
                    Breakdown of customer sentiment.
                </div>
            </div>
            """, unsafe_allow_html=True)

            if sentiment_data["Count"].sum() > 0:

                fig = px.pie(
                    sentiment_data,
                    names="Sentiment",
                    values="Count",
                    hole=0.68,
                    color="Sentiment",
                    color_discrete_map={
                        "Positive": "#34d399",
                        "Negative": "#fb7185",
                        "Neutral": "#38bdf8",
                        "Unknown": "#64748b",
                    },
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    marker=dict(
                        line=dict(
                            color="#111827",
                            width=3,
                        )
                    ),
                )

                fig.update_layout(
                    **make_chart_layout(340),
                    showlegend=True,
                    annotations=[
                        dict(
                            text=f"{len(df)}<br>Feedback",
                            x=0.5,
                            y=0.5,
                            font=dict(
                                size=20,
                                color="white",
                            ),
                            showarrow=False,
                        )
                    ],
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

        # TOP CUSTOMER THEMES
        with right:

            st.markdown("""
            <div class="panel">
                <div class="panel-title">
                    Top Customer Themes
                </div>
                <div class="panel-description">
                    Most frequently reported customer issues.
                </div>
            </div>
            """, unsafe_allow_html=True)

            if not topic_data.empty:

                fig = px.bar(
                    topic_data,
                    x="Count",
                    y="Topic",
                    orientation="h",
                    text="Count",
                    color="Count",
                    color_continuous_scale=[
                        "#3730a3",
                        "#8b5cf6",
                        "#38bdf8",
                    ],
                )

                fig.update_traces(
                    textposition="outside",
                    marker_line_width=0,
                )

                fig.update_layout(
                    **make_chart_layout(340),
                    showlegend=False,
                    coloraxis_showscale=False,
                    xaxis_title="Feedback count",
                    yaxis_title="",
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

        st.divider()

        # SENTIMENT TRENDS
        section_heading(
            "Sentiment Trends",
            "Track changes in customer sentiment over time.",
        )

        trend_df = df.copy()

        trend_df["feedback_date"] = pd.to_datetime(
            trend_df["feedback_date"],
            errors="coerce",
        )

        trend_df = trend_df.dropna(
            subset=["feedback_date"]
        )

        trend_df = trend_df[
            trend_df["sentiment"].isin(
                ["Positive", "Negative", "Neutral"]
            )
        ]

        if not trend_df.empty:

            trend_df["Month"] = (
                trend_df["feedback_date"]
                .dt.to_period("M")
                .astype(str)
            )

            trend_data = (
                trend_df.groupby(
                    ["Month", "sentiment"]
                )
                .size()
                .reset_index(name="Count")
            )

            fig = px.line(
                trend_data,
                x="Month",
                y="Count",
                color="sentiment",
                markers=True,
                color_discrete_map={
                    "Positive": "#34d399",
                    "Negative": "#fb7185",
                    "Neutral": "#38bdf8",
                },
            )

            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=10),
            )

            fig.update_layout(
                **make_chart_layout(350),
                xaxis_title="Month",
                yaxis_title="Feedback count",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

        else:
            st.info(
                "No classified feedback with valid dates is available."
            )

        st.divider()

        # RECENT FEEDBACK
        section_heading(
            "Recent Feedback",
            "Latest customer comments saved in your database.",
        )

        recent = df.sort_values(
            "created_at",
            ascending=False,
        ).head(10)

        display_columns = [
            col for col in [
                "customer",
                "feedback",
                "sentiment",
                "topic",
                "urgency",
                "feedback_date",
            ]
            if col in recent.columns
        ]

        st.dataframe(
            recent[display_columns],
            use_container_width=True,
            hide_index=True,
            height=400,
            column_config={
                "customer": st.column_config.TextColumn(
                    "Customer",
                    width="small",
                ),
                "feedback": st.column_config.TextColumn(
                    "Customer Feedback",
                    width="large",
                ),
                "sentiment": st.column_config.TextColumn(
                    "Sentiment",
                    width="small",
                ),
                "topic": st.column_config.TextColumn(
                    "Topic",
                    width="medium",
                ),
                "urgency": st.column_config.TextColumn(
                    "Priority",
                    width="small",
                ),
                "feedback_date": st.column_config.DateColumn(
                    "Date",
                    format="DD MMM YYYY",
                ),
            },
        )


# ==========================================================
# 6. FEEDBACK EXPLORER
# ==========================================================

elif page == "Feedback Explorer":

    hero(
        "Explore Customer Feedback",
        "Search, filter and investigate individual customer comments.",
        "FEEDBACK ANALYTICS",
    )

    df = get_data()

    if df.empty:
        st.info("No feedback records are available.")

    else:

        search = st.text_input(
            "Search feedback",
            placeholder="Search comments, customers or topics...",
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            sentiment_filter = st.selectbox(
                "Sentiment",
                [
                    "All",
                    "Positive",
                    "Negative",
                    "Neutral",
                    "Unknown",
                ],
            )

        with col2:
            topics = sorted(
                df["topic"]
                .fillna("Other")
                .astype(str)
                .unique()
                .tolist()
            )

            topic_filter = st.selectbox(
                "Topic",
                ["All"] + topics,
            )

        with col3:
            urgency_filter = st.selectbox(
                "Urgency",
                [
                    "All",
                    "High",
                    "Medium",
                    "Low",
                ],
            )

        filtered = df.copy()

        if search:
            mask = (
                filtered["feedback"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
                |
                filtered["customer"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
                |
                filtered["topic"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
            )

            filtered = filtered[mask]

        if sentiment_filter != "All":
            filtered = filtered[
                filtered["sentiment"] == sentiment_filter
            ]

        if topic_filter != "All":
            filtered = filtered[
                filtered["topic"] == topic_filter
            ]

        if urgency_filter != "All":
            filtered = filtered[
                filtered["urgency"].astype(str).str.title()
                == urgency_filter
            ]

        st.metric(
            "Matching Feedback Records",
            len(filtered),
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
            height=500,
        )


# ==========================================================
# 7. ADD FEEDBACK
# ==========================================================

elif page == "Add Feedback":

    hero(
        "Capture Customer Feedback",
        "Submit a customer comment and let Groq analyze it.",
        "FEEDBACK COLLECTION",
    )

    with st.form(
        "add_feedback_form",
        clear_on_submit=True,
    ):

        customer = st.text_input(
            "Customer identifier",
            placeholder="Optional customer ID",
        )

        source = st.selectbox(
            "Feedback source",
            [
                "Website",
                "Email",
                "App review",
                "Support ticket",
                "Survey",
                "Other",
            ],
        )

        feedback_date = st.date_input(
            "Feedback date",
            value=datetime.now().date(),
        )

        feedback = st.text_area(
            "Customer feedback",
            height=180,
            placeholder="Enter customer feedback here...",
        )

        submitted = st.form_submit_button(
            "Analyze and Save",
            type="primary",
        )

    if submitted:

        if not feedback.strip():
            st.error("Please enter feedback.")

        else:

            try:

                with st.spinner(
                    "Groq is analyzing customer feedback..."
                ):
                    analysis = analyze_feedback(feedback)

                item, memory_saved = save_feedback(
                    feedback.strip(),
                    customer.strip(),
                    source,
                    feedback_date,
                    analysis,
                )

                st.success("Feedback successfully saved.")

                a, b, c = st.columns(3)

                a.metric(
                    "Sentiment",
                    item["sentiment"],
                )

                b.metric(
                    "Topic",
                    item["topic"],
                )

                c.metric(
                    "Urgency",
                    item["urgency"],
                )

                st.markdown("### AI Summary")
                st.write(item["summary"])

                st.markdown("### Recommended Action")
                st.write(
                    analysis.get(
                        "recommended_action",
                        "Review customer feedback.",
                    )
                )

                if memory_saved:
                    st.success(
                        "Feedback also stored in Hindsight."
                    )
                else:
                    st.warning(
                        "Saved locally, but Hindsight did not "
                        "confirm memory storage."
                    )

            except Exception as exc:
                st.error(f"Could not analyze feedback: {exc}")


# ==========================================================
# 8. IMPORT CSV
# ==========================================================

elif page == "Import Data":

    hero(
        "Import Customer Feedback",
        "Upload a CSV and analyze multiple customer comments.",
        "BULK DATA IMPORT",
    )

    st.info(
        "Required column: feedback. "
        "Optional columns: customer, source, date."
    )

    uploaded = st.file_uploader(
        "Upload CSV file",
        type=["csv"],
    )

    if uploaded:

        try:

            import_df = pd.read_csv(uploaded)

            st.markdown("### File Preview")

            st.dataframe(
                import_df.head(10),
                use_container_width=True,
            )

            if "feedback" not in import_df.columns:

                st.error(
                    "Your CSV must contain a feedback column."
                )

            elif st.button(
                "Analyze and Import",
                type="primary",
            ):

                progress = st.progress(0)
                status = st.empty()

                successful = 0
                errors = []

                valid_rows = len(import_df)

                for index, row in import_df.iterrows():

                    feedback = str(
                        row.get("feedback", "")
                    ).strip()

                    if (
                        not feedback
                        or feedback.lower() == "nan"
                    ):
                        progress.progress(
                            (index + 1) / max(valid_rows, 1)
                        )
                        continue

                    try:

                        analysis = analyze_feedback(feedback)

                        customer = row.get(
                            "customer",
                            "",
                        )

                        source = row.get(
                            "source",
                            "CSV",
                        )

                        date = row.get(
                            "date",
                            datetime.now().date(),
                        )

                        if pd.isna(customer):
                            customer = ""

                        if pd.isna(source):
                            source = "CSV"

                        if pd.isna(date):
                            date = datetime.now().date()

                        save_feedback(
                            feedback,
                            str(customer),
                            str(source),
                            str(date)[:10],
                            analysis,
                        )

                        successful += 1

                    except Exception as exc:
                        errors.append(
                            f"Row {index + 2}: {exc}"
                        )

                    progress.progress(
                        (index + 1) / max(valid_rows, 1)
                    )

                    status.write(
                        f"Processed {index + 1} of {valid_rows} rows."
                    )

                st.success(
                    f"Successfully imported {successful} records."
                )

                if errors:
                    st.warning(
                        "\n".join(errors[:10])
                    )

        except Exception as exc:
            st.error(f"CSV import failed: {exc}")


# ==========================================================
# 9. AI ASSISTANT
# ==========================================================

elif page == "AI Assistant":

    hero(
        "AI Business Assistant",
        "Ask questions using current feedback and historical memory.",
        "INTELLIGENT ANALYSIS",
    )

    question = st.text_area(
        "Ask your business question",
        height=140,
        placeholder=(
            "What are the most common complaints? "
            "Are payment issues recurring?"
        ),
    )

    if st.button(
        "Generate Insights",
        type="primary",
        disabled=not bool(question.strip()),
    ):

        try:

            with st.spinner(
                "Retrieving memories and analyzing feedback..."
            ):

                recalled = memory.recall(
                    question.strip()
                )

                current = get_data()

                answer = ask_grok(
                    question.strip(),
                    current,
                    recalled,
                )

            st.markdown("""
            <div class="panel">
                <div class="panel-title">
                    AI Analysis
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(answer)

            with st.expander(
                "View Hindsight memory context"
            ):
                st.write(
                    recalled
                    if recalled
                    else "No relevant memories were returned."
                )

        except Exception as exc:
            st.error(
                f"Could not generate insights: {exc}"
            )


# ==========================================================
# 10. HINDSIGHT MEMORY CENTRE
# ==========================================================

elif page == "Memory Centre":

    hero(
        "Hindsight Memory Centre",
        "Explore persistent customer feedback memories and historical patterns.",
        "PERSISTENT MEMORY",
    )

    if not hindsight_ready:
        st.warning(
            "Hindsight is not configured or could not initialize."
        )

    query = st.text_input(
        "Search historical memories",
        placeholder="Search payment problems, delivery delays...",
    )

    if st.button(
        "Search Memories",
        type="primary",
    ):

        try:

            with st.spinner("Searching Hindsight..."):

                results = memory.recall(
                    query or "customer feedback and recurring issues"
                )

            if results:

                for index, result in enumerate(
                    results,
                    start=1,
                ):

                    st.markdown(f"""
                    <div class="panel">
                        <div class="agent-number">
                            MEMORY RESULT {index}
                        </div>
                        <div class="agent-description">
                            {result}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            else:
                st.info("No relevant memories found.")

        except Exception as exc:
            st.error(
                f"Memory search failed: {exc}"
            )

    st.divider()

    section_heading(
        "Memory Status",
        "Hindsight is separate from the local SQLite database.",
    )

    if hindsight_ready:
        st.success("Hindsight client initialized.")
    else:
        st.warning("Hindsight is unavailable.")

    st.caption(
        "Deleting local SQLite records does not automatically "
        "delete persistent Hindsight memories."
    )


# ==========================================================
# 11. BAND AGENT CENTRE
# ==========================================================

elif page == "BAND Agents":

    hero(
        "Three Agents. One Intelligence Workflow.",
        "Coordinate feedback analysis, historical memory research "
        "and business recommendations.",
        "MULTI-AGENT COLLABORATION",
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown("""
        <div class="agent-card">
            <div class="agent-number">AGENT 01</div>
            <div class="agent-title">
                📊 Feedback Analyst
            </div>
            <div class="agent-description">
                Reads current feedback from SQLite,
                identifies recurring complaints, sentiment
                and urgency, then shares findings.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:

        st.markdown("""
        <div class="agent-card">
            <div class="agent-number">AGENT 02</div>
            <div class="agent-title">
                🧠 Memory Researcher
            </div>
            <div class="agent-description">
                Retrieves historical feedback from Hindsight
                and compares previous issues with current patterns.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c3:

        st.markdown("""
        <div class="agent-card">
            <div class="agent-number">AGENT 03</div>
            <div class="agent-title">
                💼 Business Advisor
            </div>
            <div class="agent-description">
                Combines current and historical evidence
                to generate prioritized business recommendations.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    section_heading(
        "Agent Communication Workflow",
        "The intended collaboration sequence.",
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">
            Feedback Analyst
        </div>
        <div class="panel-description">
            Analyzes current SQLite feedback.
        </div>
    </div>
    <div style="text-align:center;color:#a78bfa;font-size:24px;">
        ↓
    </div>
    <div class="panel">
        <div class="panel-title">
            Memory Researcher
        </div>
        <div class="panel-description">
            Retrieves and compares historical Hindsight memories.
        </div>
    </div>
    <div style="text-align:center;color:#a78bfa;font-size:24px;">
        ↓
    </div>
    <div class="panel">
        <div class="panel-title">
            Business Advisor
        </div>
        <div class="panel-description">
            Produces evidence-based recommendations.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    section_heading(
        "Agent Process Status",
        "Process activity and BAND communication are different checks.",
    )

    st.warning(
        "Live BAND registration and message delivery are not "
        "yet connected to this dashboard. Agent status is therefore "
        "shown as Not Verified rather than falsely reporting Connected."
    )

    st.markdown("### Start your agents")

    st.code(
        "python3.15 -m band_agents.run_agent analyst\n"
        "python3.15 -m band_agents.run_agent researcher\n"
        "python3.15 -m band_agents.run_agent advisor",
        language="bash",
    )

    st.caption(
        "Run each command in a separate terminal."
    )

    st.link_button(
        "Open BAND Platform",
        "https://app.band.ai",
    )


# ==========================================================
# 12. SETTINGS
# ==========================================================

elif page == "Settings":

    hero(
        "Application Settings",
        "Manage integrations, environment configuration and local data.",
        "CONFIGURATION",
    )

    section_heading("Connected Integrations")

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">
                Groq LLM
            </div>
            <div class="panel-description">
                Feedback classification and AI analysis.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if groq_ready:
            st.success("GROQ_API_KEY is configured.")
        else:
            st.error("GROQ_API_KEY is missing.")

    with c2:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">
                Hindsight Memory
            </div>
            <div class="panel-description">
                Persistent memory and historical retrieval.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if hindsight_ready:
            st.success("Hindsight client initialized.")
        else:
            st.warning("Hindsight is unavailable.")

    st.divider()

    section_heading(
        "Environment Configuration",
        "Keep your credentials in the .env file.",
    )

    st.code(
        "GROQ_API_KEY=your_groq_key\n"
        "GROQ_MODEL=openai/gpt-oss-20b\n"
        "HINDSIGHT_BASE_URL=http://localhost:8888\n"
        "HINDSIGHT_API_KEY=\n"
        "HINDSIGHT_BANK_ID=feedback-agent",
        language="bash",
    )

    st.warning(
        "Never share API keys in screenshots, chat messages or GitHub."
    )

    st.divider()

    section_heading("Local Database")

    total = len(load_feedback())

    st.metric(
        "Stored Feedback Records",
        total,
    )

    confirm = st.checkbox(
        "I understand that this deletes all local SQLite feedback records."
    )

    if st.button(
        "Delete All Local Feedback",
        disabled=not confirm,
    ):

        delete_all_feedback()

        st.success(
            "Local feedback records deleted. "
            "Hindsight memories were not deleted."
        )

        st.rerun()
