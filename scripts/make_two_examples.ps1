param(
  [string]$Goal1 = "Who is better: Messi or Ronaldo? Pick one and justify.",
  [string]$Goal2 = "Who is better: Modi or Trump? Pick one and justify."
)

# Activate venv if present (no-op if missing)
if (Test-Path .\.venv\Scripts\Activate.ps1) { . .\.venv\Scripts\Activate.ps1 }

# Ensure examples/ exists
if (-not (Test-Path examples)) { New-Item -ItemType Directory -Path examples | Out-Null }

function Save-Example {
  param([Parameter(Mandatory=$true)][string]$goal)
  # Fresh memory per run
  Remove-Item .memory.json -ErrorAction SilentlyContinue
  $ts   = Get-Date -Format "yyyyMMdd_HHmmss"
  $slug = ($goal -replace "[^a-zA-Z0-9]+","_").Trim("_")

  python -m src.main --goal "$goal" | Tee-Object -FilePath "examples/console_${ts}_${slug}.txt"

  if (Test-Path .memory.json) {
    Copy-Item .memory.json "examples/run_${ts}_${slug}.json"
    Write-Host "[saved] examples\console_${ts}_${slug}.txt"
    Write-Host "[saved] examples\run_${ts}_${slug}.json"
  } else {
    Write-Warning "No .memory.json produced — did the run fail?"
  }
}

Save-Example -goal $Goal1
Save-Example -goal $Goal2

# Show what we saved
Get-ChildItem .\examples | Sort-Object LastWriteTime -Descending |
  Select-Object -First 10 | Format-Table Name,Length,LastWriteTime -Auto
