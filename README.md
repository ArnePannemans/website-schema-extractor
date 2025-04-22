# AWS Infrastructure Project

This project uses Terraform to manage AWS infrastructure with a secure state management setup.

## Prerequisites

- AWS CLI installed and configured
- Terraform installed
- Appropriate AWS permissions

## AWS Authentication Setup

This project uses AWS role assumption for secure access management:

1. A bootstrap profile (`tf-bootstrap`) with limited permissions
2. A Terraform admin role that is assumed for infrastructure management

### AWS Profile Configuration

The project uses the following profile structure:
```bash
# ~/.aws/config
[profile terraform-dev]
role_arn = arn:aws:iam::180421284188:role/TerraformAdminRole
source_profile = tf-bootstrap
region = eu-west-3
```

## State Management

The project uses remote state management with the following components:

### S3 Bucket for State Storage
- **Bucket Name**: `tf-state-180421284188-eu-west-3`
- **Region**: eu-west-3

### DynamoDB for State Locking
- **Table Name**: `tf-lock-eu-west-3`
- **Region**: eu-west-3

## Getting Started

1. Configure your AWS credentials securely

2. Set up your working profile:
```bash
export AWS_PROFILE=terraform-dev
```

3. The AWS CLI will automatically:
   - Read the bootstrap credentials
   - Assume the TerraformAdminRole
   - Provide Terraform with temporary session tokens


## Infrastructure Setup Reference

For reference, the infrastructure was initially set up with:

### State Bucket Creation
```bash
aws s3 mb s3://tf-state-180421284188-eu-west-3 --region eu-west-3
```

### State Lock Table Creation
```bash
aws dynamodb create-table \
  --table-name tf-lock-eu-west-3 \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region eu-west-3
```
