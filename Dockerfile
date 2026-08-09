# Multi-process Docker container optimized for Hugging Face Spaces & Standalone cloud deployment
FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Install basic system packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download SentenceTransformers all-MiniLM-L6-v2 model weights into container cache during build
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2', device='cpu')"

# Copy application source code
COPY . .

# Make startup script executable
RUN chmod +x /app/start.sh

# Expose ports for FastAPI (8000) and Streamlit (8501 / 7860)
EXPOSE 8000
EXPOSE 8501
EXPOSE 7860

# Default entrypoint script
CMD ["./start.sh"]
