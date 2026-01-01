import subprocess

def send_ussd(code, device_id=None):
    """
    Envoie une commande USSD via ADB à un téléphone Android connecté.
    """
    encoded_code = code.replace("#", "%23").replace("*", "*")
    command = ["adb"]
    if device_id:
        command += ["-s", device_id]  # pour identifier un téléphone spécifique
    command += [
        "shell", "am", "start", "-a",
        "android.intent.action.CALL",
        "-d", f"tel:{encoded_code}"
    ]
    
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return {
            "success": result.returncode == 0,
            "output": result.stdout.strip(),
            "error": result.stderr.strip()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
