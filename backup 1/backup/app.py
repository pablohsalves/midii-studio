import streamlit as st
import google.generativeai as genai
import os
import time
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv

# --- 1. CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Midii Studio",
    page_icon="✝️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. CSS "ENTERPRISE DARK" (MANTIDO O VISUAL QUE GOSTASTE) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* Esconde elementos padrão */
    header[data-testid="stHeader"] { background-color: transparent; }
    .stDeployButton, footer, #MainMenu { display: none !important; }
    div[data-testid="stDecoration"] { visibility: hidden; height: 0px; }

    /* Tema Escuro Profissional */
    .stApp { background-color: #0E1117; color: #E6EDF3; }
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
        background-color: #0D1117 !important; border: 1px solid #30363D; color: #FFFFFF !important; border-radius: 6px;
    }
    
    /* Botões Verdes Midii */
    div.stButton > button {
        background-color: #238636; color: white; border: 1px solid rgba(240, 246, 252, 0.1); width: 100%; font-weight: 600;
    }
    div.stButton > button:hover { background-color: #2EA043; }

    /* Containers */
    div[data-testid="stVerticalBlock"] > div[style*="flex-direction: column;"] > div[data-testid="stVerticalBlock"] {
        border: 1px solid #30363D; border-radius: 10px; padding: 15px; background-color: #161B22;
    }
    
    /* Abas Personalizadas */
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { background-color: transparent; border: none; color: #8b949e; }
    .stTabs [aria-selected="true"] { color: #58A6FF; border-bottom: 2px solid #58A6FF; }
</style>
""", unsafe_allow_html=True)

# --- 3. CONFIGURAÇÃO BACKEND ---
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    if "GOOGLE_API_KEY" in st.secrets:
        API_KEY = st.secrets["GOOGLE_API_KEY"]
    else:
        st.error("⚠️ Configure a GOOGLE_API_KEY no arquivo .env")
        st.stop()

genai.configure(api_key=API_KEY)
MODELO_INTERNO = 'gemini-2.0-flash' # Modelo fixo como pedido

# --- 4. ENGENHARIA DE PROMPT (TEOLOGIA SÓLIDA) ---
def gerar_pack_midii(texto_base, tom="Pastoral", tipo_entrada="texto"):
    """
    O Coração do Midii: Gera o pack completo com base nos 5 pilares e ortodoxia.
    """
    prompt_sistema = f"""
    VOCÊ É O MIDII: Um assistente de IA para equipes de mídia cristã.
    
    SUAS DIRETRIZES (GUARD-RAILS):
    1. **Teologia Sólida:** Mantenha a ortodoxia cristã histórica.
    2. **Bíblia:** Use a versão NVI. Nunca invente versículos.
    3. **Tom de Voz:** {tom} (Adapte a linguagem, mas mantenha a reverência).
    4. **Foco:** Alinhe o conteúdo aos 5 pilares: Edificar, Alcançar, Conectar, Servir e Anunciar.

    TAREFA:
    Analise o seguinte conteúdo ({tipo_entrada}) e gere um PACK SEMANAL completo:
    
    ESTRUTURA DE RESPOSTA (Use Markdown claro):
    
    # 1. 📖 ESTUDO BÍBLICO (Para Células/Pequenos Grupos)
    - Título
    - Versículo Chave
    - Contexto Histórico (Breve)
    - 3 Pontos de Aplicação Prática
    
    # 2. 🎥 ROTEIROS DE REELS (2 Opções)
    - Opção 1 (Gancho Viral + Conteúdo + CTA)
    - Opção 2 (Reflexivo + Versículo + CTA)
    
    # 3. 📱 LEGENDA PARA INSTAGRAM
    - Headline chamativa
    - Corpo do texto (Storytelling)
    - Hashtags otimizadas
    
    # 4. 🖼️ CARROSSEL (Estrutura de 5 Slides)
    - Slide 1 (Capa), Slide 2 (Problema), Slide 3 (Bíblia), Slide 4 (Solução), Slide 5 (Chamada).
    
    # 5. ❓ STORIES INTERATIVOS
    - 1 Enquete
    - 1 Pergunta para caixinha
    
    CONTEÚDO BASE:
    {texto_base}
    """
    
    try:
        model = genai.GenerativeModel(MODELO_INTERNO)
        response = model.generate_content(prompt_sistema)
        return response.text
    except Exception as e:
        st.error(f"Erro no processamento: {e}")
        return None

# --- 5. TELA DE LOGIN ---
def login_screen():
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        try:
            st.image("midii-logo.png", width=150)
        except:
            st.markdown("## 💠 MIDII STUDIO")
        
        with st.container():
            st.info("Acesso Restrito - Equipe de Mídia")
            user = st.text_input("Usuário", placeholder="admin")
            pwd = st.text_input("Senha", type="password", placeholder="123")
            if st.button("ACESSAR"):
                if user == "admin" and pwd == "123":
                    st.session_state['logged_in'] = True
                    st.rerun()
                else:
                    st.toast("Acesso negado", icon="🚫")

# --- 6. APLICAÇÃO PRINCIPAL (O FLUXO MIDII) ---
def main_app():
    # Inicializa variáveis de sessão
    if 'pack_gerado' not in st.session_state: st.session_state['pack_gerado'] = None
    
    # BARRA LATERAL
    with st.sidebar:
        try:
            st.image("midii-logo.png", use_container_width=True)
        except:
            st.markdown("### 💠 MIDII")
        
        st.markdown("---")
        menu = st.radio("FLUXO DE TRABALHO", 
            ["🎙️ PASSO 1: Entrada", "⚡ PASSO 2: Pack da Semana", "🗓️ PASSO 3: Planner & Pub"],
            label_visibility="collapsed"
        )
        st.markdown("---")
        st.caption("Biblioteca Inteligente")
        if st.button("📂 Meus Projetos Antigos"):
            st.toast("Módulo de Banco de Dados em desenvolvimento.", icon="🚧")
        
        st.markdown("---")
        if st.button("Sair"):
            st.session_state['logged_in'] = False
            st.rerun()

    # --- PÁGINA: PASSO 1 (GRAVAR OU ENVIAR) ---
    if menu == "🎙️ PASSO 1: Entrada":
        st.title("🎙️ Passo 1: A Matéria-Prima")
        st.markdown("Grave ou envie o áudio da pregação. A IA vai transcrever e identificar a teologia.")
        
        tab_texto, tab_audio = st.tabs(["📝 Texto / Resumo", "🎧 Upload de Áudio"])
        
        with tab_texto:
            st.info("Cole aqui o esboço ou o resumo da mensagem.")
            texto_input = st.text_area("Conteúdo da Pregação:", height=300)
            
            # CONFIGURAÇÃO DE TOM
            c1, c2 = st.columns(2)
            with c1:
                tom_voz = st.selectbox("Estilo Teológico / Tom", ["Pastoral (Acolhedor)", "Jovem (Dinâmico)", "Evangelístico (Chamada)", "Expositivo (Profundo)"])
            with c2:
                st.write("") 
                st.write("")
                if st.button("Salvar e Avançar ➤"):
                    if texto_input:
                        st.session_state['conteudo_base'] = texto_input
                        st.session_state['tom_base'] = tom_voz
                        st.toast("Conteúdo salvo! Vá para o Passo 2.", icon="✅")
                    else:
                        st.warning("Preencha o texto primeiro.")

        with tab_audio:
            st.warning("⚠️ O upload de áudio direto requer processamento em nuvem. Use a aba 'Texto' para teste rápido hoje.")
            audio_file = st.file_uploader("Pregação (MP3/WAV)", type=["mp3", "wav"])
            if audio_file:
                st.audio(audio_file)
                st.button("Transcrever e Analisar (Simulado)")

    # --- PÁGINA: PASSO 2 (GERAR O PACK) ---
    elif menu == "⚡ PASSO 2: Pack da Semana":
        st.title("⚡ Passo 2: O Pack da Semana")
        
        if 'conteudo_base' in st.session_state:
            st.success("Conteúdo base carregado e pronto para processamento.")
            
            if st.button("🚀 GERAR PACK COMPLETO (IA GEMINI)"):
                with st.spinner("Consultando teologia, criando roteiros e formatando..."):
                    resultado = gerar_pack_midii(
                        st.session_state['conteudo_base'], 
                        st.session_state.get('tom_base', 'Pastoral')
                    )
                    st.session_state['pack_gerado'] = resultado
                    st.rerun()
            
            st.markdown("---")
            
            # VISUALIZAÇÃO DO RESULTADO
            if st.session_state['pack_gerado']:
                # Aqui vamos tentar separar visualmente, mas por enquanto mostramos o Markdown renderizado
                col_res1, col_res2 = st.columns([2, 1])
                
                with col_res1:
                    with st.container():
                        st.markdown("### 📦 Conteúdo Gerado")
                        st.markdown(st.session_state['pack_gerado'])
                
                with col_res2:
                    st.info("💡 Dica: Copie os blocos ao lado para o Canva ou CapCut.")
                    st.download_button("📥 Baixar Pack (TXT)", st.session_state['pack_gerado'])
        else:
            st.warning("👈 Por favor, complete o Passo 1 primeiro.")

    # --- PÁGINA: PASSO 3 (PLANNER) ---
    elif menu == "🗓️ PASSO 3: Planner & Pub":
        st.title("🗓️ Passo 3: Organize e Publique")
        st.markdown("Arraste e ajuste o calendário da semana.")
        
        if st.session_state['pack_gerado']:
            # Simulação de Planner Visual com Pandas
            dias_semana = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
            
            # Dados iniciais sugeridos
            dados_planner = {
                "Dia": dias_semana,
                "Formato": ["Carrossel (Ensino)", "Reels (Gancho)", "Stories (Enquete)", "TBT / Foto", "Reels (Convite)", "Livre / Descanso", "Cortes Culto"],
                "Legenda Pronta?": [True, True, True, False, True, False, False],
                "Status": ["Agendado", "Pendente", "Pendente", "Pendente", "Pendente", "—", "—"]
            }
            
            df_planner = pd.DataFrame(dados_planner)
            
            # Tabela editável (O "Visual Planner")
            st.data_editor(
                df_planner,
                column_config={
                    "Status": st.column_config.SelectboxColumn(
                        "Status",
                        options=["Pendente", "Em Edição", "Agendado", "Publicado"],
                        required=True,
                    )
                },
                hide_index=True,
                use_container_width=True
            )
            
            st.markdown("---")
            c1, c2 = st.columns(2)
            with c1:
                st.button("📤 Exportar PDF para Equipe (Em breve)")
            with c2:
                st.button("🔗 Enviar para Canva")
            
        else:
            st.info("Gere o Pack no Passo 2 para liberar o Planner.")

# --- 7. CONTROLE DE ACESSO ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    main_app()
else:
    login_screen()