variable "project_id" {
  description = "GCP project ID for the mPath lab"
  type        = string
  default     = "mpath-lab-001"
}

variable "region" {
  description = "GCP region for resources"
  type        = string
  default     = "us-central1"
}

variable "backend_image" {
  description = "Full image path for the backend Cloud Run service"
  type        = string
  default     = "us-central1-docker.pkg.dev/mpath-lab-001/mpath-repo/backend:latest"
}

variable "ingestor_image" {
  description = "Full image path for the ingestor Cloud Run Job"
  type        = string
  default     = "us-central1-docker.pkg.dev/mpath-lab-001/mpath-repo/ingestor:latest"
}
