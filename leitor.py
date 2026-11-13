from pypdf import PdfReader


def ler_pdf(file_name):
    reader = (PdfReader(file_name))
    texto_completo = "\n".join([pagina.extract_text() for pagina in reader.pages])
    return texto_completo

if __name__ == "__main__":
    print(ler_pdf("c.pdf"))

  