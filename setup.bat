@echo off
echo ======================================
echo   DataGuard AI - Quick Setup Script  
echo ======================================
echo.

REM Check Python
echo Checking Python...
python --version
if %errorlevel% neq 0 (
    echo. X Python not found! Please install Python 3.9+
    exit /b 1
)
echo √ Python found
echo.

REM Check Node
echo Checking Node.js...
node --version
if %errorlevel% neq 0 (
    echo X Node.js not found! Please install Node.js 18+
    exit /b 1
)
echo √ Node.js found
echo.

REM Backend setup
echo Setting up Backend...
cd backend

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing Python dependencies...
pip install -r requirements.txt

echo Setting up environment file...
if not exist .env (
    copy .env.example .env
    echo.  Please edit backend\.env and add your OPENAI_API_KEY
)

cd ..

REM Frontend setup
echo.
echo Setting up Frontend...
cd frontend

echo Installing Node dependencies...
call npm install

cd ..

echo.
echo ======================================
echo   √ Setup Complete!                 
echo ======================================
echo.
echo To run the application:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   venv\Scripts\activate
echo   python run.py
echo.
echo Terminal 2 (Frontend):
echo   cd frontend
echo   npm run dev
echo.
echo Then open: http://localhost:5173
echo.
echo.  Don't forget to add OPENAI_API_KEY in backend\.env
echo.

pause
