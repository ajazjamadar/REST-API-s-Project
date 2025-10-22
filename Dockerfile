# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements.txt file first for better caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the current directory contents into the container at /app
COPY . .

# Expose port 5000
EXPOSE 5000

# Run the Flask app when the container launches
# Use --preload to avoid schema warnings and improve startup time
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--preload", "app:create_app()"]
