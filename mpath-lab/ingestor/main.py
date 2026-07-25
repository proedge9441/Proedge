"""
mPath Lab - Ingestor
Simulates the daily batch pipeline:
  1. Pull "documents" (here: mock in-memory docs, standing in for Onyx)
  2. Use Vertex AI (Gemini) to extract structured fields
  3. Load results into BigQuery
Deployed as a Cloud Run Job, triggered by Cloud Scheduler.

Runs to completion and exits - unlike the backend service, this is a batch job, not a server.
"""

import os
import sys
import uuid
from datetime import datetime, timezone

from google.cloud import bigquery
from google.cloud import secretmanager
import vertexai
from vertexai.generative_models import GenerativeModel

PROJECT_ID = os.environ.get("PROJECT_ID", "mpath-lab-001")
REGION = os.environ.get("REGION", "us-central1")
BQ_DATASET = os.environ.get("BQ_DATASET", "mpath_data")
BQ_TABLE = os.environ.get("BQ_TABLE", "extracted_docs")
SECRET_NAME = os.environ.get("SECRET_NAME", "mpath-api-key")

# Mock "documents" - in the real project these come from the Onyx document store
MOCK_DOCUMENTS = [
    "Patient visit summary: routine checkup, blood pressure 120/80, no concerns noted.",
    "Lab report: cholesterol levels within normal range, follow-up in 6 months.",
    "Clinical note: prescribed medication dosage adjusted per physician review.",
]


def get_secret(secret_id: str) -> str:
    """Fetch a secret from Secret Manager (demonstrates the Ingestor -> Secret Manager path)."""
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{PROJECT_ID}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("UTF-8")


def extract_fields(model: GenerativeModel, document_text: str) -> str:
    """Use Gemini to extract/summarize structured info from a document."""
    prompt = (
        "Extract the key fact from this document in one short sentence:\n\n"
        f"{document_text}"
    )
    response = model.generate_content(prompt)
    return response.text.strip()


def load_to_bigquery(client: bigquery.Client, rows: list) -> None:
    """Insert extracted rows into BigQuery."""
    table_ref = f"{PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"
    errors = client.insert_rows_json(table_ref, rows)
    if errors:
        print(f"ERROR: BigQuery insert failed: {errors}", file=sys.stderr)
        sys.exit(1)
    print(f"Inserted {len(rows)} rows into {table_ref}")


def main():
    print(f"Starting mPath ingestion run at {datetime.now(timezone.utc).isoformat()}")

    try:
        _ = get_secret(SECRET_NAME)
        print("Secret Manager access: OK")
    except Exception as e:
        print(f"Secret Manager access skipped/failed (non-fatal in lab): {e}")

    vertexai.init(project=PROJECT_ID, location=REGION)
    model = GenerativeModel("gemini-1.5-flash")
    bq_client = bigquery.Client(project=PROJECT_ID)

    rows = []
    for doc_text in MOCK_DOCUMENTS:
        extracted = extract_fields(model, doc_text)
        rows.append(
            {
                "doc_id": str(uuid.uuid4()),
                "extracted_text": extracted,
                "ingested_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        print(f"Extracted: {extracted}")

    load_to_bigquery(bq_client, rows)
    print("Ingestion run complete.")


if __name__ == "__main__":
    main()
