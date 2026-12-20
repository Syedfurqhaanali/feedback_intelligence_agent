# Starts the Streamlit dashboard and all 3 BAND agents in separate PowerShell windows.
# Uses certifi's CA bundle so BAND WebSocket TLS verification succeeds on Windows.

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$CertFile = py -3.12 -c "import certifi; print(certifi.where())"

Write-Host "Using project directory: $ProjectDir"
Write-Host "Using SSL_CERT_FILE: $CertFile"

$jobs = @(
    @{ Title = "Streamlit App";    Cmd = "Set-Location '$ProjectDir'; py -3.12 -m streamlit run app.py --server.port 8501" },
    @{ Title = "BAND Analyst";     Cmd = "Set-Location '$ProjectDir'; `$env:SSL_CERT_FILE='$CertFile'; py -3.12 -u -m band_agents.run_agent analyst" },
    @{ Title = "BAND Researcher";  Cmd = "Set-Location '$ProjectDir'; `$env:SSL_CERT_FILE='$CertFile'; py -3.12 -u -m band_agents.run_agent researcher" },
    @{ Title = "BAND Advisor";     Cmd = "Set-Location '$ProjectDir'; `$env:SSL_CERT_FILE='$CertFile'; py -3.12 -u -m band_agents.run_agent advisor" }
)

foreach ($j in $jobs) {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='$($j.Title)'; $($j.Cmd)"
    Write-Host "Launched: $($j.Title)"
}

Write-Host "All services launched. Dashboard: http://localhost:8501"
