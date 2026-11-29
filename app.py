
import os

import streamlit as st
from dotenv import load_dotenv

st.set_page_config(
    page_title="Analisador de Currículos com IA",
    page_icon="📄",
    layout="wide",
)


load_dotenv()
if not os.getenv("GEMINI_API_KEY"):
    st.error(
        "A chave da API não foi encontrada. Crie um arquivo `.env` na pasta do "
        "projeto com a linha `GEMINI_API_KEY=sua_chave` e recarregue a página."
    )
    st.stop()

from google.genai import errors 

from analisador import analisar  
from leitor import ler_pdf  

CORES = {"alta": "#2e8b57", "media": "#b8860b", "baixa": "#c0392b"}


def faixa_da_nota(nota):
    if nota >= 70:
        return "alta", "Boa compatibilidade"
    if nota >= 40:
        return "media", "Compatibilidade parcial"
    return "baixa", "Baixa compatibilidade"


st.markdown(
    """
    <style>
      .bloco-nota { display:flex; align-items:center; gap:24px; }
      .numero-nota { font-size:64px; font-weight:700; line-height:1; }
      .de-cem { font-size:14px; color:#6b7684; }
      .veredito { font-size:22px; font-weight:700; margin-bottom:6px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Analisador de Currículos com IA")
st.caption("Compare seu currículo com a vaga antes de se candidatar")


if "resultado" not in st.session_state:
    st.session_state.resultado = None

if st.session_state.resultado is None:

    coluna_pdf, coluna_vaga = st.columns([1, 1.2])

    with coluna_pdf:
        st.subheader("1 · Seu currículo")
        curriculo_pdf = st.file_uploader(
            "Arquivo PDF com texto selecionável",
            type=["pdf"],
        )

    with coluna_vaga:
        st.subheader("2 · Texto da vaga")
        texto_vaga = st.text_area(
            "Cole aqui a descrição completa da vaga",
            height=260,
            placeholder="ESTAGIÁRIO(A) DE TI\n\nRequisitos:\n- ...",
        )

    if st.button("Analisar compatibilidade", type="primary"):
        if curriculo_pdf is None or not texto_vaga.strip():
            st.warning("Envie o currículo em PDF e cole o texto da vaga.")
        else:
            try:
                with st.spinner("Lendo o currículo e comparando com a vaga..."):
                    texto_curriculo = ler_pdf(curriculo_pdf)
                    st.session_state.resultado = analisar(texto_vaga, texto_curriculo)
                st.rerun()

            except ValueError as erro:
                # PDF sem texto extraível (RF07)
                st.error(str(erro))
            except errors.ServerError:
                st.error(
                    "O servidor de IA está sobrecarregado no momento. "
                    "Tentamos algumas vezes sem sucesso — aguarde alguns "
                    "segundos e clique em analisar de novo."
                )
            except Exception as erro:
                st.error(f"Não foi possível concluir a análise: {erro}")

    st.caption(
        "Seu currículo não é armazenado após a análise · "
        "Análise feita com a API Google Gemini"
    )


# tela 2
else:
    resultado = st.session_state.resultado
    faixa, veredito = faixa_da_nota(resultado.nota)
    cor = CORES[faixa]

    with st.container(border=True):
        coluna_nota, coluna_resumo = st.columns([1, 4])
        with coluna_nota:
            st.markdown(
                f"<div class='numero-nota' style='color:{cor}'>{resultado.nota}</div>"
                f"<div class='de-cem'>de 100</div>",
                unsafe_allow_html=True,
            )
        with coluna_resumo:
            st.markdown(
                f"<div class='veredito' style='color:{cor}'>{veredito}</div>",
                unsafe_allow_html=True,
            )
            st.write(resultado.resumo)

    coluna_ok, coluna_falta = st.columns(2)

    with coluna_ok:
        with st.container(border=True):
            st.markdown(f"#### :green[✓ Requisitos atendidos]")
            if resultado.requisitos_atendidos:
                for item in resultado.requisitos_atendidos:
                    st.markdown(f"- {item}")
            else:
                st.caption("Nenhum requisito da vaga foi encontrado no currículo.")

    with coluna_falta:
        with st.container(border=True):
            st.markdown(f"#### :red[✗ Requisitos faltando]")
            if resultado.requisitos_faltando:
                for item in resultado.requisitos_faltando:
                    st.markdown(f"- {item}")
            else:
                st.caption("Nenhuma lacuna encontrada para esta vaga.")

    with st.container(border=True):
        st.markdown("#### 💡 Sugestões para esta vaga")
        for numero, item in enumerate(resultado.sugestoes, start=1):
            st.markdown(f"{numero}. {item}")

    if st.button("Nova análise"):
        st.session_state.resultado = None
        st.rerun()
