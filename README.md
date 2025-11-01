##  README describing setup, libraries used, and how to run locally.

### 1. Setup

 #Backend Setup
   1. Navigate to the backend folder:
   ```bash
     cd backend
   #### Create and activate a virtual environment:
    python3 -m venv venv
    source venv/bin/activate
   ### Install all dependencies:
     pip install -r requirements.txt
 #Frontend Setup
    ### Navigate to the frontend folder:
     cd frontend
   ##Install all dependencies:
     npm install

 ### 2. Libraries Used
    Backend (Python)

    FastAPI → lightweight Python web framework to handle API routes

    Uvicorn → ASGI server for running FastAPI

    Requests → fetches article HTML from given URLs

    BeautifulSoup4 → parses and cleans HTML content

    Scikit-learn → performs TF-IDF keyword extraction

    Pydantic → validates input request models

    Python-Multipart → enables FastAPI to process request payloads

    Frontend (React)

    React → core UI library

    Vite → fast build and development environment

    Axios → for communicating with FastAPI backend

    @react-three/fiber → React renderer for Three.js (3D visualization)

    @react-three/drei → helper utilities for creating 3D scenes easily

 ### 3. How to Run Locally
    # How to Run Locally
     # Step 1: Start the Backend Server
    cd backend
    source venv/bin/activate
    uvicorn main:app --reload --port 8000


    The backend will start at http://127.0.0.1:8000
    Test it by opening that URL — it should return:

  {"message": "Article Topic Analyzer API is running. POST /analyze with {url: ...}"}

     # Step 2: Start the Frontend
    cd frontend
    npm run dev


    The frontend will start at http://localhost:5173
     # Step 3: Use the App

    Open http://localhost:5174 in your browser

    Enter a valid news article URL (e.g., BBC, Reuters, NDTV)

    Click Search — the backend fetches and processes the text

    The returned { word, weight } data is visualized in a 3D word cloud that you can rotate and interact with

    Example JSON response:
    {
        "words": [
            { "word": "royal lodge", "weight": 1.0 },
            { "word": "andrew", "weight": 0.85 },
            { "word": "palace", "weight": 0.73 }
        ],
        "source": "article"
    }
