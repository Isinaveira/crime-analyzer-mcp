# NYPD Crime Analyzer with MCP & LLM

![Login Screen](docs/screenshots/login.png)

## 📋 Overview

**NYPD Crime Analyzer** is a next-generation intelligence platform that combines real-time data visualization with a Generative AI assistant. Built with **FastAPI**, **React**, and **Ollama**, it uses the **Model Context Protocol (MCP)** to give the LLM direct access to crime data tools.

The system allows users to:
- 🗺️ **Visualize** crime hotspots on an interactive map.
- 💬 **Chat** with an AI assistant that can query the database in real-time.
- 📊 **Analyze** trends, demographics, and time-based patterns.
- 🔒 **Securely** access data via JWT authentication.

## 🚀 Key Features

- **AI-Powered Chat**: An intelligent assistant (Llama 3.1) that doesn't just talk—it *acts*. It can count crimes, find recent incidents, and analyze demographics by calling backend tools.
- **Interactive Map**: Color-coded markers for Felonies, Misdemeanors, and Violations.
- **Modern UI**: A premium, dark-mode interface built with pure CSS (no frameworks like Tailwind) for maximum performance and customizability.
- **Robust Backend**: FastAPI service layer architecture with MongoDB aggregation pipelines.

## 🛠️ Tech Stack

- **Frontend**: React, Vite, Leaflet (Maps), Recharts (Charts), Lucide Icons.
- **Backend**: FastAPI, PyMongo, Pydantic.
- **AI/LLM**: Ollama (running Llama 3.1 locally), MCP (Model Context Protocol).
- **Database**: MongoDB (Geospatial queries).

## 📦 Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB (running locally on port 27017)
- Ollama (running locally with `llama3.1` model pulled)

### 1. Clone the Repository
```bash
git clone https://github.com/Isinaveira/crime-analyzer-mcp.git
cd crime-analyzer-mcp
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

### 4. Database Setup
Ensure MongoDB is running. The app expects a database named `nypd` with a `crimes` collection.
You can ingest data using the provided script (if you have the CSV):
```bash
python backend/scripts/ingest_data.py
```

## 🏃‍♂️ Running the App

### Start Backend
```bash
cd backend
uvicorn app.main:app --reload
```
*Server running at http://localhost:8000*

### Start Frontend
```bash
cd frontend
npm run dev
```
*App running at http://localhost:5173*

### Start Ollama
Ensure Ollama is serving:
```bash
ollama serve
```

## 🧠 Model Context Protocol (MCP)

This project implements a custom MCP processor in `backend/app/mcp/processor.py`.
The LLM has access to the following tools defined in `backend/app/mcp/tools.py`:
- `count_crimes(borough, crime_type, days_ago)`
- `get_recent_crimes(limit, borough)`
- `get_demographic_stats(target, dimension)`
- `get_time_stats(borough)`

## 📸 Screenshots

| Login Page | Dashboard (Concept) |
|------------|---------------------|
| ![Login](docs/screenshots/login.png) | *(Requires Auth)* |

## 📄 License

MIT License.
