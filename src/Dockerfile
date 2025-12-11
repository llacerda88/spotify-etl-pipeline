FROM public.ecr.aws/lambda/python:3.14

# Upgrade pip and install runtime dependencies into /var/task (Lambda handler root)
RUN pip install --upgrade pip
RUN pip install pandas boto3 -t /var/task

# Copy source files into /var/task
COPY etl.py lambda_function.py /var/task/

WORKDIR /var/task

# Create a zip of /var/task named spotify_etl_lambda.zip
RUN python -c "import shutil, os; shutil.make_archive('/var/task/spotify_etl_lambda', 'zip', '/var/task')"
