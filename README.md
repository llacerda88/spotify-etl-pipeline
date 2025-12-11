## 🚀 Spotify ETL Pipeline — Serverless Data Processing

An end-to-end Extract, Transform, Load (ETL) pipeline developed in Python and orchestrated on the AWS cloud to process popular Spotify songs data.

| Technology | Role in Project |
| :--- | :--- |
| **Python (Pandas)** | Core logic for data transformation (ETL) and manipulation. |
| **AWS Lambda** | Serverless computing to execute the `etl.py` script. |
| **AWS S3** | Data Lake for storing raw data (`Popular_Spotify_Songs.csv`) and processed output. |
| **AWS EventBridge** | Configured as a scheduled **trigger** to automate daily pipeline execution. |
| **Docker** | Used to build a Linux-compatible deployment package for Lambda. |

---

### 💡 Key Challenges & Engineering Solutions

This project successfully addressed several common cloud deployment and compatibility issues, demonstrating strong problem-solving skills in a Data Engineering context.

#### 1. Lambda Code Execution & Hardcoded Path Fix

* **Problem:** The initial deployment failed with a **`Runtime.ExitError`** because the Python script was looking for the input file in a non-existent local directory (`/var/data/...`) instead of falling back to S3.
* **Solution:** Implemented environment variable checking (`import os` and `os.environ`) within the `extract_data` function. This forces the Lambda environment to **skip local file lookup** and go **directly to S3** for data extraction.

#### 2. Pandas Compatibility on AWS Lambda

* **Problem:** Python packages like Pandas, compiled on Windows, are often incompatible with the Linux environment used by AWS Lambda.
* **Solution:** Utilized a **Docker container** to build the deployment package (`spotify_etl_lambda.zip`). This ensures that all dependencies, including Pandas, are compiled against a compatible Linux base image, guaranteeing a successful deployment and execution.

#### 3. S3 Access and Permissions

* **Problem:** Initially faced issues with the Lambda function reading/writing to the S3 bucket due to the default security settings.
* **Solution:** The **Block Public Access** setting was disabled on the `spotify-etl-lucas` bucket, and the corresponding IAM Role (`spotify-etl-lambda-role`) was granted the necessary `s3:GetObject` and `s3:PutObject` permissions for the pipeline to function.

---

### ✅ Result

The pipeline successfully executed on the AWS Lambda, demonstrating reliable transformation and load capabilities by depositing the final processed data into the S3 bucket's `processed-data/` folder.