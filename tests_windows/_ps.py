"""PowerShell from the Windows tests."""
import json
import os
import subprocess


def _env():
    """Windows PowerShell with its own module path. Started from a pwsh shell (the Windows workflow), it inherits pwsh's
    PSModulePath and can't load Microsoft.PowerShell.Security, so Get-AuthenticodeSignature fails to load."""
    env = dict(os.environ)
    env.pop("PSModulePath", None)
    return env


def ps(script):
    p = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=300,
                       env=_env())
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def ps_json(script):
    code, out, err = ps(f"{script} | ConvertTo-Json -Depth 4")
    assert code == 0, err
    data = json.loads(out) if out else []
    return data if isinstance(data, list) else [data]
