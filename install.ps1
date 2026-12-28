<#
.SYNOPSIS
  Install ERA Mini Lite into a project folder (Windows).
.DESCRIPTION
  Run it from the unpacked package folder. It copies the package files into the target
  project without overwriting anything (an existing file is reported as "skipped"), puts
  LICENSE and NOTICE.md in docs/era-mini-lite/, then links .claude/skills/<skill> and
  .agents/skills/<skill> to the one real copy in skills/<skill> with directory junctions
  (no admin rights needed). Each file it copies and each link it makes is written, with the
  file's SHA-256, to docs/era-mini-lite/installed.sha256. Installing never deletes anything,
  needs no network and changes no machine-wide settings. Running it again is safe. -WhatIf
  shows what would happen.
  -Uninstall shows what that record lists; -Uninstall -Apply deletes it: a file only while its
  SHA-256 is unchanged (a file you edited is kept and listed), a link only while it still points
  to skills/<skill> here, then the folders left empty. It never goes into a junction or symlink.
.PARAMETER Target
  The project folder. Default: the current folder.
.EXAMPLE
  .\install.ps1 -Target ..\my-project
.EXAMPLE
  .\install.ps1 -Target ..\my-project -WhatIf
.EXAMPLE
  .\install.ps1 -Target ..\my-project -Uninstall -Apply
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param([string]$Target = (Get-Location).Path, [switch]$Uninstall, [switch]$Apply)

$ErrorActionPreference = 'Stop'
$Dry = [bool]$WhatIfPreference
$WhatIfPreference = $false   # this script prints its own dry-run lines
$Source = $PSScriptRoot
$Warnings = 0
$Record = 'docs/era-mini-lite/installed.sha256'
$Utf8 = New-Object Text.UTF8Encoding($false)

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
    if (Test-InLink $To) { Say 'warning' "$To is inside a link (junction or symlink); left as it is"; $script:Warnings++; return }
    if ($Dry) { Say 'would' "copy $To"; return }
    Add-ParentFolder $dst
    Copy-Item -LiteralPath $src -Destination $dst
    Say 'copied' $To
    Add-Record ((Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLower() + ' ' + $To)
}

function Add-Record([string]$Line) {
    # One line of the install record, which -Uninstall reads (not kept inside the package itself).
    if ($sameFolder) { return }
    $file = Join-Path $Target $Record
    Add-ParentFolder $file
    [IO.File]::AppendAllText($file, $Line + "`n", $Utf8)
}

function Test-InLink([string]$Rel) {
    # True when the project path, or a folder on the way to it, is a junction or symlink.
    $c = $Target
    foreach ($n in $Rel.Split('/')) {
        $c = Join-Path $c $n
        $item = Get-Item -LiteralPath $c -Force -ErrorAction SilentlyContinue
        if (-not $item) { return $false }
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { return $true }
    }
    return $false
}

function Remove-EmptyParents([string]$Rel) {
    $d = $Rel
    while ($d.Contains('/')) {
        $d = $d.Substring(0, $d.LastIndexOf('/'))
        if (Test-InLink $d) { return }
        $x = Join-Path $Target $d
        if (-not (Test-Path -LiteralPath $x -PathType Container)) { continue }
        if (@(Get-ChildItem -LiteralPath $x -Force).Count -gt 0) { return }
        [IO.Directory]::Delete($x)
        Say 'deleted' "$d/ (empty folder)"
    }
}

function Test-Ours([string]$Kind, [string]$Rel) {
    # True when this installer puts that file, or that skill link, there (so a record line cannot name any other file).
    if (-not $Rel -or $Rel.Contains(' ') -or $Rel.Contains('..') -or $Rel.StartsWith('/')) { return $false }
    if ($Kind -eq 'link') {
        if ($Rel -notmatch '^\.(claude|agents)/skills/([^/]+)$') { return $false }
        return (Test-Path -LiteralPath (Join-Path $Source "skills/$($Matches[2])/SKILL.md") -PathType Leaf)
    }
    if (@($Plain + $Merged + @($Moved.Values)) -contains $Rel) { return $true }
    if ($Rel -match '^(templates|skills)/') { return (Test-Path -LiteralPath (Join-Path $Source $Rel) -PathType Leaf) }
    return $false
}

function Remove-Recorded {
    # The other half of the install: only what the record lists, and only while it is still ours.
    Write-Output "ERA Mini Lite: remove from $Target"
    if (-not $Apply) { Write-Output 'Plan only: nothing will be deleted.' }
    if (Test-InLink $Record) { Say 'stop' 'docs/era-mini-lite is a link, or inside one: not followed, nothing was deleted'; exit 1 }
    $file = Join-Path $Target $Record
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
        Say 'note' "no install record $Record here, so nothing was deleted. Installs older than this installer have none: see README, To remove it."
        exit 0
    }
    # only the characters this installer writes: a quote, a wildcard or any other sign stops it
    $lines = @([IO.File]::ReadAllLines($file) | ForEach-Object { $_.TrimEnd("`r") })
    if (@($lines | Where-Object { $_ -cmatch '[^A-Za-z0-9._/ -]' }).Count -gt 0) {
        Say 'stop' "$Record has a line this installer never writes (edited, or from someone else): nothing was deleted"
        exit 1
    }
    $rows = @(foreach ($l in $lines) {
        $q = $l.TrimEnd("`r").Split(' ', 2)
        if ($q.Count -eq 2 -and $q[1]) { [pscustomobject]@{ Key = $q[0]; Rel = $q[1].Replace('\', '/') } }
    })
    $kept = 0; $failed = 0
    foreach ($r in @($rows | Where-Object { $_.Key -eq 'link' }) + @($rows | Where-Object { $_.Key -ne 'link' })) {
        $rel = $r.Rel; $x = Join-Path $Target $rel
        if ($r.Key -eq 'link') {
            if (-not (Test-Ours 'link' $rel)) { Say 'kept' "$rel (not a skill link)"; $kept++; continue }
            if (Test-InLink ($rel.Substring(0, 14))) { Say 'kept' "$rel (inside a link: not followed)"; $kept++; continue }
            $item = Get-Item -LiteralPath $x -Force -ErrorAction SilentlyContinue
            if (-not $item) { continue }
            if (-not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { Say 'kept' "$rel (a real folder or file now)"; $kept++; continue }
            $now = @($item.Target)[0]
            if (-not $now -or (Get-FullPath $now) -ine (Get-FullPath (Join-Path $Target ('skills\' + $rel.Substring(15))))) {
                Say 'kept' "$rel (a link to somewhere else now)"; $kept++; continue
            }
            if (-not $Apply) { Say 'would' "unlink $rel"; continue }
            try { [IO.Directory]::Delete($x); Say 'unlinked' $rel } catch { Say 'error' "$rel could not be unlinked"; $failed++ }
            continue
        }
        if (-not (Test-Ours 'file' $rel)) { Say 'kept' "$rel (not a file this installer puts there)"; $kept++; continue }
        if (Test-InLink $rel) { Say 'kept' "$rel (a link, or inside a link: not followed)"; $kept++; continue }
        if (Test-Path -LiteralPath $x -PathType Container) { Say 'kept' "$rel (a folder now)"; $kept++; continue }
        if (-not (Test-Path -LiteralPath $x -PathType Leaf)) { continue }
        $h = $null
        try { $h = (Get-FileHash -LiteralPath $x -Algorithm SHA256).Hash } catch { }
        if (-not $h) { Say 'kept' "$rel (could not be read)"; $kept++; continue }
        if ($h -ine $r.Key) { Say 'kept' "$rel (changed since the install)"; $kept++; continue }
        if (-not $Apply) { Say 'would' "delete $rel"; continue }
        try { [IO.File]::Delete($x); Say 'deleted' $rel } catch { Say 'error' "$rel could not be deleted"; $failed++ }
    }
    Write-Output ''
    if ($failed -gt 0) { Write-Output "$failed item(s) failed, see the errors above."; exit 1 }
    if (-not $Apply) { Write-Output 'Plan only: nothing was deleted. Run the same command with -Apply to delete.'; exit 0 }
    foreach ($r in $rows) { if (Test-Ours $(if ($r.Key -eq 'link') { 'link' } else { 'file' }) $r.Rel) { Remove-EmptyParents $r.Rel } }
    if ($kept -gt 0) { Write-Output "$kept item(s) kept, listed above: they are yours to keep or delete. The install record stays, so running this again is safe."; exit 0 }
    [IO.File]::Delete($file)
    Say 'deleted' $Record
    Remove-EmptyParents $Record
    Write-Output 'Done. ERA Mini Lite is removed from this project.'
    exit 0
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
    if (Test-InLink "$Tool/skills") { Say 'warning' "$Tool/skills is a link (junction or symlink); $rel left as it is"; $script:Warnings++; return }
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
    Add-Record "link $rel"
}

if ($Apply -and -not $Uninstall) { throw '-Apply goes with -Uninstall.' }
if (-not (Test-Path -LiteralPath $Target -PathType Container)) { throw "Target folder not found: $Target" }
$Target = (Resolve-Path -LiteralPath $Target).ProviderPath
$realTarget = Get-RealPath $Target
$realSource = Get-RealPath $Source
$sameFolder = $realTarget -ieq $realSource
if ($realTarget.StartsWith($realSource + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'The target is inside the package folder; give your project folder instead.'
}
if ($Uninstall) {
    if ($sameFolder) { throw 'The target is the package folder itself; give your project folder instead.' }
    Remove-Recorded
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
