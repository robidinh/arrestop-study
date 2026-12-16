# Egyszeri telepítés Windowson (PowerShell). A projektmappából futtasd:
#   powershell -ExecutionPolicy Bypass -File setup.ps1
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Write-Host "Kész. Legközelebb elég ennyi:  .\.venv\Scripts\Activate.ps1"
