# run_pipeline.ps1

$ErrorActionPreference = "Stop"
$ImageName = "mainpipe"

# 1. Create local output directory
New-Item -ItemType Directory -Force -Path "data/output" | Out-Null
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# 2. Build the Docker image
Write-Host "Building image..." -ForegroundColor Cyan
docker build -t $ImageName .

# 3. Run the container
# ${PWD} is the PowerShell way to get the current folder
Write-Host "Running pipeline..." -ForegroundColor Cyan
docker run --rm `
    --shm-size=5g `
    -v "${PWD}/data:/app/data" `
    -v "${PWD}/logs:/app/logs" `
    $ImageName

Write-Host "Done. Output is in data/output/" -ForegroundColor Green