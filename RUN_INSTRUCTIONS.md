# How to Run the Hospital Management System via Terminal

## Quick Start (Windows)

### Option 1: Using the Batch File (Easiest)
1. Double-click `start_server.bat` in the project root folder
2. Wait for the message "Running on http://0.0.0.0:5000"
3. Open your browser to `http://localhost:5000`

### Option 2: Using Command Prompt or PowerShell

#### Step 1: Open Terminal
- Press `Win + R`, type `cmd` or `powershell`, press Enter
- OR right-click in the project folder and select "Open in Terminal"

#### Step 2: Navigate to Backend Directory
```bash
cd "C:\Users\swaya\Downloads\AI-Driven Smart Hospital Management System\backend"
```

#### Step 3: Run the Application
```bash
python app.py
```

#### Step 4: Access the Application
- Open your browser
- Go to: `http://localhost:5000`

---

## Detailed Instructions

### Windows PowerShell/CMD

```powershell
# Navigate to project directory
cd "C:\Users\swaya\Downloads\AI-Driven Smart Hospital Management System"

# Navigate to backend
cd backend

# Run the Flask application
python app.py
```

### Windows (Alternative - One Line)
```powershell
cd "C:\Users\swaya\Downloads\AI-Driven Smart Hospital Management System\backend" && python app.py
```

### Linux/Mac Terminal

```bash
# Navigate to project directory
cd ~/Downloads/AI-Driven\ Smart\ Hospital\ Management\ System

# Navigate to backend
cd backend

# Run the Flask application
python3 app.py
# OR
python app.py
```

---

## What You Should See

When the server starts successfully, you'll see output like:

```
Database tables created successfully!
Admin user already exists.
 * Running on http://0.0.0.0:5000
 * Debug mode: off
Press CTRL+C to quit
```

---

## Stopping the Server

- Press `Ctrl + C` in the terminal window
- The server will stop gracefully

---

## Troubleshooting

### "python is not recognized"
- Make sure Python is installed and added to PATH
- Try using `python3` instead of `python`
- Or use full path: `C:\Python3x\python.exe app.py`

### "Module not found"
- Install dependencies: `pip install -r requirements.txt`
- Make sure you're in the project root directory

### "Port 5000 already in use"
- Another application is using port 5000
- Stop that application or change the port in `backend/config.py`

### "Database connection error"
- For SQLite: Should work automatically
- For PostgreSQL: Check database credentials in `backend/config.py`

---

## Default Login Credentials

- **Email:** `admin@hospital.com`
- **Password:** `admin123`

---

## Running in Background (Windows)

To run in background and keep terminal free:

```powershell
Start-Process python -ArgumentList "app.py" -WorkingDirectory "backend"
```

---

## Running with Debug Mode

Edit `backend/config.py` and set:
```python
DEBUG = True
```

Or set environment variable:
```powershell
$env:FLASK_DEBUG="True"
python app.py
```
