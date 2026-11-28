<#
  月笔记 · 一键发布
  同步语雀 → 构建 dist → 推送 dist 到 gh-pages 分支（GitHub Pages 从该分支发布）

  用法：
    .\publish.ps1                # 同步 + 构建 + 推送
    .\publish.ps1 -NoSync        # 跳过语雀抓取
    .\publish.ps1 -NoPush        # 只构建，不推送
#>
[CmdletBinding()]
param(
  [switch]$NoSync,
  [switch]$NoPush,
  [string]$Remote = 'https://github.com/movon-ava/moon.github.io.git',
  [string]$Branch = 'gh-pages'
)

$ErrorActionPreference = 'Continue'
$proj = $PSScriptRoot
$env:PYTHONUTF8 = '1'

function Find-Python {
  foreach ($c in @('python', 'py')) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
  }
  $bundled = 'C:\Users\weich\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
  if (Test-Path $bundled) { return $bundled }
  throw '找不到 python，请先安装 Python 3 或把 python 加入 PATH'
}

$python = Find-Python
Write-Host "python: $python" -ForegroundColor DarkCyan

# ── 1. 同步语雀 ───────────────────────────────────────────────
if (-not $NoSync) {
  Write-Host "`n[1/3] 同步语雀笔记…" -ForegroundColor Cyan
  Push-Location $proj
  try { & $python 'tools/fetch_yuque.py'; if ($LASTEXITCODE -ne 0) { Write-Host '  ! 同步失败，继续用现有 Markdown' -ForegroundColor Yellow } }
  finally { Pop-Location }
} else {
  Write-Host "`n[1/3] 跳过语雀同步（-NoSync）" -ForegroundColor DarkGray
}

# ── 2. 构建 ───────────────────────────────────────────────────
Write-Host "`n[2/3] 构建静态站点…" -ForegroundColor Cyan
Push-Location $proj
try { & $python 'build.py'; if ($LASTEXITCODE -ne 0) { throw '构建失败' } }
finally { Pop-Location }

if ($NoPush) { Write-Host "`n完成（-NoPush，未推送）。产物在 dist/" -ForegroundColor Green; return }

# ── 3. 发布到 gh-pages ────────────────────────────────────────
Write-Host "`n[3/3] 发布到 $Branch…" -ForegroundColor Cyan
$stage = Join-Path $env:TEMP 'moon-pages-deploy'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory $stage | Out-Null
Copy-Item (Join-Path $proj 'dist\*') $stage -Recurse -Force

Push-Location $stage
try {
  git init -q -b main 2>$null
  git config user.name  'moon'
  git config user.email 'weichaowangan@163.com'
  git add -A 2>$null
  git -c core.autocrlf=false commit -q -m ("发布：月笔记构建产物 " + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
  git remote add origin $Remote
  git push --quiet --force origin "refs/heads/main:refs/heads/$Branch"
  if ($LASTEXITCODE -ne 0) { throw '推送失败：请确认凭据里有该仓库的 Contents 写权限' }
  Write-Host "`n✅ 已发布 → https://movon-ava.github.io/moon.github.io/" -ForegroundColor Green
  Write-Host '   GitHub Pages 约 30~60 秒后生效（缓存可用 Ctrl+F5 强制刷新）' -ForegroundColor DarkGray
}
finally { Pop-Location }