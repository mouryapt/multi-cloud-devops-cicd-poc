terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  backend "s3" {
    bucket = "crm-terraform-state-aws"
    key    = "aws/terraform.tfstate"
    region = "eu-west-2"
  }
}

provider "aws" {
  region = var.region
}

# VPC
resource "aws_vpc" "crm_vpc" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags = {
    Name        = "${var.environment}-crm-vpc"
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

resource "aws_subnet" "private" {
  count             = 2
  vpc_id            = aws_vpc.crm_vpc.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 4, count.index)
  availability_zone = data.aws_availability_zones.available.names[count.index]
  tags = {
    Name = "${var.environment}-private-${count.index}"
  }
}

data "aws_availability_zones" "available" {}

# RDS PostgreSQL
resource "aws_db_instance" "crm_postgres" {
  identifier        = "${var.environment}-crm-postgres"
  engine            = "postgres"
  engine_version    = "15.4"
  instance_class    = var.db_instance_class
  allocated_storage = 20
  db_name           = var.db_name
  username          = var.db_username
  password          = var.db_password
  multi_az          = var.environment == "prod" ? true : false
  skip_final_snapshot = var.environment != "prod"
  deletion_protection = var.environment == "prod" ? true : false
  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

# DynamoDB — CRM interaction events (NoSQL)
resource "aws_dynamodb_table" "crm_events" {
  name         = "${var.environment}-crm-events"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "user_id"
  range_key    = "event_timestamp"

  attribute {
    name = "user_id"
    type = "S"
  }

  attribute {
    name = "event_timestamp"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }

  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

# EKS Cluster
resource "aws_eks_cluster" "crm_eks" {
  name     = "${var.environment}-crm-eks"
  role_arn = aws_iam_role.eks_cluster_role.arn
  version  = "1.29"

  vpc_config {
    subnet_ids = aws_subnet.private[*].id
  }

  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

resource "aws_iam_role" "eks_cluster_role" {
  name = "${var.environment}-eks-cluster-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "eks.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "eks_cluster_policy" {
  role       = aws_iam_role.eks_cluster_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

output "rds_endpoint" {
  value     = aws_db_instance.crm_postgres.endpoint
  sensitive = true
}

output "eks_cluster_endpoint" {
  value = aws_eks_cluster.crm_eks.endpoint
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.crm_events.name
}
