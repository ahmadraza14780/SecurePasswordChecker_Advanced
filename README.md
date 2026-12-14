# Advanced Secure Password Checker

## Features
- HTML, CSS and JavaScript frontend
- Python Flask backend
- zxcvbn password strength estimator (score 0-4)
- Have I Been Pwned Pwned Passwords range API breach check using k-anonymity
- Basic requirement indicators and recommendations
- No password database and no password persistence

## Requirements
- Python 3.10 or newer
- VS Code
- Internet connection for package installation and the optional breach check

## Windows PowerShell setup

Open this project folder in VS Code. Open Terminal > New Terminal and run:

```powershell
py --version
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
pip install -r requirements.txt
py app.py
```

If PowerShell blocks activation, run this once for the current terminal/user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Then activate again:

```powershell
.venv\Scripts\Activate.ps1
```

Open this address in your browser:

http://127.0.0.1:5000

Stop the server with Ctrl+C in the VS Code terminal.

## Algorithms and security notes
1. **zxcvbn** estimates password guessability using patterns, dictionaries and common substitutions. It returns a score from 0 to 4. It is a heuristic estimator, not a guarantee.
2. **SHA-1** is used only to create the hash format required by the Pwned Passwords range API. The app sends only the first 5 hexadecimal characters of the hash. It compares the returned suffixes locally. SHA-1 is not used to store passwords.
3. The breach check uses **k-anonymity**: the service receives a partial hash prefix, not the password or complete hash.
4. Password strength analysis is performed by the local Python backend. The app does not save passwords or write them to a database.
5. A clean breach result does not prove a password has never been exposed. The breach dataset may not contain every incident.
6. Do not use real personal passwords for a class demonstration. Do not deploy this development server publicly as-is.
