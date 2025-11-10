FROM python:3.9-slim

WORKDIR /app

# Copy requirements first
COPY requirements.txt .
RUN pip install -r requirements.txt

# Create mlruns directory
RUN mkdir -p /app/mlruns

# Copy all application files
COPY . .

# Make ports available
EXPOSE 5000
EXPOSE 5001

# Suppress GitPython refresh warnings inside container
ENV GIT_PYTHON_REFRESH=quiet

# Set environment variables
ENV FLASK_APP=app.py
ENV FLASK_ENV=production
ENV MLFLOW_TRACKING_URI=file:///app/mlruns

# Ensure correct permissions
RUN chmod -R 755 /app

# Run both Flask and MLflow
CMD mlflow ui --backend-store-uri /app/mlruns --host 0.0.0.0 --port 5001 & flask run --host=0.0.0.0