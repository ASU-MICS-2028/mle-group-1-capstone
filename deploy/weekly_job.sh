#!/bin/sh
# One-time setup of the weekly update (decision 0016). Run from the repo root by someone with Owner rights on the
# team's Google Cloud project. The project ID is not kept in this repo: pass it in.
#   PROJECT=<project-id> EE_PROJECT=<earth-engine-project-id> sh deploy/weekly_job.sh
# EE_PROJECT is the project already registered for Earth Engine (the one in .env); it defaults to PROJECT.
# Whoever runs this needs Owner rights on both projects.
set -eu
: "${PROJECT:?set PROJECT=<project-id>}"
EE_PROJECT="${EE_PROJECT:-$PROJECT}"
REGION=africa-south1
SCHED_REGION=europe-west1                     # Cloud Scheduler is not offered in africa-south1
SA="flood-warning-job@$PROJECT.iam.gserviceaccount.com"
BUCKET="$PROJECT-flood-warning"
OBJ="gs://$BUCKET/predictions_live.parquet"

gcloud services enable earthengine.googleapis.com cloudscheduler.googleapis.com run.googleapis.com --project "$PROJECT"
gcloud iam service-accounts describe "$SA" --project "$PROJECT" >/dev/null 2>&1 ||
  gcloud iam service-accounts create flood-warning-job --project "$PROJECT" --display-name "Ghana flood warning weekly job"
for ROLE in roles/earthengine.viewer roles/serviceusage.serviceUsageConsumer; do
  gcloud projects add-iam-policy-binding "$EE_PROJECT" --member "serviceAccount:$SA" --role "$ROLE" --condition=None -q >/dev/null
done

# Private bucket: the job writes the predictions, the dashboard's service account reads them.
gcloud storage buckets describe "gs://$BUCKET" >/dev/null 2>&1 ||
  gcloud storage buckets create "gs://$BUCKET" --project "$PROJECT" --location "$REGION" --uniform-bucket-level-access
gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$SA" --role roles/storage.objectAdmin -q >/dev/null
RUN_SA=$(gcloud run services describe ghana-flood-warning --region "$REGION" --project "$PROJECT" --format 'value(spec.template.spec.serviceAccountName)')
[ -n "$RUN_SA" ] || RUN_SA="$(gcloud projects describe "$PROJECT" --format 'value(projectNumber)')-compute@developer.gserviceaccount.com"
gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$RUN_SA" --role roles/storage.objectViewer -q >/dev/null

# The job: same image as the dashboard, run as python src/live.py --out gs://...
gcloud run jobs deploy flood-warning-weekly --source . --region "$REGION" --project "$PROJECT" \
  --service-account "$SA" --set-env-vars "EE_PROJECT=$EE_PROJECT" --memory 1Gi --task-timeout 20m --max-retries 1 \
  --command python --args "src/live.py,--out,$OBJ"
gcloud run jobs add-iam-policy-binding flood-warning-weekly --region "$REGION" --project "$PROJECT" \
  --member "serviceAccount:$SA" --role roles/run.invoker -q >/dev/null
gcloud run jobs execute flood-warning-weekly --region "$REGION" --project "$PROJECT" --wait

# Every Monday 06:00 Accra time (GMT).
URI="https://run.googleapis.com/v2/projects/$PROJECT/locations/$REGION/jobs/flood-warning-weekly:run"
gcloud scheduler jobs describe flood-warning-monday --location "$SCHED_REGION" --project "$PROJECT" >/dev/null 2>&1 ||
  gcloud scheduler jobs create http flood-warning-monday --location "$SCHED_REGION" --project "$PROJECT" \
    --schedule "0 6 * * 1" --time-zone "Africa/Accra" --uri "$URI" --http-method POST \
    --oauth-service-account-email "$SA"

# Point the dashboard at the job's file.
gcloud run services update ghana-flood-warning --region "$REGION" --project "$PROJECT" --update-env-vars "LIVE_URL=$OBJ"
echo "done: job flood-warning-weekly, schedule flood-warning-monday, dashboard reads $OBJ"
