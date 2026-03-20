terraform {
  required_version = ">= 1.5"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
  backend "azurerm" {
    resource_group_name  = "crm-terraform-state-rg"
    storage_account_name = "crmtfstateazure"
    container_name       = "tfstate"
    key                  = "azure/terraform.tfstate"
  }
}

provider "azurerm" {
  features {}
}

# Resource Group
resource "azurerm_resource_group" "crm_rg" {
  name     = "${var.environment}-crm-rg"
  location = var.region
  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

# AKS Cluster
resource "azurerm_kubernetes_cluster" "crm_aks" {
  name                = "${var.environment}-crm-aks"
  location            = azurerm_resource_group.crm_rg.location
  resource_group_name = azurerm_resource_group.crm_rg.name
  dns_prefix          = "${var.environment}-crm"
  kubernetes_version  = "1.29"

  default_node_pool {
    name       = "default"
    node_count = var.cluster_size
    vm_size    = "Standard_D2_v2"
  }

  identity {
    type = "SystemAssigned"
  }

  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

# Azure Database for PostgreSQL
resource "azurerm_postgresql_flexible_server" "crm_postgres" {
  name                   = "${var.environment}-crm-postgres"
  resource_group_name    = azurerm_resource_group.crm_rg.name
  location               = azurerm_resource_group.crm_rg.location
  version                = "15"
  administrator_login    = var.db_username
  administrator_password = var.db_password
  sku_name               = "B_Standard_B1ms"
  storage_mb             = 32768

  high_availability {
    mode = var.environment == "prod" ? "ZoneRedundant" : "Disabled"
  }

  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

# Cosmos DB (NoSQL) — CRM interaction events
resource "azurerm_cosmosdb_account" "crm_cosmos" {
  name                = "${var.environment}-crm-cosmos"
  location            = azurerm_resource_group.crm_rg.location
  resource_group_name = azurerm_resource_group.crm_rg.name
  offer_type          = "Standard"
  kind                = "GlobalDocumentDB"

  consistency_policy {
    consistency_level       = "Session"
    max_interval_in_seconds = 5
    max_staleness_prefix    = 100
  }

  geo_location {
    location          = azurerm_resource_group.crm_rg.location
    failover_priority = 0
  }

  tags = {
    Environment = var.environment
    Project     = "multi-cloud-crm"
  }
}

resource "azurerm_cosmosdb_sql_database" "crm_events_db" {
  name                = var.db_name
  resource_group_name = azurerm_resource_group.crm_rg.name
  account_name        = azurerm_cosmosdb_account.crm_cosmos.name
}

output "aks_cluster_name" {
  value = azurerm_kubernetes_cluster.crm_aks.name
}

output "postgres_fqdn" {
  value     = azurerm_postgresql_flexible_server.crm_postgres.fqdn
  sensitive = true
}

output "cosmos_endpoint" {
  value     = azurerm_cosmosdb_account.crm_cosmos.endpoint
  sensitive = true
}
