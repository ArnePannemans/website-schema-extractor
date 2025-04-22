# Use the official AWS Lambda Python base image
FROM public.ecr.aws/lambda/python:3.11

# Copy requirements.txt
COPY requirements.txt ${LAMBDA_TASK_ROOT}/

# Install the specified packages
RUN pip install -r requirements.txt

# Copy function code - copy the entire app directory to the lambda root
COPY . ${LAMBDA_TASK_ROOT}/

# Set the CMD to your handler
CMD ["main.handler"]
