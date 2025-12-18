import requests

def check_ollama():
    try:
        # Check version
        resp = requests.get("http://localhost:11434/api/version")
        if resp.status_code == 200:
            print(f"Ollama is running! Version: {resp.json().get('version')}")
        else:
            print(f"Ollama returned status: {resp.status_code}")

        # List models
        resp = requests.get("http://localhost:11434/api/tags")
        if resp.status_code == 200:
            models = resp.json().get('models', [])
            print("\nAvailable models:")
            for m in models:
                print(f" - {m['name']}")
        else:
            print("Could not list models.")
            
    except Exception as e:
        print(f"Error connecting to Ollama: {e}")

if __name__ == "__main__":
    check_ollama()
