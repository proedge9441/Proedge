resource "google_secret_manager_secret" "mpath_api_key" {
  secret_id = "mpath-api-key"

  replication {
    auto {}
  }

  depends_on = [google_project_service.apis]
}

resource "google_secret_manager_secret_version" "mpath_api_key_v1" {
  secret      = google_secret_manager_secret.mpath_api_key.id
  secret_data = "dummy-api-key-123" # replace with a real secret via `terraform apply -var` or console
}
