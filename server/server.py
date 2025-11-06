from fastapi import FastAPI
import os
import subprocess

app = FastAPI()

@app.get("/")
def root():
    return {"status": "ok", "message": "Jarvis remote server ready"}

@app.post("/command/{action}")
def execute_command(action: str):
    # Liste de commandes autorisées (sécurité)
    allowed = {
        "docker_restart": "sudo systemctl restart docker",
        "update_system": "sudo apt update && sudo apt upgrade -y",
        "check_disk": "df -h",
    }

    if action not in allowed:
        return {"status": "error", "message": f"Commande non autorisée: {action}"}

    try:
        result = subprocess.getoutput(allowed[action])
        return {"status": "success", "output": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}