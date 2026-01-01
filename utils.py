import subprocess

def send_ussd(code, device_id=None):
    encoded_code = code.replace("#", "%23")
    command = ["adb"]
    if device_id:
        command += ["-s", device_id]
    command += [
        "shell", "am", "start", "-a",
        "android.intent.action.CALL",
        "-d", f"tel:{encoded_code}"
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return {"success": result.returncode == 0, "output": result.stdout}
    except Exception as e:
        return {"success": False, "error": str(e)}
