import sounddevice as sd
import json, requests
import pyttsx3
import numpy as np
from vosk import Model, KaldiRecognizer
from datetime import datetime

SERVER_URL = "http://192.168.0.45:8000"

model = Model("models/fr")
recognizer = KaldiRecognizer(model, 16000)
engine = pyttsx3.init()
engine.setProperty('rate', 160)

def speak(text):
    print(f"🤖 Jarvis : {text}")
    engine.say(text)
    engine.runAndWait()

def send_remote_command(action):
    try:
        print(f"Envoi de la commande '{action}' au serveur...")
        r = requests.post(f"{SERVER_URL}/command/{action}", timeout=5)
        data = r.json()

        if data.get("status") == "success":
            speak("Commande exécutée avec succès.")
            print("Succès : commande distante exécutée.")
            print(f"Résultat : {data.get('output', '')}")
        else:
            speak("Erreur lors de l'exécution.")
            print("Erreur serveur :", data.get("message", ""))
    except requests.exceptions.Timeout:
        speak("Le serveur ne répond pas.")
        print("Timeout : le serveur n’a pas répondu à temps.")
    except Exception as e:
        speak("Impossible de joindre le serveur.")
        print(f"Erreur de connexion : {e}")

def handle_command(text):
    text = text.lower()

    if "bonjour" in text:
        print("Succès : voix détectée, tu as dit 'bonjour' !")
        speak("Bonjour Maxence, comment puis-je t’aider ?")

        # Envoie la commande 'bonjour' au serveur distant
        send_remote_command("bonjour")

    elif "docker" in text and "redémarre" in text:
        send_remote_command("docker_restart")

    elif "mise à jour" in text or "update" in text:
        send_remote_command("update_system")

    elif "espace disque" in text or "storage" in text:
        send_remote_command("check_disk")

    elif "au revoir" in text or "stop" in text:
        speak("Au revoir Maxence !")
        exit(0)

    else:
        print("❌ Aucun mot clé détecté.")
        speak("Je n’ai pas compris. Peux-tu répéter ?")

def listen():
    print("Jarvis écoute... (Ctrl+C pour arrêter)")
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1) as stream:
        while True:
            data, _ = stream.read(4000)

            # (optionnel) affiche un petit vu-mètre du niveau sonore
            volume_norm = np.linalg.norm(np.frombuffer(data, dtype=np.int16)) / 10000
            print("|" * int(volume_norm), end="\r")

            if recognizer.AcceptWaveform(bytes(data)):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    print(f"\n Tu as dit : {text}")
                    handle_command(text)

if __name__ == "__main__":
    speak("Jarvis est prêt.")
    listen()