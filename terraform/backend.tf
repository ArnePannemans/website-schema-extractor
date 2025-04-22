terraform {
  backend "s3" {
    bucket         = "tf-state-180421284188-eu-west-3"
    key            = "dev/terraform.tfstate"
    region         = "eu-west-3"
    dynamodb_table = "tf-lock-eu-west-3"
    encrypt        = true
  }
}
