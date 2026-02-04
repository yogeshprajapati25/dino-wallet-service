# Use a light version of Python
FROM python:3.9-slim

# Set the folder inside the container
WORKDIR /app

# Copy the requirements and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all your code (app.py, database.py, etc.)
COPY . .

# Run the app
CMD ["python", "app.py"]