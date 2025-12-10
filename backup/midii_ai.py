import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Pega a chave. Certifica-te que no teu .env o nome é GOOGLE_API_KEY
api_key = os.getenv("GOOGLE_API_KEY")

def gerar_conteudo(texto_usuario):
    if not api_key:
        return {
            "titulo_tema": "Erro de Configuração",
            "resumo": "Não encontrei a API Key no arquivo .env. Verifique se o nome da variável é GOOGLE_API_KEY.",
            "quiz": [],
            "flashcards": []
        }

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')

        prompt_sistema = """
        Tu és um assistente educacional. O teu objetivo é analisar textos e criar material de estudo.
        Retorna APENAS um JSON válido com esta estrutura exata:
        {
            "titulo_tema": "Título curto",
            "resumo": "Resumo do texto",
            "quiz": [
                {"pergunta": "P1", "opcoes": ["A", "B", "C", "D"], "resposta_correta": "A"}
            ],
            "flashcards": [
                {"frente": "Pergunta", "verso": "Resposta"}
            ]
        }
        """

        response = model.generate_content(prompt_sistema + "\nTexto: " + texto_usuario)
        
        # Limpeza do JSON
        texto_limpo = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(texto_limpo)

    except Exception as e:
        print(f"Erro na IA: {e}")
        return None