output "backend_url" {
  value = google_cloud_run_v2_service.backend.uri
}

output "ingestor_job_name" {
  value = google_cloud_run_v2_job.ingestor.name
}

output "bigquery_dataset" {
  value = google_bigquery_dataset.mpath_data.dataset_id
}
