<#
.SYNOPSIS
PowerShell runner for standalone skill repository aut-bash-shell-defensive-scripting.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aut-bash-shell-defensive-scripting'
)

$ErrorActionPreference = 'Stop'
$SkillId = '226'
$SkillSlug = 'aut-bash-shell-defensive-scripting'
$RepoUrl = 'https://github.com/vbc-official/aut-bash-shell-defensive-scripting.git'

$RequiredInputs = @(
    @{ Field = 'Script Purpose & Target Environment'; Detail = 'Description of the automation task, target OS/distro (Ubuntu, Alpine, macOS), and minimum Bash version (4.x or 5.x).' },
    @{ Field = 'CLI Arguments & Flags'; Detail = 'Required positional arguments, optional flags, default values, and `--dry-run` or `--verbose` behavior.' },
    @{ Field = 'External Dependencies'; Detail = 'Commands the script invokes (such as `curl`, `jq`, `rsync`, or `tar`) that must be verified at startup.' },
    @{ Field = 'Failure & Cleanup Policy'; Detail = 'Expected exit codes, temporary artifact paths, and rollback or notification actions on non-zero exit.' }
)
$Checklist = @(
    'Executable Bash script with `#!/usr/bin/env bash` and `set -euo pipefail` enabled.',
    'Pre-flight dependency check and structured `usage()` help output.',
    'Guaranteed `mktemp` + `trap cleanup EXIT` resource teardown.',
    'Zero warnings from `shellcheck` and verified execution on paths containing spaces.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Defensive Bash Scripting with Strict Mode and Safe Quoting'
            Category = 'Workflow Automation & Scripting'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
