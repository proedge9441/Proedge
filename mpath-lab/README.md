# mPath Lab Setup

A scaled-down clone of the mPath architecture (Cloud Run frontend/backend, Cloud Run Job ingestor,
BigQuery, Vertex AI/Gemini, Cloud Scheduler, Artifact Registry, Secret Manager) for hands-on learning.

## Folder structure
```
mpath-lab/
  backend/       Flask API - Cloud Run service (health, BigQuery, Gemini chat)
  ingestor/      Batch script - Cloud Run Job (mock docs -> Gemini extract -> BigQuery)
  terraform/     Infrastructure as code for the whole lab
```

## Prerequisites
- gcloud CLI installed and authenticated (`gcloud auth login`)
- Terraform >= 1.5 installed
- A GCP project with billing enabled
- Docker (for local image builds, optional if using Cloud Build)

## Step 1 - Set your project
```bash
export PROJECT_ID=mpath-lab-001
gcloud config set project $PROJECT_ID
```

## Step 2 - Provision infrastructure with Terraform
```bash
cd terraform
terraform init
terraform plan -var="project_id=$PROJECT_ID"
terraform apply -var="project_id=$PROJECT_ID"
```
This creates: enabled APIs, Artifact Registry repo, BigQuery dataset/table, Secret Manager secret,
two service accounts with least-privilege IAM roles, empty Cloud Run service/job placeholders is NOT
included — you build and push images first (step 3), then re-apply if you change image tags.

> Note: the Cloud Run service/job resources reference image paths from `variables.tf`.
> Build and push your images BEFORE `terraform apply`, or the first apply will fail pulling a
> nonexistent image. Order: build images -> terraform apply.

## Step 3 - Build and push the backend image
```bash
cd ../backend
gcloud builds submit --tag us-central1-docker.pkg.dev/$PROJECT_ID/mpath-repo/backend:latest
```

## Step 4 - Build and push the ingestor image
```bash
cd ../ingestor
gcloud builds submit --tag us-central1-docker.pkg.dev/$PROJECT_ID/mpath-repo/ingestor:latest
```

## Step 5 - Apply Terraform (now that images exist)
```bash
cd ../terraform
terraform apply -var="project_id=$PROJECT_ID"
```

## Step 6 - Test it
```bash
# Get the backend URL
terraform output backend_url

# Health check
curl <backend_url>/

# Insert a row
curl -X POST <backend_url>/data -H "Content-Type: application/json" \
  -d '{"text": "manual test entry"}'

# Read rows back
curl <backend_url>/data

# Test agent chat (Gemini)
curl -X POST <backend_url>/chat -H "Content-Type: application/json" \
  -d '{"prompt": "Say hello in one sentence."}'

# Manually trigger the ingestor job (don't wait for the daily schedule)
gcloud run jobs execute mpath-ingestor --region us-central1
```

## Step 7 - Watch logs
```bash
gcloud run services logs read mpath-backend --region us-central1 --limit 50
gcloud run jobs executions list --job mpath-ingestor --region us-central1
```

## Step 8 - Tear down when done (avoid ongoing cost)
```bash
cd terraform
terraform destroy -var="project_id=$PROJECT_ID"
```

## What to practice next
- Add a real frontend (React) calling the backend's `/chat` and `/data` endpoints
- Swap the mock documents in `ingestor/main.py` for a real Cloud Storage bucket or API source
- Add Cloud Monitoring alert policies for job failures
- Wire this Terraform into a CI/CD pipeline (Cloud Build trigger on git push)
- Practice IAM least-privilege: try removing a role and see what breaks
- Add a budget alert (see below) so lab experiments don't run up charges

```bash
gcloud billing budgets create --billing-account=YOUR_BILLING_ACCOUNT_ID \
  --display-name="mPath Lab Budget" \
  --budget-amount=20 \
  --threshold-rule=percent=0.5 \
  --threshold-rule=percent=0.9
```
