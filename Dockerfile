# Use official Python slim image
FROM python:3.10-slim

# Set working directory
WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Expose ports for Streamlit and FastAPI
EXPOSE 8501 7001

# Install Tini (init system to manage multiple processes cleanly)
ENV TINI_VERSION v0.19.0
ADD https://github.com/krallin/tini/releases/download/${TINI_VERSION}/tini /tini
RUN chmod +x /tini
ENTRYPOINT ["/tini", "--"]

# Start both FastAPI and Streamlit
CMD ["sh", "-c", "uvicorn app.dataFetcher.main:app --host 0.0.0.0 --port 7001 & streamlit run frontend/main.py --server.port=8501 --server.address=0.0.0.0"]
