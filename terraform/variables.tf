variable "environment" {
  description = "Environment name (dev, acc, pro)"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "eu-west-3"
}

variable "lambda_memory_size" {
  description = "Memory size for the Lambda function"
  type        = number
  default     = 128
}

variable "lambda_timeout" {
  description = "Timeout for the Lambda function"
  type        = number
  default     = 30
}

variable "lambda_architecture" {
  description = "Lambda function architecture(s)"
  type        = list(string)
  default     = ["arm64"]
}

variable "lambda_image_tag" {
  description = "Tag/version of the ECR image to deploy for the Lambda function"
  type        = string
}

# New variables for API keys and usage plans
variable "api_consumers" {
  description = "List of API consumers with their usage plans"
  type = list(object({
    name         = string
    description  = string
    quota_limit  = number  # requests per period
    quota_period = string  # MONTH, WEEK, or DAY
    rate_limit   = number  # requests per second
    burst_limit  = number  # maximum requests at once
  }))
  default = [
    {
      name         = "free-tier"
      description  = "Free tier with basic limits"
      quota_limit  = 1000
      quota_period = "MONTH"
      rate_limit   = 2
      burst_limit  = 5
    },
    {
      name         = "premium-tier"
      description  = "Premium tier with higher limits"
      quota_limit  = 10000
      quota_period = "MONTH"
      rate_limit   = 10
      burst_limit  = 20
    }
  ]
}
