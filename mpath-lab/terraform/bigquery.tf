resource "google_bigquery_dataset" "mpath_data" {
  dataset_id  = "mpath_data"
  location    = var.region
  description = "Dataset for extracted mPath document data"

  depends_on = [google_project_service.apis]
}

resource "google_bigquery_table" "extracted_docs" {
  dataset_id = google_bigquery_dataset.mpath_data.dataset_id
  table_id   = "extracted_docs"

  schema = jsonencode([
    { name = "doc_id", type = "STRING", mode = "REQUIRED" },
    { name = "extracted_text", type = "STRING", mode = "NULLABLE" },
    { name = "ingested_at", type = "TIMESTAMP", mode = "NULLABLE" },
  ])
}
