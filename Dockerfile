FROM public.ecr.aws/lambda/python:3.14

# Copy requirements and source code
COPY src/etl.py ${LAMBDA_TASK_ROOT}/
COPY src/lambda_function.py ${LAMBDA_TASK_ROOT}/

# Install Python dependencies
RUN pip install --target "${LAMBDA_TASK_ROOT}" pandas boto3

# Set the CMD to your handler (AWS Lambda will invoke this)
CMD ["lambda_function.lambda_handler"]
