from dotenv import load_dotenv
from google import genai 
from google.genai import types
from google.genai import errors



load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=120_000))  # em milissegundos


print("Chat start here... type 'endchat' to close")

while True:
    ask = input("ask something to AI:")
    if ask == "endchat":            # se digitou endchat
        break
    try:
        systemoutput = client.models.generate_content(
                model="gemini-3.8-flash", 
                contents= ask,
                config= types.GenerateContentConfig(
                    system_instruction="answer in 1 line, within 50 characters"
                ) )
        print("statbot : ", systemoutput.text)            # chamada ao modelo + print da resposta
    except errors.ServerError:
            print("Servidor ocupado, tente de novo em alguns segundos”")            # mensagem de servidor ocupado