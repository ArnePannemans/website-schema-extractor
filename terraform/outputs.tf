output "ecr_repository_url" {
  value       = aws_ecr_repository.lambda_repo.repository_url
  description = "The URL of the ECR repository for the Lambda container images"
}

output "lambda_function_arn" {
  value       = aws_lambda_function.api_lambda.arn
  description = "The ARN of the Lambda function"
}

output "lambda_function_name" {
  value       = aws_lambda_function.api_lambda.function_name
  description = "The name of the Lambda function"
}

output "api_endpoint" {
  value       = aws_apigatewayv2_api.http_api.api_endpoint
  description = "The HTTP API Gateway endpoint URL"
}

output "api_invoke_url" {
  value       = "${aws_apigatewayv2_api.http_api.api_endpoint}/"
  description = "The URL to invoke the API"
}

output "api_docs_url" {
  value       = "${aws_apigatewayv2_api.http_api.api_endpoint}/docs"
  description = "The URL to access the API documentation"
}
