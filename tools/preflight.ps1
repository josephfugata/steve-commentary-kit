# The Windows half of tools/preflight.sh, which calls it. The same limits. Exit 1 = do not start.
param([string]$Job = 'unnamed job')
$bad = @(); $os = Get-CimInstance Win32_OperatingSystem; $cpu = @(Get-CimInstance Win32_Processor)
$ram = [math]::Round($os.TotalVisibleMemorySize / 1MB); $free = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
$load = [math]::Round(($cpu | Measure-Object LoadPercentage -Average).Average)
$disk = [math]::Floor((Get-Item -LiteralPath (Get-Location).Path).PSDrive.Free / 1GB)
$bat = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue | Select-Object -First 1
$power = if (-not $bat) { 'mains' } elseif ($bat.BatteryStatus -eq 1) { "battery $($bat.EstimatedChargeRemaining)%" } else { "plugged in $($bat.EstimatedChargeRemaining)%" }
$shells = '^(bash|sh|cmd|powershell|pwsh|claude|Claude)\.exe$'
$heavy = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -notmatch $shells -and ($_.Name -match '^(ffmpeg|yt-dlp|chrome-headless-shell|remotion)\.exe$' -or
  $_.CommandLine -match 'remotion(\.js|-cli\.js)?"? +(render|still)|read_episode\.py"? +--worker|voice_words\.py|npm-cli\.js"? +(ci|install)') })
"preflight: $Job"
"  device : $($cpu[0].Name.Trim()), $ram GB RAM"
"  memory : $free GB available, processor $load% busy"
"  disk   : $disk GB free, power: $power"
if ($load -gt 75) { $bad += "the processor is $load% busy with other work" }
if ($heavy.Count) { $bad += "another heavy job is running (one at a time): " + (($heavy | Select-Object -First 4 | ForEach-Object { "$($_.Name) $($_.ProcessId)" }) -join ', ') }
if ($free -lt 2.5) { $bad += 'under 2.5 GB memory available' }
if ($disk -lt 10) { $bad += 'under 10 GB free disk' }
if ($bat -and $bat.BatteryStatus -eq 1 -and $bat.EstimatedChargeRemaining -lt 30) { $bad += 'on battery under 30%' }
$bad | ForEach-Object { "  BLOCK  : $_" }
if ($bad.Count) { '  DO NOT START'; exit 1 } else { '  OK to start'; exit 0 }
