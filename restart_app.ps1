# Stop any running python processes to clear the port
Stop-Process -Name "python" -Force -ErrorAction SilentlyContinue

# Wait a moment
Start-Sleep -Seconds 1

# Run the app using the virtual environment python
& "e:\AI_Indicator_AntiGravity\.venv\Scripts\python.exe" app.py
