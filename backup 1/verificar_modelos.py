import requests
import os
from dotenv import load_dotenv

# Carrega a tua chave
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

def listar_modelos():
    print("🔍 A perguntar ao Google quais modelos estão disponíveis...")
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            dados = response.json()
            print("\n✅ Modelos que podes usar:")
            encontrou = False
            for modelo in dados.get('models', []):
                # Filtra apenas modelos que geram texto (generateContent)
                if 'generateContent' in modelo.get('supportedGenerationMethods', []):
                    # Limpa o nome para ficar fácil de ler
                    nome_limpo = modelo['name'].replace('models/', '')
                    print(f" -> {nome_limpo}")
                    encontrou = True
            
            if not encontrou:
                print("⚠ Nenhum modelo de texto encontrado.")
        else:
            print(f"❌ Erro ao conectar: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Erro no script: {e}")

if __name__ == "__main__":
    listar_modelos()