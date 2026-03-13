# AI Vision OCR API

AI-powered API for processing images, extracting text using OCR, and
analyzing the extracted content with large language models.

The service allows clients to upload images, process them
asynchronously, and retrieve AI-generated results. The system focuses on
reliability and accuracy by separating visual recognition from semantic
analysis.

## Tech Stack

-   Python
-   FastAPI
-   SQLAlchemy
-   OpenAI API
-   Docker / Docker Compose
-   Background Tasks
-   REST API

## Architecture

The system is built around an asynchronous job-processing pipeline.

1.  A client uploads an image.
2.  The API creates a processing job in the database.
3.  The image is stored and processed in the background.
4.  OCR extracts text from the image.
5.  The extracted text is analyzed using an AI model.
6.  The result is stored and can be retrieved via the API.

This design keeps the API responsive while heavy processing happens
asynchronously.

## Key Design Decision

Initially the system attempted to solve tasks directly from uploaded
images in a single step.\
In that approach the model had to both interpret the visual input and
solve the task simultaneously.

This produced inconsistent results.

To improve reliability the pipeline was redesigned into a two-stage
architecture.

### Stage 1 --- OCR

The image is converted into plain text.

### Stage 2 --- Analysis

The extracted text is analyzed by the language model, which focuses
purely on solving the task.

After introducing this separation the effectiveness increased
significantly.\
In most cases the responses are consistently correct because the model
works with clean textual input instead of raw visual data.

## Features

-   Image upload API
-   Asynchronous background processing
-   OCR text extraction
-   AI-based analysis of extracted text
-   Job status tracking
-   API key authentication
-   Rate limiting
-   Configurable token limits for AI models
-   Dockerized environment

## Project Structure

    ai-vision-ocr-api
    │
    ├── controller        API endpoints
    ├── service           Business logic and AI integrations
    ├── models            Database models and schemas
    ├── config            Authentication and database configuration
    ├── core              Shared utilities (rate limiting, token helpers)
    ├── db                Database initialization scripts
    ├── Dockerfile
    ├── docker-compose.yml
    └── main.py

## Running with Docker

Build and start the service:

    docker compose up --build

The API will start at:

    http://localhost:8000

## Running Locally

Install dependencies:

    pip install -r requirements.txt

Run the API:

    uvicorn main:app --reload

## Example Endpoints

### Health check

    GET /api/

### Upload image

    POST /api/upload-image

### Analyze OCR text

    POST /api/ocr-text

### Retrieve completed jobs

    GET /api/jobs

### Acknowledge processed job

    POST /api/jobs/{job_id}/ack
