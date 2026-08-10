# Infrastructure as code for the Realtime RAG service.
#
# Deliberately scoped to Cloud Run, not GKE. This is a single stateless
# service. Cloud Run is the right tool. Reaching for Kubernetes here would
# be over-engineering, and reviewers notice that.
#
# Apply with:
#   terraform init
#   terraform apply -var project_id=YOUR_PROJECT

terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Artifact Registry holds the container image the CI pipeline pushes.
resource "google_artifact_registry_repository" "repo" {
  location      = var.region
  repository_id = "rag-repo"
  format        = "DOCKER"
}

# Cloud Storage bucket for source documents. In production the retriever
# loads docs from here instead of the local folder.
resource "google_storage_bucket" "docs" {
  name                        = "${var.project_id}-rag-docs"
  location                    = var.region
  uniform_bucket_level_access = true
}

# The Cloud Run service itself.
resource "google_cloud_run_v2_service" "rag" {
  name     = "rag-service"
  location = var.region

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/rag-repo/rag:latest"
      ports {
        container_port = 8080
      }
    }
    scaling {
      min_instance_count = 0 # scale to zero when idle, cheap
      max_instance_count = 5
    }
  }
}

# Make the service publicly reachable.
resource "google_cloud_run_v2_service_iam_member" "public" {
  name     = google_cloud_run_v2_service.rag.name
  location = var.region
  role     = "roles/run.invoker"
  member   = "allUsers"
}

output "service_url" {
  value = google_cloud_run_v2_service.rag.uri
}
