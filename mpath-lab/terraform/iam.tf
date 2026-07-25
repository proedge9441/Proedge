resource "google_service_account" "backend_sa" {
  account_id   = "mpath-backend-sa"
  display_name = "mPath Backend Service Account"
}

resource "google_service_account" "ingestor_sa" {
  account_id   = "mpath-ingestor-sa"
  display_name = "mPath Ingestor Service Account"
}

# Backend needs to read/write BigQuery and call Vertex AI
resource "google_project_iam_member" "backend_bq" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.backend_sa.email}"
}

resource "google_project_iam_member" "backend_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.backend_sa.email}"
}

# Ingestor needs to write BigQuery, call Vertex AI, and read the secret
resource "google_project_iam_member" "ingestor_bq" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.ingestor_sa.email}"
}

resource "google_project_iam_member" "ingestor_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.ingestor_sa.email}"
}

resource "google_secret_manager_secret_iam_member" "ingestor_secret_access" {
  secret_id = google_secret_manager_secret.mpath_api_key.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.ingestor_sa.email}"
}
