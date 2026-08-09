#!/usr/bin/env bash
# ==============================================================================
# Multi-Process Launcher Script for Algorithmic RAG Engine
# Launches FastAPI backend on port 8000 and Streamlit frontend on port 8501 / 7860
# ==============================================================================

set -e

# Handle termination signals cleanly
trap "echo 'Stopping services...'; kill 0" SIGINT SIGTERM EXIT

echo "------------------------------------------------------------"
echo "🚀 Starting FastAPI Backend Microservice on port 8000..."
echo "------------------------------------------------------------"
uvicorn api.main:app --host 0.0.0.0 --port 8000 &
FASTAPI_PID=$!

# Wait briefly for FastAPI server to initialize
sleep 3

# Determine Streamlit port (Support Hugging Face Spaces port 7860 or default 8501)
PORT=${PORT:-8501}

echo "------------------------------------------------------------"
echo "🌐 Starting Streamlit Frontend Application on port $PORT..."
echo "------------------------------------------------------------"
streamlit run ui/app.py \
    --server.port=$PORT \
    --server.address=0.0.0.0 \
    --server.headless=true \
    --browser.gatherUsageStats=false

# Keep script running while background processes execute
wait $FASTAPI_PID
