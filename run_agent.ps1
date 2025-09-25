\
# Start Ollama service (jei nestartavęs)
Start-Process -FilePath "C:\Program Files\Ollama\ollama.exe" -ArgumentList "serve" -WindowStyle Hidden -ErrorAction SilentlyContinue

# Aktyvuok venv ir paleisk agentą
cd C:\agents\boss-agent
C:\agents\venv\Scripts\activate
python agent.py
