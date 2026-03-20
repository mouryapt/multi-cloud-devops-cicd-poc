terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  backend "gcs" {
    bucket = "crm-terraform-state-gcp"
    prefix = "gcp/terraform.tfstate"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# VPC Network
resource "google_compute_network" "crm_vpc" {
  name                    = "${var.environment}-crm-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "crm_subnet" {
  name          = "${var.environment}-crm-subnet"
  ip_cidr_range = "10.2.0.0/16"
  region        = var.region
  network       = google_compute_network.crm_vpc.id
}

# GKE Cluster
resource "google_container_cluster" "crm_gke" {
  name     = "${var.environment}-crm-gke"
  location = var.region

  initial_node_count       = var.cluster_size
  remove_default_node_pool = false

  network    = google_compute_network.crm_vpc.name
  subnetwork = google_compute_subnetwork.crm_subnet.name

  node_config {
    machine_type = "e2-standard-2"
    oauth_scopes = [
      "https://www.googleapis.com/auth/cloud-platform"
    ]
    labels = {
      environment = var.environment
      project     = "multi-cloud-crm"
    }
  }
}

# Cloud SQL PostgreSQL
resource "google_sql_database_instance" "crm_postgres" {
  name             = "${var.environment}-crm-postgres"
  database_version = "POSTGRES_15"
  region           = var.region

  settings {
    tier = var.db_instance_class

    availability_type = var.environment == "prod" ? "REGIONAL" : "ZONAL"

    backup_configuration {
      enabled    = true
      start_time = "02:00"
    }

    ip_configuration {
      ipv4_enabled    = false
      private_network = google_compute_network.crm_vpc.id
    }
  }

  deletion_protection = var.environment == "prod" ? true : false
}

resource "google_sql_database" "crm_db" {
  name     = var.db_name
  instance = google_sql_database_instance.crm_postgres.name
}

# Firestore — NoSQL for CRM events
resource "google_firestore_database" "crm_firestore" {
  project     = var.project_id
  name        = "(default)"
  location_id = var.region
  type        = "FIRESTORE_NATIVE"
}

output "gke_cluster_name" {
  value = google_container_cluster.crm_gke.name
}

output "cloud_sql_connection_name" {
  value     = google_sql_database_instance.crm_postgres.connection_name
  sensitive = true
}
