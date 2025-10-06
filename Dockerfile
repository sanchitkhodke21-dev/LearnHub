# Use an official lightweight Python image
FROM python:3.11-slim

# Set working directory
WORKDIR C:\Users\HP\Documents\sol\app

# Avoid buffering logs & pycache
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy dependency file and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose port Flask runs on
EXPOSE 5000

# Command to start your Flask app (edit if your entrypoint differs)
CMD ["python", "app.py"]
