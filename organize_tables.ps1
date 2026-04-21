$tablesDir = ".\data\tables"
$finalDir = Join-Path $tablesDir "final"
$archiveDir = Join-Path $tablesDir "archive"

New-Item -ItemType Directory -Force -Path $finalDir | Out-Null
New-Item -ItemType Directory -Force -Path $archiveDir | Out-Null

# 你最终真正要看的核心表
$finalFiles = @(
    "case_registry.csv",
    "annotations.csv",
    "main_results_v2.csv",
    "summary_target_v2.csv",
    "summary_task_scores_v2.csv",
    "summary_distance_decay_overview_v2.csv",
    "summary_distance_ratio_overview_v2.csv",
    "protocol_findings_v2_cn.csv",
    "representative_cases_v2.csv"
)

# 其余表格都归档
$allCsv = Get-ChildItem $tablesDir -File -Filter *.csv | Where-Object { $_.DirectoryName -eq (Resolve-Path $tablesDir).Path }

foreach ($f in $finalFiles) {
    $src = Join-Path $tablesDir $f
    if (Test-Path $src) {
        Copy-Item $src $finalDir -Force
        Write-Host "[FINAL]   $f"
    } else {
        Write-Host "[MISSING] $f"
    }
}

foreach ($file in $allCsv) {
    if ($finalFiles -notcontains $file.Name) {
        Copy-Item $file.FullName $archiveDir -Force
        Write-Host "[ARCHIVE] $($file.Name)"
    }
}

Write-Host ""
Write-Host "Done."
Write-Host "Final tables:   $finalDir"
Write-Host "Archive tables: $archiveDir"
