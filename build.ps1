$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$group = '25120382_25120375_25120370'
python network.py
if ($LASTEXITCODE) { throw 'Network validation failed' }
New-Item -ItemType Directory -Path build -Force | Out-Null
if (Test-Path 'build\texcache') { $env:TECTONIC_CACHE_DIR = (Resolve-Path 'build\texcache').Path }
$compiler = Get-Command tectonic -ErrorAction SilentlyContinue
$selection = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\selected-framework'
if ($compiler) { $exe = $compiler.Source }
elseif (Test-Path $selection) { $exe = Join-Path (Get-Content $selection -Raw).Trim() 'dependencies\native\tectonic\tectonic.exe' }
if ($exe -and (Test-Path $exe)) {
    & $exe --keep-logs --outdir build Report.tex
    if ($LASTEXITCODE) { throw 'Tectonic failed' }
} else {
    foreach ($pass in 1,2) {
        xelatex -halt-on-error -output-directory=build Report.tex
        if ($LASTEXITCODE) { throw 'XeLaTeX failed' }
    }
}
Copy-Item -LiteralPath 'build\Report.pdf' -Destination "$group\Report.pdf"
Get-Item "$group\Report.pdf" | Select-Object Name,Length
