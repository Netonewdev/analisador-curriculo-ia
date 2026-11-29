import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel

from prompt import INSTRUCOES

load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=120_000))

MODELO = "gemini-3.8-flash"


class Analise(BaseModel):
    """Formato obrigatório da resposta da IA.

    O Gemini recebe esta classe como "molde" (response_schema) e é obrigado a
    responder um JSON com exatamente estes campos. O Pydantic valida a resposta:
    se a IA mandar algo fora do formato, o erro aparece aqui e não lá na frente.
    """

    nota: int
    resumo: str
    requisitos_atendidos: list[str]
    requisitos_faltando: list[str]
    sugestoes: list[str]


def analisar(vaga, curriculo, tentativas=3):
    """Compara o currículo com a vaga e devolve um objeto Analise.

    Se o servidor da IA estiver sobrecarregado (erro 503), tenta de novo
    esperando cada vez mais: 1s, 2s, 4s (backoff exponencial). Insistir de
    imediato só piora a sobrecarga do servidor.
    """
    mensagem = f"VAGA:\n{vaga}\n\nCURRÍCULO:\n{curriculo}"

    for tentativa in range(tentativas):
        try:
            resposta = client.models.generate_content(
                model=MODELO,
                contents=mensagem,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCOES,
                    response_mime_type="application/json",
                    response_schema=Analise,
                ),
            )
            return resposta.parsed

        except errors.ServerError:
            if tentativa == tentativas - 1:
                raise  # era a última tentativa: propaga o erro para quem chamou
            espera = 2**tentativa
            print(f"Servidor ocupado. Tentando de novo em {espera}s...")
            time.sleep(espera)


if __name__ == "__main__":
    from leitor import ler_pdf

    with open("vaga.txt", encoding="utf-8") as arquivo:
        vaga = arquivo.read()
    curriculo = ler_pdf("c.pdf")

    resultado = analisar(vaga, curriculo)

    print(f"\nNota: {resultado.nota}/100")
    print(f"\n{resultado.resumo}")

    print("\nRequisitos atendidos:")
    for item in resultado.requisitos_atendidos:
        print(" +", item)

    print("\nRequisitos faltando:")
    for item in resultado.requisitos_faltando:
        print(" -", item)

    print("\nSugestões:")
    for item in resultado.sugestoes:
        print(" *", item)
