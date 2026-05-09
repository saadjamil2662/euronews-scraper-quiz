# Use a lightweight Python base image
FROM python:3.10-slim

# Install Chromium (Chrome for Linux) and the ChromeDriver
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Set working directory inside the container
WORKDIR /app

# Copy the requirements file and install python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download required NLTK data for the text summarizer
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"

# Copy the rest of our code into the container
COPY . .

# Expose port 7000 for the API
EXPOSE 7000

# Command to run the API when the container starts
CMD ["python", "app.py"]
