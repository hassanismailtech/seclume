$ErrorActionPreference = 'Stop'
$verifyRoot = Split-Path -Parent $PSScriptRoot
& uv run --project (Join-Path $verifyRoot 'backend') python (Join-Path $PSScriptRoot 'local_verify.py') @args
exit $LASTEXITCODE
