from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
for modelo in client.models.list():
    print(modelo.name)

for modelo in client.models.list():
    if "generateContent" in modelo.supported_actions:
        print(modelo.name)