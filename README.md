#  Productivity Planner

An AI-powered productivity planning web application that helps users create personalized daily schedules and travel itineraries using Hugging Face AI models. Built with FastAPI and Streamlit for an interactive planning experience.

## ✨ Features

- Generate personalized daily schedules
- Create day-by-day travel itineraries
- Save and view plan history
- AI-powered planning with Hugging Face Transformers
- Modern and responsive Streamlit interface
- FastAPI backend integration

## 🛠️ Tech Stack

- Python
- FastAPI
- Streamlit
- Hugging Face Transformers
- PyTorch
- Pydantic
- Requests

## 📂 Project Structure

```text
AI-Productivity-Planner/
│
├── app/
│   ├── main.py
│   ├── planner.py
│   ├── preprocessing.py
│   └── schemas.py
│
├── streamlit_app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/AI-Productivity-Planner.git
cd AI-Productivity-Planner
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment:

**Mac/Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## ▶️ Run the Application

### Start Backend

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### Start Frontend

Open a new terminal and activate the virtual environment again.

```bash
streamlit run streamlit_app.py
```

## 📸 Screenshots

### Home Page
<img width="1344" height="723" alt="home" src="https://github.com/user-attachments/assets/d71ff010-82a6-4d0c-9e3a-1cdd8f1bc2c9" />

### Daily Task Scheduler
<img width="1337" height="671" alt="daily" src="https://github.com/user-attachments/assets/88c10b7d-d6f1-4b7a-b95b-869bef850b0f" />

### Travel Planner
<img width="1357" height="743" alt="trip" src="https://github.com/user-attachments/assets/548fb8b3-84fb-4e52-bfea-ad5d2bc0d44c" />

### History Page
<img width="1366" height="601" alt="history" src="https://github.com/user-attachments/assets/fe43b2c5-a857-423f-b48c-788b832eabaf" />

## Requirements

```text
fastapi
uvicorn
transformers
torch
streamlit
requests
pydantic
accelerate
sentencepiece
```

##By

**Phoo Pyae Thaw**
