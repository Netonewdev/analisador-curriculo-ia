"""Testes da leitura de PDF. Rode da raiz do projeto com: python -m unittest -v

Os testes criam os próprios arquivos de que precisam, em vez de depender de um
PDF que esteja na máquina. Assim eles rodam em qualquer computador.
"""
import os
import unittest

from pypdf import PdfWriter

from leitor import ler_pdf

ARQUIVO_VAZIO = "pdf_de_teste_sem_texto.pdf"
ARQUIVO_INEXISTENTE = "este_arquivo_nao_existe.pdf"


def criar_pdf_sem_texto(caminho):
    """Gera um PDF com uma página em branco — o mesmo efeito de um documento
    escaneado: tem página, mas não tem texto extraível."""
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with open(caminho, "wb") as arquivo:
        writer.write(arquivo)


class TestLerPdf(unittest.TestCase):

    def setUp(self):
        """Roda antes de CADA teste."""
        criar_pdf_sem_texto(ARQUIVO_VAZIO)

    def tearDown(self):
        """Roda depois de CADA teste: limpa o que foi criado."""
        if os.path.exists(ARQUIVO_VAZIO):
            os.remove(ARQUIVO_VAZIO)

    def test_pdf_sem_texto_levanta_erro(self):
        # assertRaises: o bloco abaixo TEM que levantar ValueError.
        # Se não levantar, o teste falha.
        with self.assertRaises(ValueError):
            ler_pdf(ARQUIVO_VAZIO)

    def test_mensagem_de_erro_orienta_o_usuario(self):
        """A mensagem precisa dizer o que fazer, não só que deu errado."""
        with self.assertRaises(ValueError) as contexto:
            ler_pdf(ARQUIVO_VAZIO)
        self.assertIn("texto", str(contexto.exception).lower())

    def test_arquivo_inexistente_levanta_erro(self):
        with self.assertRaises(FileNotFoundError):
            ler_pdf(ARQUIVO_INEXISTENTE)

    def test_pdf_com_texto_devolve_o_conteudo(self):
        """Lê um PDF de verdade, se houver um na pasta do projeto.

        O .gitignore bloqueia PDFs, então em outra máquina esse arquivo não
        existe — por isso o teste é pulado em vez de falhar.
        """
        if not os.path.exists("c.pdf"):
            self.skipTest("c.pdf não está nesta máquina")
        texto = ler_pdf("c.pdf")
        self.assertIsInstance(texto, str)
        self.assertTrue(texto.strip())


if __name__ == "__main__":
    unittest.main()
