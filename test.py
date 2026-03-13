import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"

print("🔍 Preguntándole a Google qué modelos tienes habilitados...\n")
res = requests.get(url).json()

if 'models' in res:
    for model in res['models']:
        if 'generateContent' in model.get('supportedGenerationMethods', []):
            print(f"✅ Habilitado: {model['name']}")
else:
    print("❌ Error con la API Key:", res)