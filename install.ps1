<#
.SYNOPSIS
  Install ERA Mini Lite into a project folder (Windows).
.DESCRIPTION
  Run it from the unpacked package folder. It copies the package files into the target
  project without overwriting anything (an existing file is reported as "skipped"), puts
  LICENSE and NOTICE.md in docs/era-mini-lite/, then links .claude/skills/<skill> and
  .agents/skills/<skill> to the one real copy in skills/<skill> with directory junctions
  (no admin rights needed). It never deletes anything, needs no network and changes no
  machine-wide settings. Running it again is safe. -WhatIf shows what would happen.
.PARAMETER Target
  The project folder. Default: the current folder.
.EXAMPLE
  .\install.ps1 -Target ..\my-project
.EXAMPLE
  .\install.ps1 -Target ..\my-project -WhatIf
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param([string]$Target = (Get-Location).Path)

$ErrorActionPreference = 'Stop'
$Dry = [bool]$WhatIfPreference
$WhatIfPreference = $false   # this script prints its own dry-run lines
$Source = $PSScriptRoot
$Warnings = 0

# Files copied as they are (package path = project path).
$Plain = @('AGENTS.md', 'CLAUDE.md', 'TASKS.md', 'IDEA_INBOX.md',
    '.claude/agents/reviewer.md', 'docs/CODEX_REVIEW.md', 'docs/vi/AGENTS.vi.md',
    '_playground/.gitkeep', '_scratch/.gitkeep')
# Files that keep the project's own copy; missing lines are printed instead.
$Merged = @('.gitignore', '.gitattributes')
# Package path -> project path (the project may have its own LICENSE).
$Moved = [ordered]@{ 'LICENSE' = 'docs/era-mini-lite/LICENSE'; 'NOTICE.md' = 'docs/era-mini-lite/NOTICE.md' }

function Say([string]$Tag, [string]$Text) { Write-Output ('{0,-8} {1}' -f $Tag, $Text) }

function Get-FullPath([string]$Path) {
    $p = $Path -replace '^\\\\\?\\', ''
    return [IO.Path]::GetFullPath($p).TrimEnd('\')
}

function Get-RealPath([string]$Path) {
    # Follow every junction or symlink in the path (32 at most), so a link into the package is seen.
    $full = [IO.Path]::GetFullPath(($Path -replace '^\\\\\?\\', ''))
    for ($hop = 0; $hop -lt 32; $hop++) {
        $next = $null
        $probe = $full
        while ($probe -and -not $next) {
            $item = Get-Item -LiteralPath $probe -Force -ErrorAction SilentlyContinue
            $to = $null
            if ($item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { $to = @($item.Target)[0] }
            if ($to) {
                $to = $to -replace '^\\\\\?\\', ''
                if (-not [IO.Path]::IsPathRooted($to)) { $to = Join-Path (Split-Path -Parent $probe) $to }
                $rest = $full.Substring($probe.TrimEnd('\').Length).TrimStart('\')
                $next = [IO.Path]::GetFullPath([IO.Path]::Combine($to, $rest))
            }
            $probe = [IO.Path]::GetDirectoryName($probe)
        }
        if (-not $next) { break }
        $full = $next
    }
    return $full.TrimEnd('\')
}

function Add-ParentFolder([string]$Path) {
    $dir = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
}

function Copy-PackageFile([string]$From, [string]$To) {
    $src = Join-Path $Source $From
    $dst = Join-Path $Target $To
    if (Test-Path -LiteralPath $dst) { Say 'skipped' "$To (already exists)"; return }
    if ($Dry) { Say 'would' "copy $To"; return }
    Add-ParentFolder $dst
    Copy-Item -LiteralPath $src -Destination $dst
    Say 'copied' $To
}

function Merge-PackageFile([string]$Rel) {
    $dst = Join-Path $Target $Rel
    if (-not (Test-Path -LiteralPath $dst)) { Copy-PackageFile $Rel $Rel; return }
    $have = @(Get-Content -LiteralPath $dst)
    $missing = @(Get-Content -LiteralPath (Join-Path $Source $Rel) |
        Where-Object { $_.Trim() -ne '' -and $have -cnotcontains $_ })
    if ($missing.Count -eq 0) { Say 'ok' "$Rel (has every line it needs)"; return }
    Say 'check' "$Rel already exists and was not changed; add these lines yourself:"
    foreach ($line in $missing) { Write-Output "           $line" }
}

function Add-SkillLink([string]$Tool, [string]$Name) {
    $rel = "$Tool/skills/$Name"
    $link = Join-Path $Target $rel
    $real = Join-Path $Target "skills\$Name"
    $item = Get-Item -LiteralPath $link -Force -ErrorAction SilentlyContinue
    if ($item) {
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            $now = @($item.Target)[0]
            if ($now -and ((Get-FullPath $now) -ieq (Get-FullPath $real))) { Say 'ok' "$rel (already linked)"; return }
            Say 'warning' "$rel is a link to $now; left as it is"
        } else {
            Say 'warning' "$rel is a real folder or file; left as it is (delete it yourself, then run again, to use one copy)"
        }
        $script:Warnings++
        return
    }
    if ($Dry) { Say 'would' "link $rel -> skills/$Name"; return }
    Add-ParentFolder $link
    New-Item -ItemType Junction -Path $link -Value $real | Out-Null
    Say 'linked' "$rel -> skills/$Name"
}

if (-not (Test-Path -LiteralPath $Target -PathType Container)) { throw "Target folder not found: $Target" }
$Target = (Resolve-Path -LiteralPath $Target).ProviderPath
$realTarget = Get-RealPath $Target
$realSource = Get-RealPath $Source
$sameFolder = $realTarget -ieq $realSource
if ($realTarget.StartsWith($realSource + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'The target is inside the package folder; give your project folder instead.'
}
if ($Dry) { Write-Output 'Dry run: nothing will be written.' }
Write-Output "ERA Mini Lite -> $Target"

if ($sameFolder) {
    Say 'note' 'target is the package folder itself: no files copied, only links made'
} else {
    foreach ($rel in $Plain) { Copy-PackageFile $rel $rel }
    foreach ($tpl in Get-ChildItem -LiteralPath (Join-Path $Source 'templates') -Filter '*.md' -File) {
        Copy-PackageFile "templates/$($tpl.Name)" "templates/$($tpl.Name)"
    }
    $skillRoot = Join-Path $Source 'skills'
    foreach ($f in Get-ChildItem -LiteralPath $skillRoot -Recurse -File -Force) {
        $rel = 'skills/' + $f.FullName.Substring($skillRoot.Length + 1).Replace('\', '/')
        if ($rel -match '(^|/)(__pycache__|\.pytest_cache)/') { continue }
        Copy-PackageFile $rel $rel
    }
    foreach ($key in $Moved.Keys) { Copy-PackageFile $key $Moved[$key] }
    foreach ($rel in $Merged) { Merge-PackageFile $rel }
}

foreach ($skill in Get-ChildItem -LiteralPath (Join-Path $Source 'skills') -Directory) {
    foreach ($tool in '.claude', '.agents') { Add-SkillLink $tool $skill.Name }
}

Write-Output ''
if ($Dry) { Write-Output 'Dry run finished: nothing was written.' }
if ($Warnings -gt 0) { Write-Output "$Warnings warning(s) above: those paths were left untouched." }
if ($sameFolder) { Write-Output 'Links were made inside the package only. To install into a project, run again with -Target <project folder>.'; exit 0 }
Write-Output 'Done. Restart your AI tool so it sees the skills, then ask it:'
Write-Output '  "Where do markdown drafts go in this project?"'
Write-Output 'The answer should be _scratch/ (AGENTS.md section 5, Rule 2).'
