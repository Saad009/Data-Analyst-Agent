# AI Data Analyst Agent

A local AI-powered data analyst that answers business questions in plain English and generates charts and maps automatically. Built on Edge AI principles — your data never leaves your machine.

## Demo
Ask questions like:
- "Which region has the highest revenue?"
- "What is the profit margin by category?"
- "Show me monthly revenue trend"
- "Who is the top sales rep?"
- "Show me revenue by region on a map"

## Why Edge AI?
This tool runs 100% locally — no API keys, no cloud, no data leaving your machine. Built for environments where data privacy is critical, such as GDPR-compliant organisations in Germany.

## Tech Stack
- Python + Streamlit — UI and file upload
- Pandas — data processing and analytics
- Plotly — interactive charts and GIS bubble map
- Ollama — local LLM for natural language understanding

## Setup

### Requirements
- Python 3.11+
- Ollama installed and running

### Install
git clone https://github.com/Saad009/Data-Analyst-Agent.git
cd Data-Analyst-Agent
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt

### Pull Ollama model
ollama pull tinyllama

### Generate sample data
python src/generate_data.py

### Run
streamlit run app.py

## Features
- Upload any CSV or Excel file
- Auto-detects columns and data types
- Answers questions with exact numbers directly from data
- Generates bar, line, pie charts and GIS bubble maps automatically
- Sample German industrial sales dataset included

## Sample Dataset
Simulated German B2B sales data with 500 transactions across 5 regions, 10 products, 5 sales reps and 12 months of 2024.


