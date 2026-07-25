"""
mPath Lab - Backend Service
Minimal Flask API that mirrors the real mPath backend:
- Reads/writes BigQuery
- Calls Vertex AI (Gemini) for "agent chat"
Deployed as a Cloud Run service.
"""

import os
import uuid
from datetime import datetime, timezone

from flask import Flask, request, jsonify
from google.cloud import bigquery
import vertexai
from vertexai.generative_models import GenerativeModel

app = Flask(__name__)

PROJECT_ID = os.environ.get("PROJECT_ID", "mpath-lab-001")
REGION = os.environ.get("REGION", "us-central1")
BQ_DATASET = os.environ.get("BQ_DATASET", "mpath_data")
BQ_TABLE = os.environ.get("BQ_TABLE", "extracted_docs")

bq_client = bigquery.Client(project=PROJECT_ID)
vertexai.init(project=PROJECT_ID, location=REGION)
model = GenerativeModel("gemini-1.5-flash")


@app.route("/", methods=["GET"])
def health():
    """Basic health check for Cloud Run readiness."""
    return jsonify({"status": "ok", "service": "mpath-backend"}), 200


@app.route("/data", methods=["GET"])
def get_data():
    """Return recent rows from BigQuery."""
    query = f"""
        SELECT doc_id, extracted_text, ingested_at
        FROM `{PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}`
        ORDER BY ingested_at DESC
        LIMIT 20
    """
    try:
        rows = bq_client.query(query).result()
        results = [dict(row) for row in rows]
        return jsonify({"count": len(results), "rows": results}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/data", methods=["POST"])
def add_data():
    """Insert a row into BigQuery (simulates a manual data entry)."""
    body = request.get_json(force=True)
    text = body.get("text", "")
    if not text:
        return jsonify({"error": "text field is required"}), 400

    row = {
        "doc_id": str(uuid.uuid4()),
        "extracted_text": text,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
    }
    table_ref = f"{PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"
    errors = bq_client.insert_rows_json(table_ref, [row])
    if errors:
        return jsonify({"error": errors}), 500
    return jsonify({"inserted": row}), 201


@app.route("/chat", methods=["POST"])
def chat():
    """Agent chat endpoint - proxies a prompt to Gemini via Vertex AI."""
    body = request.get_json(force=True)
    prompt = body.get("prompt", "")
    if not prompt:
        return jsonify({"error": "prompt field is required"}), 400

    try:
        response = model.generate_content(prompt)
        return jsonify({"reply": response.text}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
