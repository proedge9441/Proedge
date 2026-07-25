resource "google_artifact_registry_repository" "mpath_repo" {
  location      = var.region
  repository_id = "mpath-repo"
  description   = "Container images for mPath lab (backend, frontend, ingestor)"
  format        = "DOCKER"

  depends_on = [google_project_service.apis]
}
