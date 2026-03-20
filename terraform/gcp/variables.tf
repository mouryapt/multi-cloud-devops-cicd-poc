variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "europe-west2"
}

variable "db_name" {
  description = "Database name"
  type        = string
  default     = "crm_db"
}

variable "db_instance_class" {
  description = "Cloud SQL instance tier"
  type        = string
  default     = "db-f1-micro"
}

variable "cluster_size" {
  description = "Number of nodes in GKE cluster"
  type        = number
  default     = 2
}
