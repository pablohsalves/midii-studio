from src.gemini_direct import IdeOnAI
import sys

def main():
    print("\n" + "="*40)
    print("✝️  IDE.ON AI - Gerador de Conteúdo")
    print("="*40)
    
    # 1. Inicialização
    try:
        brain = IdeOnAI()
        print("✅ Sistema conectado ao Google.")
    except Exception as e:
        print(f"❌ ERRO: {e}")
        return

    # 2. Entrada
    print("\n✍️  Digite ou cole o texto da pregação abaixo.")
    print("(Quando terminar, pressione ENTER, depois Ctrl+Z e ENTER novamente para enviar):")
    print("-" * 30)
    
    texto_pregacao = sys.stdin.read()

    if not texto_pregacao.strip():
        print("❌ Nenhum texto inserido. Tente novamente.")
        return

    # 3. Processamento
    print("\n🚀 O Ide.On está pensando... Aguarde...")
    
    prompt = f"""
    Com base neste texto: "{texto_pregacao}"
    
    Crie um Pack de Conteúdo Cristão:
    1. [INSTAGRAM] Título e 5 slides para carrossel.
    2. [REELS] Roteiro de 30s (Gancho, Conteúdo, Chamada).
    3. [FRASE] Uma frase de impacto.
    """
    
    resultado = brain.gerar_conteudo(prompt)

    # 4. Saída
    print("\n" + "="*40)
    print("📢 SEU CONTEÚDO PRONTO:")
    print("="*40)
    print(resultado)
    print("\n✅ Fim da execução.")

if __name__ == "__main__":
    main()