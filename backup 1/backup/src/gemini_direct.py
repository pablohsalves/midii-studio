import google.generativeai as genai
import os
from dotenv import load_dotenv
from pathlib import Path
import json

class Midii:
    def __init__(self):
        caminho_atual = Path(__file__).resolve()
        pasta_raiz = caminho_atual.parent.parent
        caminho_env = pasta_raiz / ".env"
        load_dotenv(dotenv_path=caminho_env)

        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("A chave API não foi encontrada.")

        genai.configure(api_key=self.api_key)
        # Configurando para resposta JSON (funciona melhor no flash)
        self.model = genai.GenerativeModel('gemini-2.0-flash', generation_config={"response_mime_type": "application/json"})

    def gerar_pack_estruturado(self, texto_base, tom_voz="Pastoral"):
        """
        Gera um JSON estruturado com o pack de conteúdo.
        """
        prompt = f"""
        Aja como um especialista em mídia social cristã.
        Analise o texto: "{texto_base[:5000]}" (limitado para processamento).
        Tom: {tom_voz}.

        Crie um objeto JSON com as seguintes chaves EXATAS:
        1. "titulo_tema": Um título curto para a série.
        2. "estudo_biblico": Texto completo do estudo (com introdução, 3 pontos e conclusão).
        3. "reels_roteiro": Roteiro passo a passo (visual, áudio, texto).
        4. "legenda_instagram": Legenda pronta com emojis e hashtags.
        5. "carrossel_slides": Uma lista (array) de 5 textos curtos, um para cada slide.
        6. "story_enquete": Pergunta e duas opções de resposta.

        Responda APENAS o JSON.
        """
        try:
            response = self.model.generate_content(prompt)
            # Retorna o texto convertido em dicionário Python
            return json.loads(response.text)
        except Exception as e:
            return {"erro": f"Falha na geração: {e}"}