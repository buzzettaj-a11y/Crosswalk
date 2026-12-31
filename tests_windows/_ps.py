"""PowerShell from the Windows tests."""
import json
import shutil
import subprocess


def shell():
    """pwsh (PowerShell 7) when it's installed, else Windows PowerShell. On the GitHub runner, Windows PowerShell started
    under the workflow's pwsh couldn't load Microsoft.PowerShell.Security, so Get-AuthenticodeSignature failed to load
    even with PSModulePath cleared. pwsh has the same command and loads it."""
    return shutil.which("pwsh") or "powershell"


def ps(script):
    p = subprocess.run([shell(), "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def ps_json(script):
    code, out, err = ps(f"{script} | ConvertTo-Json -Depth 4")
    assert code == 0, err
    data = json.loads(out) if out else []
    return data if isinstance(data, list) else [data]
