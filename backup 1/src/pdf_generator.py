from fpdf import FPDF
import io

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Midii - Pack de Conteudo Semanal', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Pagina {self.page_no()}', 0, 0, 'C')

def criar_pdf_do_pack(texto_markdown):
    """
    Converte o texto do pack num ficheiro PDF simples.
    """
    pdf = PDFReport()
    pdf.add_page()
    
    # Configura fonte padrão (Arial suporta acentos básicos em latin-1)
    pdf.set_font("Arial", size=11)
    
    # Tratamento básico de texto para evitar erros de codificação
    # Nota: Emojis serão removidos ou substituídos pois FPDF padrão não suporta emojis coloridos
    linhas = texto_markdown.split('\n')
    
    for linha in linhas:
        # Títulos (identificados por #)
        if linha.startswith('# '):
            pdf.set_font("Arial", 'B', 16)
            # Remove emojis grosseiramente para evitar crash no PDF simples
            clean_line = linha.replace('#', '').strip().encode('latin-1', 'replace').decode('latin-1')
            pdf.cell(0, 10, clean_line, 0, 1)
            pdf.ln(2)
        elif linha.startswith('## '):
            pdf.set_font("Arial", 'B', 14)
            clean_line = linha.replace('##', '').strip().encode('latin-1', 'replace').decode('latin-1')
            pdf.cell(0, 10, clean_line, 0, 1)
        elif linha.startswith('### '):
            pdf.set_font("Arial", 'B', 12)
            clean_line = linha.replace('###', '').strip().encode('latin-1', 'replace').decode('latin-1')
            pdf.cell(0, 10, clean_line, 0, 1)
        # Linhas de separação
        elif '---' in linha:
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(5)
        # Texto normal
        else:
            pdf.set_font("Arial", size=11)
            # Encode/Decode para tratar caracteres especiais PT
            clean_line = linha.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 6, clean_line)
            pdf.ln(1)

    # Retorna os bytes do PDF
    return pdf.output(dest='S').encode('latin-1')