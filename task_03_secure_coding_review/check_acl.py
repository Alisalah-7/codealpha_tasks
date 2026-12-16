"""Inspect only the ACLs of a newly initialized disposable Windows inventory."""
import os
from pathlib import Path
import subprocess
import tempfile
from src.storage import initialize, inventory

CHECK = r"""
$ErrorActionPreference = 'Stop'
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$trusted = @($user, 'S-1-5-18', 'S-1-5-32-544')
foreach ($name in @('.codealpha-loans', '.codealpha-loans/inventory.db')) {
    $acl = (Get-Item -LiteralPath $name).GetAccessControl()
    $rules = $acl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
    $allowed = @($rules | Where-Object AccessControlType -eq Allow)
    if ($user -notin $allowed.IdentityReference.Value) { throw 'Missing user grant' }
    foreach ($rule in $allowed) {
        if ($rule.IdentityReference.Value -notin $trusted) { throw 'Unexpected grant' }
    }
    Write-Output "PASS $name | user grant present | only user, SYSTEM or Administrators allowed"
}
"""

if __name__ == '__main__':
    if os.name != 'nt':
        raise SystemExit('Windows only')
    with tempfile.TemporaryDirectory() as home:
        initialize(home)
        if len(inventory(home)) != 3:
            raise RuntimeError('Readback failed')
        shell = Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
        subprocess.run([shell, '-NoProfile', '-NonInteractive', '-Command', CHECK],
                       cwd=home, check=True)
