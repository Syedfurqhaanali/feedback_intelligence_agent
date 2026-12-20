# Setup Notes (2026-12-19)

## Environment
- Python: `3.12.10` (`py -3.12`), installed via `py install -y 3.12`
  - Path: `C:\Users\syedf\AppData\Local\Python\pythoncore-3.12-64\python.exe`
- Installed directly into Python 3.12 (no `.venv`, because Windows blocks writes under `C:\Users\syedf\Music\...`):
  - `requirements.txt` packages + `plotly==7.2.0` (imported by `app.py`, missing from `requirements.txt`)
  - Key versions: `streamlit 1.68.0`, `pandas 3.1.2`, `plotly 7.2.0`, `python-dotenv 1.2.4`, `groq 1.7.0`, `hindsight-client 1.3.3`, `band-sdk[langgraph] 9.3.1`, `langchain-groq 1.2.1`, `langgraph 1.3.5`, `certifi 2026.11.20`

## Fixes & Known Issues
1. **BAND WebSocket SSL fix (required on this machine):**
   Windows default cert store fails TLS verification for `app.band.ai` (`certificate has expired`).
   Set `SSL_CERT_FILE` to `certifi`'s CA bundle before starting the BAND agents (keeps full TLS verification on):
   ```powershell
   $env:SSL_CERT_FILE = "C:\Users\syedf\AppData\Local\Python\pythoncore-3.12-64\Lib\site-packages\certifi\cacert.pem"
   ```
   Verified: cert is valid until `Feb 15 19:13:22 2027 GMT`, all 3 agents connect cleanly.
2. **Controlled Folder Access on `Music`:**
   Reads from `data/feedback.db` (30 rows) and `init_db()` work, but creating `.venv` or writing SQLite tables under `C:\Users\syedf\Music\...` fails. Move the project folder outside `Music` (e.g. `C:\Users\syedf\Projects\feedback_intelligence_agent_v3_band`) or allowlist `python.exe` in Windows Security to enable DB writes.
3. **Hindsight not running:**
   `.env` points `HINDSIGHT_BASE_URL` to `http://localhost:8888`, but no server is running there and `docker` is not installed. Start Hindsight or configure Hindsight Cloud in `.env` to enable persistent memory.

## Start Commands
Run `.\start_all.ps1` to open Streamlit and all 3 BAND agents in separate PowerShell windows, or run manually:
```powershell
py -3.12 -m streamlit run app.py --server.port 8501

$env:SSL_CERT_FILE = "C:\Users\syedf\AppData\Local\Python\pythoncore-3.12-64\Lib\site-packages\certifi\cacert.pem"
py -3.12 -u -m band_agents.run_agent analyst
py -3.12 -u -m band_agents.run_agent researcher
py -3.12 -u -m band_agents.run_agent advisor
```
