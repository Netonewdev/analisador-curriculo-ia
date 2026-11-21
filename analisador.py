
from leitor import ler_pdf
from prompt import INSTRUCOES

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=120_000))


class Analise(BaseModel):
    nota: int
    resumo: str
    requisitos_atendidos: list[str]
    requisitos_faltando: list[str]
    sugestoes: list[str]


def analisar(vaga, curriculo):
    # 1. montar a mensagem (aqui, vaga e curriculo JÁ SÃO TEXTOS)
    mensagem = f"VAGA:\n{vaga}\n\nCURRÍCULO:\n{curriculo}"

    # 2. mandar para o Gemini
    resposta = client.models.generate_content(
        model="gemini-3.8-flash",
        contents= mensagem,
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCOES,
            response_mime_type="application/json",
            response_schema=Analise,
        ),
    )

    # 3. devolver a ficha preenchida
    return resposta.parsed


if __name__ == "__main__":
    with open("vaga.txt", encoding="utf-8") as arquivo:
        vaga = arquivo.read()
    curriculo = ler_pdf("c.pdf")   # leia o seu PDF com o ler_pdf

    resultado = analisar(vaga, curriculo)
    print("Nota:", resultado.nota)
    for sugestao in resultado.sugestoes:
        print("-", sugestao)