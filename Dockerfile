# Use slim python image
FROM python:3.10-slim

# Create a non-root user for security
RUN useradd -m apiuser
USER apiuser

# Add the user's local bin to the PATH so Docker can find uvicorn
ENV PATH="/home/apiuser/.local/bin:${PATH}"

# Set working directory
WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY --chown=apiuser:apiuser requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY --chown=apiuser:apiuser src/ ./src/

# Expose the port FastAPI runs on
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]