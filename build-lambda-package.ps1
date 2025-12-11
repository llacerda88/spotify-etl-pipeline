# build-lambda-package.ps1
# Builds a Linux-compatible Lambda deployment zip using Docker

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$imageName = "spotify-etl-builder"
$containerName = "spotify-etl-build"

Write-Host "Building Lambda deployment package with Docker..." -ForegroundColor Green

# 1. Check if Docker is installed
Write-Host "`n1. Checking Docker..."
try {
    $dockerVersion = docker --version
    Write-Host "   ✅ $dockerVersion"
} catch {
    Write-Host "   ❌ Docker not found. Install from: https://www.docker.com/products/docker-desktop" -ForegroundColor Red
    exit 1
}

# 2. Build Docker image
Write-Host "`n2. Building Docker image ($imageName)..."
docker build -t $imageName $projectRoot
if ($LASTEXITCODE -ne 0) {
    Write-Host "   ❌ Docker build failed" -ForegroundColor Red
    exit 1
}
Write-Host "   ✅ Image built"

# 3. Create a container and extract the Lambda package
Write-Host "`n3. Creating deployment package..."
$packageDir = Join-Path $env:TEMP "lambda_package_$(Get-Random)"
New-Item -ItemType Directory -Path $packageDir | Out-Null

# Run container and copy /var/task (which contains the Lambda code + dependencies)
docker run --rm -v "${packageDir}:/output" $imageName `
    sh -c "cd /var/task && zip -r /output/spotify_etl_lambda.zip ."

if ($LASTEXITCODE -ne 0) {
    Write-Host "   ❌ Failed to create package" -ForegroundColor Red
    exit 1
}

# 4. Copy zip to project root
$outputZip = Join-Path $projectRoot "spotify_etl_lambda.zip"
Copy-Item -Path (Join-Path $packageDir "spotify_etl_lambda.zip") -Destination $outputZip -Force
Remove-Item $packageDir -Recurse -Force

Write-Host "   ✅ Package created"
Write-Host "`n✅ Done! Deployment zip:" -ForegroundColor Green
ls -lh $outputZip

Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Deploy to Lambda using AWS CLI:"
Write-Host "   aws lambda create-function --function-name spotify-etl-lambda --runtime python3.14 --role arn:aws:iam::<ACCOUNT_ID>:role/spotify-etl-lambda-role --handler lambda_function.lambda_handler --zip-file fileb://spotify_etl_lambda.zip --timeout 300 --memory-size 512 --region sa-east-1"
Write-Host "`n2. Or update an existing function:"
Write-Host "   aws lambda update-function-code --function-name spotify-etl-lambda --zip-file fileb://spotify_etl_lambda.zip --region sa-east-1"
