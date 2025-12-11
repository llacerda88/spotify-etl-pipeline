# Spotify ETL pipeline — README

Short guide to run the ETL, configure AWS credentials and troubleshoot common issues.

**Project layout**
- `src/etl.py`: main ETL script (reads `data/Popular_Spotify_Songs.csv`, transforms and uploads to S3)
- `src/.venv/`: python virtual environment (project local venv)
- `src/lambda_function.py`: AWS Lambda handler
- `src/deployment_package/`: optional local deployment artifacts
- `run-etl.ps1`: helper to activate venv and run the ETL
- `build-lambda-package.ps1`: Docker-based script to build Linux-compatible Lambda zip
- `Dockerfile`: Docker image for Lambda deployment (uses AWS Lambda base image)
- `.gitignore`: ignores `src/.venv/` and `.aws/`

Getting started (PowerShell)
1. From project root, create venv (if not present):
```powershell
# create venv in src (if you haven't already)
cd "<project-root>"
python -m venv src\.venv
```

2. Activate venv and install dependencies:
```powershell
cd "<project-root>\src"
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install pandas boto3
# OR if a requirements.txt exists:
# python -m pip install -r ../requirements.txt
```

AWS credentials (three options)

- Option A — Recommended: use AWS CLI (interactive, persisted to `%USERPROFILE%\.aws`)
```powershell
aws configure
# follow prompts for AWS Access Key ID, Secret, region (sa-east-1), output
```

- Option B — Manual file (persisted)
```powershell
$profileDir = Join-Path $env:USERPROFILE '.aws'
if (-not (Test-Path $profileDir)) { New-Item -ItemType Directory -Path $profileDir | Out-Null }
@"
[default]
aws_access_key_id = YOUR_ACCESS_KEY_ID
aws_secret_access_key = YOUR_SECRET_ACCESS_KEY
# aws_session_token = OPTIONAL_SESSION_TOKEN
"@ | Out-File -FilePath (Join-Path $profileDir 'credentials') -Encoding ascii

@"
[default]
region = sa-east-1
output = json
"@ | Out-File -FilePath (Join-Path $profileDir 'config') -Encoding ascii
```

- Option C — Temporary (current shell only):
```powershell
$env:AWS_ACCESS_KEY_ID = 'YOUR_ACCESS_KEY_ID'
$env:AWS_SECRET_ACCESS_KEY = 'YOUR_SECRET_ACCESS_KEY'
$env:AWS_DEFAULT_REGION = 'sa-east-1'
# optional: $env:AWS_SESSION_TOKEN = '...'
```

Run the ETL
- Preferred (uses helper): from project root:
```powershell
.\run-etl.ps1
```
- Or directly from `src` (no activation required if you call venv python):
```powershell
cd "<project-root>\src"
.\.venv\Scripts\python.exe etl.py
```

Deploy to AWS Lambda

The ETL script can also run as an AWS Lambda function. Lambda runs on Linux, so you must build the deployment package on Linux (using Docker) to ensure compiled dependencies (pandas, numpy) are compatible.

**Prerequisites:**
- Docker Desktop installed and running
- AWS CLI configured (`aws configure`)
- AWS IAM role for Lambda with S3 and CloudWatch permissions

**Steps:**

1. Build Linux-compatible Lambda zip (from project root):
```powershell
.\build-lambda-package.ps1
```
This uses Docker to build `spotify_etl_lambda.zip` with all dependencies compiled for Amazon Linux.

2. Create Lambda IAM role (one-time):
```powershell
aws iam create-role --role-name spotify-etl-lambda-role `
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "lambda.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

aws iam attach-role-policy --role-name spotify-etl-lambda-role `
  --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

aws iam attach-role-policy --role-name spotify-etl-lambda-role `
  --policy-arn arn:aws:iam::aws:policy/CloudWatchLogsFullAccess
```

3. Deploy to Lambda:
```powershell
# Get your AWS account ID
$accountId = (aws sts get-caller-identity --query Account --output text)

# Create Lambda function
aws lambda create-function `
  --function-name spotify-etl-lambda `
  --runtime python3.14 `
  --role "arn:aws:iam::${accountId}:role/spotify-etl-lambda-role" `
  --handler lambda_function.lambda_handler `
  --zip-file fileb://spotify_etl_lambda.zip `
  --timeout 300 `
  --memory-size 512 `
  --region sa-east-1
```

4. Test the Lambda function:
```powershell
aws lambda invoke --function-name spotify-etl-lambda `
  --region sa-east-1 response.json

# Check the response
cat response.json
```

5. To update the Lambda code after making changes:
```powershell
# Rebuild the package
.\build-lambda-package.ps1

# Update the function
aws lambda update-function-code `
  --function-name spotify-etl-lambda `
  --zip-file fileb://spotify_etl_lambda.zip `
  --region sa-east-1
```

Notes & troubleshooting
- If PowerShell complains about running scripts, allow local activation once:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
- If you see `ModuleNotFoundError: No module named 'pandas'` that means you're running the system Python instead of the venv — either activate the venv (`Activate.ps1`) or run the venv python directly (`.\.venv\Scripts\python.exe etl.py`).
- If you typed a path with spaces, quote it or use the call operator `&`:
```powershell
& "C:\full path\to\python.exe" "C:\full path\to\etl.py"
```
- Verify credentials (no secrets shown):
```powershell
.\.venv\Scripts\python.exe -c "import boto3; print(boto3.client('sts').get_caller_identity())"
```
- Check uploaded object exists (replace key with the printed path from the ETL):
```powershell
.\.venv\Scripts\python.exe -c "import boto3; s3=boto3.client('s3'); print(s3.head_object(Bucket='spotify-etl-lucas', Key='processed-data/<key>').get('ResponseMetadata'))"
```

Security
- Never commit your AWS credentials. The repo includes `.gitignore` entries for `src/.venv/` and `.aws/`.

If anything fails, copy the non-sensitive error output here (do NOT paste keys) and I'll help diagnose further.
