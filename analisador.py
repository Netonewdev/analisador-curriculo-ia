
from leitor import ler_pdf
from prompt import INSTRUCOES

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel


import time
from google.genai import errors


load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=120_000))


class Analise(BaseModel):
    nota: int
    resumo: str
    requisitos_atendidos: list[str]
    requisitos_faltando: list[str]
    sugestoes: list[str]


def analisar(vaga, curriculo, tentativas=3):
    mensagem = f"VAGA:\n{vaga}\n\nCURRÍCULO:\n{curriculo}"

    for tentativa in range(tentativas):
        try:
            resposta = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=mensagem,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCOES,
                    response_mime_type="application/json",
                    response_schema=Analise,
                ),
            )
            v
            return resposta.parsed

        except errors.ServerError:
            if tentativa == tentativas - 1:
                raise
            espera = 2 ** tentativa
            print(f"Servidor ocupado. Tentando de novo em {espera}s...")
            time.sleep(espera)


if __name__ == "__main__":
    with open("vaga.txt", encoding="utf-8") as arquivo:
        vaga = arquivo.read()
    curriculo = ler_pdf("c.pdf")   
    resultado = analisar(vaga, curriculo)
    print("Nota:", resultado.nota)
    for sugestao in resultado.sugestoes:
        print("-", sugestao)





