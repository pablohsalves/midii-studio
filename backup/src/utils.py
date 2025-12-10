import os
import pandas as pd
from datetime import datetime
from gtts import gTTS

class GeradorAudio:
    def __init__(self):
        # Cria a pasta para guardar os áudios se não existir
        if not os.path.exists("audios"):
            os.makedirs("audios")

    def criar_audio(self, texto):
        try:
            # Transforma texto em voz (Português)
            tts = gTTS(text=texto, lang='pt')
            
            # Gera um nome único baseado na hora atual
            nome_arquivo = f"audios/midii_fala_{datetime.now().strftime('%H%M%S')}.mp3"
            
            # Salva o arquivo
            tts.save(nome_arquivo)
            return nome_arquivo
        except Exception as e:
            print(f"Erro ao criar áudio: {e}")
            return None

class BancoDados:
    def __init__(self):
        self.arquivo_db = "historico_conversas.csv"
        
        # Se o arquivo não existir, cria com os cabeçalhos
        if not os.path.exists(self.arquivo_db):
            df = pd.DataFrame(columns=["Data", "Pergunta", "Resposta"])
            df.to_csv(self.arquivo_db, index=False)

    def salvar_interacao(self, pergunta, resposta):
        try:
            nova_linha = {
                "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Pergunta": pergunta,
                "Resposta": resposta
            }
            # Adiciona a nova linha ao CSV existente
            df = pd.DataFrame([nova_linha])
            df.to_csv(self.arquivo_db, mode='a', header=False, index=False)
        except Exception as e:
            print(f"Erro ao salvar no banco: {e}")