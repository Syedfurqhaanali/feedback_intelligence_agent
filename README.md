# Feedback Intelligence Agent — v3 with BAND

A Streamlit feedback intelligence app using **Groq** for analysis, **Hindsight** for persistent long-term memory, and **BAND** for live multi-agent collaboration.

## What is included

- Add feedback manually and import CSV files.
- Analyze sentiment, topic, urgency, summary, issue, and recommended action with Groq.
- Store feedback locally in SQLite.
- Retain and recall feedback memories through Hindsight.
- Ask questions using current SQLite records plus recalled Hindsight context.
- Three independently registered BAND agents that collaborate in a BAND room:
  1. **Feedback Analyst** reads current SQLite feedback and identifies patterns.
  2. **Memory Researcher** searches Hindsight for related historical findings.
  3. **Business Advisor** combines current and historical evidence into a prioritized action.

BAND is the collaboration layer, not the LLM provider or memory database. Each agent runs as its own process and has its own BAND identity and API key. Agents hand work to each other through BAND room @mentions. Hindsight remains the persistent memory system.

## Important: Python version

Use **Python 3.11–3.13** for the current BAND Python SDK. Python 3.12 is recommended. The SDK package is `band-sdk`; Python imports use `band`.

## 1. Extract and install (Ubuntu/Linux)

```bash
unzip feedback_intelligence_agent_v3_band.zip
cd feedback_intelligence_agent_v3_band
python3 --version
python3 -m pip install -r requirements.txt
cp .env.example .env
nano .env
```

Add your own Groq key and Hindsight credentials. Do not paste keys into chat or commit `.env`.

## 2. Configure Hindsight

Start your Hindsight server or use your Hindsight Cloud endpoint and API key. Set:

```env
HINDSIGHT_BASE_URL=http://localhost:8888
HINDSIGHT_API_KEY=
HINDSIGHT_BANK_ID=feedback-agent
```

For Cloud, replace the base URL and add the Cloud API key. Check the Hindsight service status before testing memory recall.

## 3. Start the Streamlit app

```bash
python3 -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501). Add/import feedback first so the analyst has real records to inspect.

## 4. Register the three project agents in BAND

1. Sign in at https://app.band.ai.
2. Open **Agents** and choose **Connect remote agent**.
3. Register three separate agents. Use these names and descriptions:
   - **Feedback Analyst** — `Analyzes current customer feedback and identifies recurring issues from the local project database.`
   - **Memory Researcher** — `Retrieves and compares historical customer feedback patterns stored in Hindsight memory.`
   - **Business Advisor** — `Turns current feedback findings and historical memory into evidence-based business recommendations.`
4. Copy each agent's **agent ID** and **API key** when BAND displays them. Keys may only be shown once; store them securely.
5. Copy each agent's exact handle from its profile.
6. Copy the example config and edit it:

```bash
cp agent_config.example.yaml agent_config.yaml
nano agent_config.yaml
```

Replace all placeholder IDs and keys. Then set the exact handles in `.env`:

```env
BAND_ANALYST_HANDLE=@yourname/feedback-analyst
BAND_RESEARCHER_HANDLE=@yourname/memory-researcher
BAND_ADVISOR_HANDLE=@yourname/business-advisor
```

The handle format must match the exact handles shown by BAND. Restart the agents after editing credentials.

## 5. Start all three BAND agents

Open **three separate terminal windows** in the project folder. Run one command in each terminal and leave all three processes running:

Terminal 1:
```bash
python3 -m band_agents.run_agent analyst
```
Terminal 2:
```bash
python3 -m band_agents.run_agent researcher
```
Terminal 3:
```bash
python3 -m band_agents.run_agent advisor
```

A successful connection should be logged by the BAND SDK. If a process exits with an authentication or configuration error, verify the matching agent ID/API key and the BAND account setup.

## 6. Run the collaboration demo

1. Open **Chats** in BAND and create a room.
2. Add all three registered project agents as participants.
3. Mention the Feedback Analyst with a request such as:

`@yourname/feedback-analyst Analyze the recurring customer problems in our current feedback database. Use actual records, then hand your findings to the Memory Researcher for historical comparison.`

4. Watch the analyst @mention the Memory Researcher.
5. Watch the researcher call its Hindsight search tool and @mention the Business Advisor with the comparison.
6. The Business Advisor produces a prioritized recommendation grounded in both current feedback and retrieved memory.

Use the room's event log as evidence in the hackathon demo. The BAND collaboration is meaningful because each next stage depends on the previous agent's handoff; the agents are separate BAND identities and processes, not one process switching personas.

## 7. Demo the Hindsight learning loop

- Import an initial batch of feedback and verify it is retained in Hindsight.
- Later, import a second batch about a similar issue.
- Ask the agents to compare the new findings with historical memory.
- Show that the Memory Researcher retrieves the earlier pattern and the Advisor uses it in the recommendation.

Hindsight memory is retrieval/context, not model fine-tuning. The model weights are not retrained by storing memories.

## Troubleshooting

- `ModuleNotFoundError: groq`: run `python3 -m pip install -r requirements.txt`.
- BAND import/version issue: confirm Python is 3.11–3.13, then reinstall `band-sdk[langgraph]` from requirements.
- BAND authentication failure: check that each `agent_config.yaml` block uses the correct matching ID and agent API key.
- Agent does not hand off: confirm the exact @handles in `.env` and make sure the target agent is running and present in the room.
- No Hindsight memories: check Hindsight URL/API key and verify the Streamlit app reports Hindsight as configured; memory recall cannot invent missing history.
- Groq 401/403/rate limit: verify your Groq key, model access, credits, and limits in the Groq console.

## Security

Never commit `.env`, `agent_config.yaml`, or local database files. The previous archive contained a populated `.env`; this upgraded archive deliberately excludes it. Rotate any Groq or Hindsight credential that was included in a shared/uploaded archive, and place newly generated credentials only in your local `.env`.

## Technical references

- BAND overview and SDK: https://docs.band.ai/quickstart
- BAND Python SDK architecture: https://docs.band.ai/advanced/sdk-architecture
- BAND hackathon guide and meaningful collaboration criteria: https://www.band.ai/guides/hacker-guide
