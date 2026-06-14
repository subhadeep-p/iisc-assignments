#!/usr/bin/env bash
# Launch the FastAPI backend (:8000) and Streamlit UI (:8501) in the Codespace.
# Logs go to /tmp/uvicorn.log and /tmp/streamlit.log.
set -euo pipefail
cd "$(dirname "$0")"

echo "Starting FastAPI on :8000 ..."
setsid bash -c 'python -m uvicorn app:app --host 0.0.0.0 --port 8000 > /tmp/uvicorn.log 2>&1' < /dev/null &

# Wait for the backend to import the pipeline (model download + Pinecone attach).
echo "Waiting for backend /health ..."
for i in $(seq 1 90); do
  if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
    echo "Backend is up."
    break
  fi
  sleep 2
done

echo "Starting Streamlit on :8501 ..."
setsid bash -c 'python -m streamlit run ui.py --server.port 8501 --server.address 0.0.0.0 \
    --server.headless true --browser.gatherUsageStats false > /tmp/streamlit.log 2>&1' < /dev/null &

sleep 5
echo "Done. FastAPI -> port 8000, Streamlit -> port 8501."
