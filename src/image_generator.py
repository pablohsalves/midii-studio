from PIL import Image, ImageDraw, ImageFont
import textwrap
import io

def hex_to_rgb(hex_color):
    """Converte #FFFFFF para (255, 255, 255)"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def criar_card_instagram(texto, autor, cor_fundo_hex="#1E1E1E", cor_texto_hex="#FFFFFF"):
    """
    Cria uma imagem quadrada (1080x1080) com texto centralizado.
    """
    # 1. Configuração da Imagem
    largura = 1080
    altura = 1080
    cor_fundo = hex_to_rgb(cor_fundo_hex)
    cor_texto = hex_to_rgb(cor_texto_hex)
    
    img = Image.new('RGB', (largura, altura), color=cor_fundo)
    draw = ImageDraw.Draw(img)
    
    # 2. Fonte (Tenta carregar Arial, senão usa padrão)
    try:
        # Tenta usar Arial se estiver no sistema (Windows/Linux comum)
        font_size = 60
        fonte = ImageFont.truetype("arial.ttf", font_size)
        fonte_autor = ImageFont.truetype("arial.ttf", 40)
    except IOError:
        # Fallback se não encontrar fonte
        fonte = ImageFont.load_default()
        fonte_autor = ImageFont.load_default()
        font_size = 20 # Fonte padrão é pequena

    # 3. Quebra o texto em linhas para caber na imagem
    # Ajusta 'width' dependendo do tamanho da fonte. 
    # Para fonte 60, uns 25 caracteres por linha é razoável.
    linhas = textwrap.wrap(texto, width=25)
    
    # 4. Calcula altura total do bloco de texto para centralizar verticalmente
    altura_texto_total = 0
    # Obter altura da linha (bbox)
    bbox = draw.textbbox((0, 0), "A", font=fonte)
    altura_linha = bbox[3] - bbox[1] + 15 # +15 para espaçamento
    
    altura_texto_total = len(linhas) * altura_linha
    
    y_text = (altura - altura_texto_total) / 2
    
    # 5. Desenha o Texto Principal
    for linha in linhas:
        # Calcula largura da linha para centralizar horizontalmente
        bbox_linha = draw.textbbox((0, 0), linha, font=fonte)
        largura_linha = bbox_linha[2] - bbox_linha[0]
        x_text = (largura - largura_linha) / 2
        
        draw.text((x_text, y_text), linha, font=fonte, fill=cor_texto)
        y_text += altura_linha
        
    # 6. Desenha o Autor/Referência (um pouco abaixo)
    bbox_autor = draw.textbbox((0, 0), autor, font=fonte_autor)
    largura_autor = bbox_autor[2] - bbox_autor[0]
    x_autor = (largura - largura_autor) / 2
    draw.text((x_autor, y_text + 40), f"- {autor}", font=fonte_autor, fill=cor_texto)

    # 7. Salva em memória (buffer) para enviar ao Streamlit
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()