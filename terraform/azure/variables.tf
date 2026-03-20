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
  description = "Azure region"
  type        = string
  default     = "uksouth"
}

variable "db_name" {
  description = "Database/Cosmos DB name"
  type        = string
  default     = "crm_events"
}

variable "db_username" {
  description = "Database administrator login"
  type        = string
  sensitive   = true
}

variable "db_password" {
  description = "Database administrator password"
  type        = string
  sensitive   = true
}

variable "cluster_size" {
  description = "Number of nodes in AKS node pool"
  type        = number
  default     = 2
}
