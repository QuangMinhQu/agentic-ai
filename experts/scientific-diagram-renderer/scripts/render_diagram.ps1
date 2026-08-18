param(
    [Parameter(Mandatory = $true)]
    [string]$InputFile,

    [Parameter(Mandatory = $true)]
    [string]$OutputDir,

    [ValidateSet("elk", "dagre", "tala")]
    [string]$D2Layout = "elk",

    [int]$Dpi = 300,

    [double]$TargetWidthIn = 6.1,

    [double]$TargetHeightIn = 9.0
)

$ErrorActionPreference = "Stop"

function Require-Command {
    param([string]$Name)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Không tìm thấy lệnh '$Name' trong PATH."
    }
}

$inputPath = (Resolve-Path $InputFile).Path
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$outputPath = (Resolve-Path $OutputDir).Path

$extension = [System.IO.Path]::GetExtension($inputPath).ToLowerInvariant()
$svg = Join-Path $outputPath "figure.svg"
$png = Join-Path $outputPath "figure.png"
$log = Join-Path $outputPath "render.log"

try {
    switch ($extension) {
        ".dot" {
            Require-Command "dot"
            & dot "-Gdpi=$Dpi" "-Gsize=$TargetWidthIn,$TargetHeightIn!" "-Tsvg" $inputPath "-o" $svg 2>&1 |
                Tee-Object -FilePath $log
            if ($LASTEXITCODE -ne 0) {
                throw "Graphviz render SVG thất bại với exit code $LASTEXITCODE."
            }

            & dot "-Gdpi=$Dpi" "-Gsize=$TargetWidthIn,$TargetHeightIn!" "-Tpng" $inputPath "-o" $png 2>&1 |
                Tee-Object -FilePath $log -Append
            if ($LASTEXITCODE -ne 0) {
                throw "Graphviz render PNG thất bại với exit code $LASTEXITCODE."
            }
        }

        ".d2" {
            Require-Command "d2"
            & d2 "--layout" $D2Layout $inputPath $svg 2>&1 |
                Tee-Object -FilePath $log
            if ($LASTEXITCODE -ne 0) {
                throw "D2 render SVG thất bại với exit code $LASTEXITCODE."
            }

            & d2 "--layout" $D2Layout $inputPath $png 2>&1 |
                Tee-Object -FilePath $log -Append
            if ($LASTEXITCODE -ne 0) {
                throw "D2 render PNG thất bại với exit code $LASTEXITCODE."
            }
        }

        default {
            throw "Định dạng không hỗ trợ: $extension. Chỉ nhận .dot hoặc .d2."
        }
    }

    foreach ($file in @($svg, $png)) {
        if (-not (Test-Path $file)) {
            throw "Không tạo được output: $file"
        }
        if ((Get-Item $file).Length -le 0) {
            throw "Output rỗng: $file"
        }
    }

    Write-Host "Rendered SVG: $svg"
    Write-Host "Rendered PNG: $png"
}
catch {
    $_ | Out-String | Tee-Object -FilePath $log -Append
    throw
}
