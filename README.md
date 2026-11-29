# Analisador de Currículos com IA

Aplicação web em **Python + Streamlit** que compara um currículo (PDF) com o texto de uma vaga usando a **API do Google Gemini**, e devolve uma nota de compatibilidade de 0 a 100, os requisitos atendidos e faltantes, e sugestões concretas de melhoria.

O projeto nasceu de um problema real: muitas empresas usam triagem automatizada, e o candidato nunca descobre por que foi descartado. A ideia é fazer essa avaliação **antes** de enviar o currículo.

## Tecnologias

- **Python 3**
- **Streamlit** — interface web
- **API Google Gemini** — análise com IA
- **Pydantic** — valida a resposta da IA contra um esquema obrigatório
- **pypdf** — extração de texto do PDF
- **unittest** — testes automatizados

## Como rodar

```bash
git clone https://github.com/Netonewdev/analisador-curriculo-ia
cd analisador-curriculo-ia

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1

pip install -r requirements.txt
echo "GEMINI_API_KEY=sua_chave_aqui" > .env

streamlit run app.py
```

A chave gratuita é gerada no [Google AI Studio](https://aistudio.google.com/app/apikey).

Para rodar só pela linha de comando, sem interface: `python analisador.py`

## Testes

```bash
python -m unittest -v
```

Os testes **geram os próprios arquivos** de que precisam (um PDF em branco criado na hora), então rodam em qualquer máquina, sem depender de arquivos locais.

## Decisões técnicas

**Resposta da IA validada por esquema.** A classe `Analise` (Pydantic) é enviada ao Gemini como `response_schema`, obrigando a resposta a vir em JSON com os campos certos e os tipos certos. Se a IA responder fora do formato, o erro aparece na hora, e não lá na frente.

**Retry com backoff exponencial.** O modelo usado retorna erro 503 com frequência quando está sobrecarregado. Em vez de falhar na primeira tentativa, o sistema tenta 3 vezes esperando 1s, 2s e 4s. Insistir de imediato só agravaria a sobrecarga do servidor.

**Prompt que avalia qualquer vaga.** As instruções descrevem **como comparar** requisitos com evidências, e não uma lista fixa de tecnologias. A vaga e o currículo entram como dados, então o sistema funciona para qualquer área.

**Regra contra alucinação.** O prompt proíbe explicitamente inventar informações que não estão no currículo. Num teste em que foi enviado um documento que não era currículo, o sistema deu nota 0 e explicou o motivo, em vez de fabricar experiências.

**Falhar alto, não em silêncio.** PDFs escaneados não têm texto extraível. Em vez de mandar uma string vazia para a IA e receber uma análise sem sentido, o sistema interrompe com uma mensagem que diz ao usuário o que fazer.

**Privacidade.** Nenhum currículo é armazenado: a análise acontece em memória e some ao fechar a página. A chave da API fica em `.env`, fora do controle de versão.

## Estrutura

```
analisador-curriculo-ia/
├── app.py             # interface web (Streamlit)
├── analisador.py      # chamada à IA, esquema da resposta e retry
├── leitor.py          # extração de texto do PDF e validação
├── prompt.py          # instruções de avaliação dadas à IA
├── requirements.txt
└── tests/
    └── test_leitor.py
```

## Próximos passos

- Publicar no Streamlit Community Cloud
- Permitir comparar um currículo com várias vagas de uma vez
- Exportar a análise em PDF

## Autor

Francisco — estudante de Análise e Desenvolvimento de Sistemas em Manaus/AM
[GitHub](https://github.com/Netonewdev)
