# -----------------------------------------------------
# ECR Repository for Lambda Container Images
# -----------------------------------------------------
resource "aws_ecr_repository" "lambda_repo" {
  name                 = "${local.project_resource_name}-lambda"
}

# -----------------------------------------------------
# Lambda Function
# -----------------------------------------------------
resource "aws_lambda_function" "api_lambda" {
  function_name = "${local.project_resource_name}-lambda"
  description   = "Web Crawler API Lambda Function"

  package_type = "Image"
  image_uri    = "${aws_ecr_repository.lambda_repo.repository_url}:${var.lambda_image_tag}"

  architectures = var.lambda_architecture
  memory_size   = var.lambda_memory_size
  timeout       = var.lambda_timeout

  role = aws_iam_role.lambda_role.arn

  logging_config {
    log_format = "JSON"
    log_group  = aws_cloudwatch_log_group.lambda_logs.name
  }
}

# -----------------------------------------------------
# IAM Role and Policies for Lambda
# -----------------------------------------------------
resource "aws_iam_role" "lambda_role" {
  name = "${local.project_resource_name}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# -----------------------------------------------------
# CloudWatch Logs
# -----------------------------------------------------
resource "aws_cloudwatch_log_group" "lambda_logs" {
  name              = "/aws/lambda/${local.project_resource_name}"
  retention_in_days = 30
}
