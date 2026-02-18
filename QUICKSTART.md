# Quick Start Guide - DataGuard AI

## ✅ Setup Complete!

The dependencies have been installed. Follow these steps to run the application:

## 🚀 Running the Application

### Step 1: Configure Environment

Edit `backend\.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your-key-here
```

### Step 2: Start Backend (Terminal 1)

```bash
cd backend
venv\Scripts\activate
python run.py
```

Backend will run on: **http://localhost:5000**

### Step 3: Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Frontend will run on: **http://localhost:5173**

### Step 4: Open Browser

Navigate to: **http://localhost:5173**

## 📝 Quick Test

1. Upload a CSV file from the home page
2. Wait for automatic validation (all 5 agents run)
3. View results in the validation details page

## 🔧 Note About TensorFlow

TensorFlow is optional and only used for LSTM-based time-series drift detection. The core functionality works without it. If you want to install it:

```bash
cd backend
venv\Scripts\activate
pip install tensorflow>=2.16.1
```

## 🎯 What You Can Do

- **Upload datasets**: CSV, JSON, Excel, Parquet (up to 100MB)
- **View validations**: See all validation runs with status and quality scores
- **Analyze results**: Detailed insights from all 5 AI agents
- **Review alerts**: Critical, high, medium, and low severity issues
- **See repairs**: Auto-repair suggestions with confidence scores

## 📊 The 5 AI Agents

1. **Schema Guardian** - Validates data structure
2. **Drift Detector** - Detects statistical drift
3. **Semantic Validator** - LLM-powered validation (requires OpenAI key)
4. **Auto-Repair** - Automatic fixes with ML
5. **Quality Scorer** - Overall quality assessment

Enjoy using DataGuard AI! 🎉
