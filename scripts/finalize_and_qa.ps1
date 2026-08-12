param(
  [Parameter(Mandatory = $true)][string]$RawPath,
  [Parameter(Mandatory = $true)][string]$FinalPath
)

$ErrorActionPreference = 'Stop'
$rawResolved = (Resolve-Path -LiteralPath $RawPath).Path
$finalFull = [System.IO.Path]::GetFullPath($FinalPath)
$nullSink = if ($IsWindows -or $env:OS -eq 'Windows_NT') { 'NUL' } else { '/dev/null' }
$finalDirectory = [System.IO.Path]::GetDirectoryName($finalFull)
if (-not (Test-Path -LiteralPath $finalDirectory)) {
  New-Item -ItemType Directory -Path $finalDirectory | Out-Null
}
& ffmpeg -hide_banner -loglevel error -y -i $rawResolved -map 0:v:0 -map 0:a:0 -c:v copy -af 'loudnorm=I=-14:LRA=7:TP=-1.5' -c:a aac -b:a 192k -ar 48000 -movflags +faststart $finalFull
if ($LASTEXITCODE -ne 0) { throw 'ffmpeg finalization failed' }
$probe = & ffprobe -v error -count_frames -show_entries 'format=duration,size:stream=index,codec_name,profile,width,height,r_frame_rate,nb_read_frames,sample_rate,channels' -of json $finalFull
if ($LASTEXITCODE -ne 0) { throw 'ffprobe failed' }
$ErrorActionPreference = 'Continue'
$loudness = (& ffmpeg -hide_banner -i $finalFull -filter_complex 'ebur128=peak=true' -f null $nullSink 2>&1 | Select-String 'I:|LRA:|Peak:' | Select-Object -Last 6) -join [Environment]::NewLine
if ($LASTEXITCODE -ne 0) { throw 'Loudness analysis failed' }
$black = (& ffmpeg -hide_banner -i $finalFull -vf 'blackdetect=d=0.10:pix_th=0.02' -an -f null $nullSink 2>&1 | Select-String 'black_start|black_end') -join [Environment]::NewLine
if ($LASTEXITCODE -ne 0) { throw 'Black-frame analysis failed' }
$ErrorActionPreference = 'Stop'
& ffmpeg -v error -i $finalFull -f null $nullSink
if ($LASTEXITCODE -ne 0) { throw 'Full decode failed' }
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $finalFull).Hash
[ordered]@{ finalPath = $finalFull; sha256 = $hash; probe = ($probe | ConvertFrom-Json); loudnessSummary = $loudness; blackdetectEvents = $black; fullDecodePassed = $true } | ConvertTo-Json -Depth 8
