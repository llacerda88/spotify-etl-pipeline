#!/usr/bin/env python3
import shutil
import os
import sys

os.chdir("/work")
print("📦 Building Lambda deployment package...")
print("Current directory:", os.getcwd())
print("Files in /work:")
for item in os.listdir("/work"):
    fsize = os.path.getsize(f"/work/{item}") if os.path.isfile(f"/work/{item}") else "DIR"
    print(f"  - {item} ({fsize})")

shutil.make_archive("spotify_etl_lambda", "zip", "/work")
zip_path = "/work/spotify_etl_lambda.zip"
zip_size = os.path.getsize(zip_path)
print(f"\n✅ Lambda zip created: {zip_path} ({zip_size} bytes)")
