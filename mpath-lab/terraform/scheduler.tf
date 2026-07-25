resource "google_cloud_scheduler_job" "daily_ingest" {
  name        = "mpath-daily-ingest"
  description = "Triggers the mPath ingestor Cloud Run Job once a day"
  schedule    = "0 6 * * *" # 6 AM daily - adjust to your timezone/needs
  region      = var.region

  http_target {
    uri         = "https://${var.region}-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/${var.project_id}/jobs/${google_cloud_run_v2_job.ingestor.name}:run"
    http_method = "POST"

    oauth_token {
      service_account_email = google_service_account.ingestor_sa.email
    }
  }

  depends_on = [google_project_service.apis]
}
