# Use a small Python image
FROM python:3.11-slim

# Create app folder
WORKDIR /app

# Copy requirements and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Default command
CMD ["python", "main.py"]

#exposing ports
EXPOSE 8000
CMD ["uvicorn", "ui_server:app", "--host", "0.0.0.0", "--port", "8000"]
EXPOSE 7860


