provider "aws" {
  region = "us-east-1"
}

# ECR Repository to store the Docker image
resource "aws_ecr_repository" "api_repo" {
  name                 = "chicago-housing-api"
  image_tag_mutability = "MUTABLE"
}

# AWS App Runner Service to deploy the container
resource "aws_apprunner_service" "api_service" {
  service_name = "chicago-housing-api-service"

  source_configuration {
    image_repository {
      image_configuration {
        port = "8000"
      }
      image_identifier      = "${aws_ecr_repository.api_repo.repository_url}:latest"
      image_repository_type = "ECR"
    }
    auto_deployments_enabled = true
  }

  health_check_configuration {
    path     = "/health"
    protocol = "HTTP"
  }
}