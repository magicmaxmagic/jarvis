from fastapi import FastAPI
import subprocess

app = FastAPI()

@app.get("/")
def root():
    return {"status": "ok", "message": "Jarvis remote server ready"}

@app.post("/command/{action}")
def execute_command(action: str):
    allowed = {
        "docker_restart": "sudo systemctl restart docker",
        "update_system": "sudo apt update && sudo apt upgrade -y",
        "check_disk": "df -h",
        "bonjour": "echo bonjour"
    }

    if action not in allowed:
        print(f"Commande non reconnue: {action}")
        return {"status": "error", "message": f"Commande non autorisée: {action}"}

    if action == "bonjour":
        print("Le client a dit : bonjour")
        return {"status": "success", "output": "Affiché sur le serveur : bonjour"}

    try:
        result = subprocess.getoutput(allowed[action])
        return {"status": "success", "output": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}