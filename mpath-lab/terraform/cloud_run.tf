# Backend - Cloud Run service (always-on API)
resource "google_cloud_run_v2_service" "backend" {
  name     = "mpath-backend"
  location = var.region

  template {
    service_account = google_service_account.backend_sa.email

    containers {
      image = var.backend_image

      env {
        name  = "PROJECT_ID"
        value = var.project_id
      }
      env {
        name  = "REGION"
        value = var.region
      }
    }
  }

  depends_on = [google_project_service.apis]
}

# Allow unauthenticated access for lab purposes (lock this down for real environments)
resource "google_cloud_run_v2_service_iam_member" "backend_public" {
  location = google_cloud_run_v2_service.backend.location
  name     = google_cloud_run_v2_service.backend.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Ingestor - Cloud Run Job (batch, triggered on a schedule)
resource "google_cloud_run_v2_job" "ingestor" {
  name     = "mpath-ingestor"
  location = var.region

  template {
    template {
      service_account = google_service_account.ingestor_sa.email

      containers {
        image = var.ingestor_image

        env {
          name  = "PROJECT_ID"
          value = var.project_id
        }
        env {
          name  = "REGION"
          value = var.region
        }
      }
    }
  }

  depends_on = [google_project_service.apis]
}
