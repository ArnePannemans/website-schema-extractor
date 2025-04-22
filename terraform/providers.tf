provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Environment = var.environment
      Project     = "crawl-scrape-api"
      ManagedBy   = "Terraform"
    }
  }
}
