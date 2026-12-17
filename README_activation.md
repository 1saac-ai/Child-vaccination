# Activate and Run the Vaccination Dashboard

These instructions are for the project folder:

```text
C:\Users\PC\Desktop\Project
```

Keep `app.py`, `children_vaccination_cleaned.csv`, and `requirements.txt` in this folder. The `.venv` folder contains the project's Python environment.

## First-time setup

Open PowerShell and run:

```powershell
cd "C:\Users\PC\Desktop\Project"
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: -r requirements.txt
```

The `--isolated` option bypasses the local package links that caused pip to try building Pandas from source. The binary-only option asks it to download prebuilt packages.

When activation works, the PowerShell prompt starts with `(.venv)`. Then start the dashboard:

```powershell
python app.py
```

Open this address in your browser:

```text
http://127.0.0.1:8050
```

Keep the PowerShell window open while you use the dashboard. To stop it, press **Ctrl+C** in that window.

## Each time you open a new PowerShell window

Activation lasts only for the current PowerShell session. Repeat:

```powershell
cd "C:\Users\PC\Desktop\Project"
.\.venv\Scripts\Activate.ps1
python app.py
```

## If PowerShell blocks activation

In that same PowerShell window, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate and run the app:

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

## If pip is missing

Activate the environment first, then run:

```powershell
python -m ensurepip --upgrade
python -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: -r requirements.txt
```

If `ensurepip` is unavailable, create another environment without deleting the existing one:

```powershell
py -m venv .venv-dash
.\.venv-dash\Scripts\Activate.ps1
python -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: -r requirements.txt
python app.py
```

When using `.venv-dash`, activate that environment instead each time:

```powershell
cd "C:\Users\PC\Desktop\Project"
.\.venv-dash\Scripts\Activate.ps1
python app.py
```
