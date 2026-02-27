# AI-Powered Interview Integrity Shield

A production-ready prototype for detecting hidden browser cheating tools and behavioral anomalies during online interviews using a Chrome Extension + AI backend. This system relies entirely on behavioral metadata tracking—**no webcam recording or invasive surveillance is used.**

## Architecture Overview

The system architecture flows as follows:

1. **Browser Activity (Chrome Extension)**
   - Monitors user behavior within the browser window.
   - Detects tab switching (Visibility API).
   - Detects copy/paste events.
   - Detects window blur/focus events.
   - Uses `MutationObserver` to detect suspicious injected overlays (e.g., hidden iframes often used by cheating tools with unusually high z-indexes).

2. **Feature Extraction**
   - The extension's `background.js` aggregates these events.
   - Every 30 seconds, it sends the rolled-up metrics (feature vectors) to the AI Backend using a REST API request.

3. **AI Model (FastAPI Backend)**
   - The Python backend receives the behavioral data.
   - The data is passed through a pre-trained **Isolation Forest** anomaly detection model.
   - The model evaluates the features to determine if the behavior is normal (inlier) or anomalous (outlier).

4. **Risk Score**
   - The model's decision function is converted into a 0-100% Risk Score.
   - The score and behavioral data are logged for the candidate's session.

5. **HR Dashboard (Streamlit)**
   - Provides a real-time UI for HR/recruiters to view candidate integrity.
   - Shows the Integrity Score (100 - Risk Score).
   - Displays a Risk Timeline graph to pinpoint when anomalies occurred.
   - Lists the exact detailed log of suspicious activities.

---

## Folder Structure

```
├── backend/                  # AI Backend (FastAPI)
│   ├── app.py                # Server and API endpoints
│   ├── model.py              # Logic to load and use the AI model
│   ├── train.py              # Script to generate synthetic data and train the AI model
│   └── requirements.txt      # Backend dependencies
├── dashboard/                # HR Dashboard (Streamlit)
│   ├── app.py                # Dashboard UI implementation
│   └── requirements.txt      # Dashboard dependencies
├── extension/                # Chrome Extension (Manifest V3)
│   ├── background.js         # Service worker for state/API calls
│   ├── content.js            # Injected script to monitor DOM and behavior
│   ├── manifest.json         # Extension configuration
│   ├── popup.css             # Extension UI styles
│   ├── popup.html            # Extension UI structure
│   ├── popup.js              # Extension UI logic
│   └── icons/                # Extension logos
└── README.md                 # This file
```

---

## Deployment & Run Instructions

### 1. Start the AI Backend
The backend runs on FastAPI and exposes the endpoint `POST /api/analyze`.

```bash
# Navigate to project root
cd "AMD proj"

# Install backend dependencies
pip install -r backend/requirements.txt

# Train the model (creates model.joblib)
python backend/train.py

# Start the FastApi server
uvicorn backend.app:app --reload
```
_The API will run on `http://127.0.0.1:8000`._

### 2. Start the HR Dashboard
The dashboard uses Streamlit to visualize candidate data.

```bash
# Open a new terminal and navigate to project root
cd "AMD proj"

# Install dashboard dependencies
pip install -r dashboard/requirements.txt

# Run the Streamlit app
streamlit run dashboard/app.py
```
_The dashboard will open automatically in your browser (usually `http://localhost:8501`)._

### 3. Load the Chrome Extension
1. Open Google Chrome.
2. Navigate to `chrome://extensions/`.
3. Enable **"Developer mode"** in the top right corner.
4. Click **"Load unpacked"**.
5. Select the `extension/` folder from this project.
6. The extension is now active. Pin it to your taskbar to view the monitoring status.

---

## Testing Guide & Demo Script

Follow these steps to demonstrate the system to judges or stakeholders.

### Setup
1. Ensure both the FastAPI backend and Streamlit dashboard are running.
2. Ensure the Chrome extension is loaded and active.
3. Open a "mock interview test" (e.g., Leetcode, Google Docs, or a blank webpage).

### Simulating Suspicious Behavior (Demo Steps)
The extension sends data to the server **every 30 seconds**. To trigger an anomaly:

1. **Tab Switching**: Rapidly switch between your "interview" tab and another tab (e.g., Google Search) multiple times.
2. **Window Blur**: Click away from the Chrome window entirely (e.g., onto your desktop or another desktop application) and then click back.
3. **Copy/Paste**: Highlight text on the page, press `Ctrl+C` (or `Cmd+C`), and then `Ctrl+V` multiple times.
4. **Overlay Detection (Advanced)**: Open Chrome DevTools (`F12`), go to the Console, and manually inject a hidden overlay to simulate a cheating tool:
   ```javascript
   const div = document.createElement("div");
   div.style.position = "fixed";
   div.style.zIndex = "99999";
   div.style.width = "10px";
   div.style.height = "10px";
   div.style.background = "red";
   document.body.appendChild(div);
   ```

### Verifying the Result
1. Wait approx. 30 seconds for the extension to send the telemetry payload (`console.log` in the extension's background worker will show "Data sent to backend").
2. Switch to the Streamlit HR Dashboard.
3. Click **"Refresh Data"**.
4. You should see the candidate (`cand_001`) appear with a dropped Integrity Score, a spike in the Risk Timeline Graph, and a detailed log showing exactly how many tab switches, copy/pastes, window blurs, and overlays were detected.

---

## 2-Week Development Roadmap (Post-Prototype)

**Week 1: Core Engine Refinement & Security**
- **Day 1-2**: Replace JSON file storage with a robust database (PostgreSQL + SQLAlchemy).
- **Day 3-4**: Enhance the `MutationObserver` to detect sophisticated injected code (e.g., specific known cheating tool DOM signatures).
- **Day 5**: Secure the API (add JWT authentication so only verified sessions can send telemetry).

**Week 2: Advanced AI & Deployment**
- **Day 6-7**: Collect real-world anonymized user data to train a more robust Isolation Forest or Autoencoder model instead of synthetic data.
- **Day 8-9**: Containerize the application (Docker/Docker Compose) for easy cloud deployment (AWS/GCP).
- **Day 10**: Create a full UI for recruiter onboarding and multi-candidate session generation.
