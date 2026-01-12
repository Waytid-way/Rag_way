#!/bin/bash
# Quick Start Guide for WAY RAG Engine

# Step 1: Navigate to project directory
cd c:\Users\com\Documents\AI_agents

# Step 2: Create Python virtual environment
python -m venv venv

# Step 3: Activate virtual environment
# On Windows:
venv\Scripts\activate

# Step 4: Install dependencies
pip install -r requirements.txt

# Step 5: Copy environment template
copy .env.template .env

# Step 6: Edit .env with your OpenAI API key
# Required: OPENAI_API_KEY=sk-xxxxxxxx...

# Step 7: Start Qdrant (if not already running)
# Option A: Docker
docker run -p 6333:6333 qdrant/qdrant:latest

# Option B: Local installation
# Download and run Qdrant from https://qdrant.tech/

# Step 8: Run the application
python main.py

# The API will be available at:
# - Main API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc

# Step 9: Test the API
# Health check:
curl http://localhost:8000/health

# Example query:
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "How do I reset my password?"}'

# For development with auto-reload:
# uvicorn main:app --reload --host 0.0.0.0 --port 8000

# To run tests:
# pytest test_engine.py -v

# To check code quality:
# flake8 .
# black . --check
