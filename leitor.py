from pypdf import PdfReader


def ler_pdf(file_name):
    
    reader = PdfReader(file_name)
    # "or ''" protege contra páginas em que o pypdf devolve None
    texto_completo = "\n".join([pagina.extract_text() or "" for pagina in reader.pages])

    if not texto_completo.strip():
        raise ValueError(
            "Não foi possível extrair texto deste PDF. "
            "Ele provavelmente é uma imagem escaneada. "
            "Envie um PDF em que o texto possa ser selecionado."
        )

    return texto_completo

if __name__ == "__main__":
    print(ler_pdf("c.pdf"))
