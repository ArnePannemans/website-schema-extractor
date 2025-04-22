#!/bin/bash

# Saner programming env: these switches turn some bugs into errors
set -o errexit -o pipefail -o noclobber -o nounset

account_id="180421284188"
region="eu-west-3"
project_resource_name="crawl-scrape-api"
environment="dev"

# Calculated values
ecr_repo_name="${project_resource_name}-lambda"
image_tag="0.0.3a"
remote_docker_base="${account_id}.dkr.ecr.${region}.amazonaws.com"
remote_repo_uri="${remote_docker_base}/${ecr_repo_name}"
remote_image_uri_commit="${remote_repo_uri}:${image_tag}"
remote_image_uri_latest="${remote_repo_uri}:latest"

echo "--- Configuration ---"
echo "AWS Region:       ${region}"
echo "AWS Account ID:   ${account_id}"
echo "ECR Repo Name:    ${ecr_repo_name}"
echo "ECR Repo URI:     ${remote_repo_uri}"
echo "Commit SHA Tag:   ${image_tag}"
echo "---------------------"

# --- Script Start ---
echo "Logging in to AWS ECR (${region})..."
aws ecr get-login-password --region "${region}" | \
    docker login \
        "${remote_docker_base}" \
        --username AWS \
        --password-stdin

echo "Building Docker image from context: $(pwd)"
docker build --platform linux/arm64 -t "${remote_image_uri_commit}" .

echo "Tagging image with 'latest'..."
docker tag "${remote_image_uri_commit}" "${remote_image_uri_latest}"

echo "Pushing image with commit tag (${image_tag}) to ECR..."
docker push "${remote_image_uri_commit}"

echo "Pushing image with 'latest' tag to ECR..."
docker push "${remote_image_uri_latest}"

echo "--- Success ---"
echo "Images pushed successfully:"
echo "  ${remote_image_uri_commit}"
echo "  ${remote_image_uri_latest}"
echo ""
echo "You can now run 'terraform apply' and specify this image tag when prompted:"
echo "  lambda_image_tag = ${image_tag}"
