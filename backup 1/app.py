import streamlit as st
from streamlit_option_menu import option_menu
import google.generativeai as genai
import os
import pandas as pd
from dotenv import load_dotenv
from pypdf import PdfReader
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from fpdf import FPDF
from docx import Document
import yt_dlp
import requests
import urllib.parse
from datetime import datetime
import database as db 
from PIL import Image, ImageDraw, ImageFont
import io
import qrcode
import time

# --- 1. CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Midii Studio Pro", 
    page_icon="💠", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- 2. CSS PROFISSIONAL ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
    
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    header[data-testid="stHeader"] {background-color: transparent;}
    .stDeployButton, footer, #MainMenu {display: none !important;}
    
    /* Fundo e Containers */
    .stApp {background-color: #0E1117;}
    section[data-testid="stSidebar"] {background-color: #161B22; border-right: 1px solid #30363D;}
    
    /* Inputs */
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"], .stDateInput input {
        background-color: #0D1117 !important;
        border: 1px solid #30363D;
        color: #E6EDF3 !important;
        border-radius: 6px;
    }
    
    /* Botões */
    div.stButton > button {
        background: linear-gradient(180deg, #238636 0%, #2EA043 100%);
        color: white;
        border: 1px solid rgba(240, 246, 252, 0.1);
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.2s ease;
        width: 100%;
    }
    div.stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 12px rgba(46, 160, 67, 0.4);
    }

    /* KANBAN HEADERS */
    .kanban-header {
        padding: 10px;
        border-radius: 5px;
        text-align: center;
        font-weight: bold;
        margin-bottom: 15px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. BACKEND & CONFIG ---
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY and "GOOGLE_API_KEY" in st.secrets: API_KEY = st.secrets["GOOGLE_API_KEY"]
if API_KEY: genai.configure(api_key=API_KEY)
MODELO_INTERNO = 'gemini-2.0-flash'

# --- 4. FUNÇÕES ÚTEIS ---
def get_logo_image(db_logo_bytes=None):
    if db_logo_bytes: return Image.open(io.BytesIO(db_logo_bytes))
    if os.path.exists("midii-logo.png"): return Image.open("midii-logo.png")
    return "https://cdn-icons-png.flaticon.com/512/3063/3063822.png"

def gerar_pptx_real(lista, nome="MIDII"):
    try:
        prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
        for p in lista:
            s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=RGBColor(0,0,0)
            tb=s.shapes.add_textbox(Inches(1),Inches(1.5),Inches(11.3),Inches(4.5)); tf=tb.text_frame; pr=tf.add_paragraph(); pr.text=p; pr.font.size=Pt(44); pr.font.color.rgb=RGBColor(255,255,255); pr.alignment=2
        b=io.BytesIO(); prs.save(b); b.seek(0); return b
    except: return None

def gerar_pdf_escala(dados, nome):
    pdf=FPDF(); pdf.add_page(); pdf.set_font("Arial",'B',16); pdf.cell(0,10,f"ESCALA - {nome}",ln=True,align='C'); pdf.ln(5)
    pdf.set_font("Arial",'B',10); pdf.set_fill_color(220,220,220)
    for h in ["DATA","EVENTO","NOME","FUNCAO"]: pdf.cell(47,10,h,1,0,'C',1)
    pdf.ln(); pdf.set_font("Arial",'',10)
    for r in dados:
        try: d=datetime.strptime(r[3],'%Y-%m-%d').strftime('%d/%m')
        except: d=r[3]
        pdf.cell(47,10,d,1); pdf.cell(47,10,str(r[4])[:20],1); pdf.cell(47,10,r[1],1); pdf.cell(47,10,r[2],1); pdf.ln()
    return pdf.output(dest='S').encode('latin-1')

def buscar_versiculo(ref):
    try: return genai.GenerativeModel(MODELO_INTERNO).generate_content(f"Texto bíblico NVI de {ref}. Apenas texto.").text.strip()
    except: return None
def gerar_pack(c): return genai.GenerativeModel(MODELO_INTERNO).generate_content(f"Gere pack midia igreja para: {c}").text
def extrair_pdf(f): return "".join([p.extract_text() for p in PdfReader(f).pages])
def gerar_word(c): d=Document(); d.add_paragraph(c); b=io.BytesIO(); d.save(b); b.seek(0); return b

# --- 5. TELA DE LOGIN ---
def login_screen():
    c_left, c_center, c_right = st.columns([3, 2, 3])
    with c_center:
        st.markdown("<br><br>", unsafe_allow_html=True)
        with st.container(border=True):
            logo = get_logo_image()
            if isinstance(logo, str): st.image(logo, width=80)
            elif logo: st.image(logo, width=100)
            
            st.markdown("<h2 style='text-align: center;'>Midii Studio</h2>", unsafe_allow_html=True)
            
            tab_in, tab_up = st.tabs(["Entrar", "Criar"])
            with tab_in:
                email = st.text_input("E-mail", key="l_email")
                senha = st.text_input("Senha", type="password", key="l_pass")
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("ENTRAR", use_container_width=True):
                    user = db.login_user(email, senha)
                    if user:
                        st.session_state.update({'user_id': user[0], 'user_email': user[1], 'user_role': user[2], 'logged_in': True})
                        bk = db.get_brand_kit(user[0])
                        st.session_state['brand_kit'] = {'name': bk[0], 'p_col': bk[1], 's_col': bk[2], 'logo': bk[3]} if bk else None
                        st.rerun()
                    else: st.error("Dados incorretos.")
            with tab_up:
                n_em = st.text_input("Novo Email", key="r_email")
                n_ps = st.text_input("Nova Senha", type="password", key="r_pass")
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("CADASTRAR", use_container_width=True):
                    if db.register_user(n_em, n_ps): st.success("Sucesso! Faça login.")

# --- 6. MAIN APP ---
def main_app():
    if 'pack_gerado' not in st.session_state: st.session_state['pack_gerado'] = None
    if 'conteudo_base' not in st.session_state: st.session_state['conteudo_base'] = ""
    
    bk = st.session_state.get('brand_kit') or {'name': 'Minha Igreja', 'p_col': '#1E1E1E', 's_col': '#FFD700', 'logo': None}

    with st.sidebar:
        logo_img = get_logo_image(bk.get('logo'))
        c_l1, c_l2, c_l3 = st.columns([1, 2, 1])
        with c_l2:
            if isinstance(logo_img, str): st.image(logo_img, width=120)
            elif logo_img: st.image(logo_img, width=120)
        
        st.markdown("<div style='text-align: center; color: grey; font-size: 12px; margin-bottom: 20px;'>Sistema v2.1 Pro</div>", unsafe_allow_html=True)

        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Entrada", "Pack AI", "Social", "Escalas", "Tarefas", "Config"],
            icons=["house", "mic", "lightning", "calendar-check", "people", "kanban", "gear"],
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "#161B22"},
                "icon": {"color": "#8b949e", "font-size": "14px"}, 
                "nav-link": {"font-size": "14px", "text-align": "left", "margin": "0px", "color": "#E6EDF3"},
                "nav-link-selected": {"background-color": "#238636"},
            }
        )
        st.markdown("---")
        st.caption(f"👤 {st.session_state['user_email']}")
        if st.button("Sair"): st.session_state['logged_in'] = False; st.rerun()

    # --- PÁGINAS ---
    if selected == "Dashboard":
        st.title(f"Olá, {bk['name']}")
        tasks = db.get_kanban_tasks(st.session_state['user_id'])
        pending = len([t for t in tasks if t[2]=='todo'])
        posts = db.get_social_posts(st.session_state['user_id'])
        next_post = posts[0][1] if posts else "Nenhum"
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Tarefas Pendentes", pending)
        c2.metric("Próximo Post", str(next_post))
        c3.metric("Status", "Online")

    elif selected == "Entrada":
        st.title("🎙️ Entrada")
        t1, t2 = st.tabs(["Texto", "Arquivo"])
        with t1: st.session_state['conteudo_base'] = st.text_area("Texto base", st.session_state['conteudo_base'], height=200)
        with t2:
            f = st.file_uploader("PDF/PPTX")
            if f: st.session_state['conteudo_base'] = extrair_pdf(f); st.success("Lido!")
            
    elif selected == "Pack AI":
        st.title("⚡ Pack IA")
        if st.button("Gerar Pack"):
            st.session_state['pack_gerado'] = gerar_pack(st.session_state['conteudo_base']); st.rerun()
        if st.session_state['pack_gerado']:
            st.markdown(st.session_state['pack_gerado'])
            st.download_button("Baixar DOCX", gerar_word(st.session_state['pack_gerado']), "pack.docx")

    elif selected == "Social":
        st.title("📅 Redes Sociais")
        tc, tl = st.tabs(["Calendário", "Legendas"])
        with tc:
            c1, c2 = st.columns([1, 2])
            with c1:
                with st.form("np"):
                    dt=st.date_input("Data"); pl=st.selectbox("Rede",["Insta","YouTube"]); ct=st.text_area("Conteúdo"); stt=st.selectbox("Status",["Ideia","Agendado"])
                    if st.form_submit_button("Salvar"): db.add_social_post(st.session_state['user_id'], dt, pl, ct, stt); st.rerun()
            with c2:
                pst = db.get_social_posts(st.session_state['user_id'])
                if pst: st.dataframe(pd.DataFrame(pst, columns=['ID','Data','Rede','Conteúdo','Status'])[['Data','Rede','Conteúdo','Status']], hide_index=True, use_container_width=True)

    elif selected == "Escalas":
        st.title("👥 Voluntários")
        
        # Abas para separar a adição da edição
        tab_view, tab_manage = st.tabs(["📅 Visualizar Escala", "⚙️ Gerenciar & Editar"])
        
        with tab_view:
            vols = db.get_volunteers(st.session_state['user_id'])
            if vols:
                st.download_button("🖨️ Baixar PDF", gerar_pdf_escala(vols, bk['name']), "escala.pdf")
                # Exibição bonita
                df_v = pd.DataFrame(vols, columns=['ID', 'Nome', 'Função', 'Data', 'Evento'])
                df_v['Data'] = pd.to_datetime(df_v['Data']).dt.strftime('%d/%m/%Y')
                st.table(df_v[['Data', 'Evento', 'Nome', 'Função']])
            else:
                st.info("Nenhuma escala cadastrada.")

        with tab_manage:
            c_add, c_edit = st.columns(2)
            
            # COLUNA 1: ADICIONAR
            with c_add:
                st.markdown("##### ➕ Adicionar Novo")
                with st.form("add_v"):
                    n = st.text_input("Nome")
                    r = st.selectbox("Função", ["Som", "Projeção", "Câmera", "Transmissão", "Luz", "Fotografia"])
                    d = st.date_input("Data")
                    e = st.selectbox("Evento", ["Culto Domingo", "Culto Quarta", "Jovens", "Especial"])
                    if st.form_submit_button("Agendar"):
                        db.add_volunteer(st.session_state['user_id'], n, r, d, e)
                        st.success("Adicionado!")
                        time.sleep(1); st.rerun()
            
            # COLUNA 2: EDITAR / REMOVER
            with c_edit:
                st.markdown("##### ✏️ Editar Função ou Remover")
                if vols:
                    df_edit = pd.DataFrame(vols, columns=['ID', 'Nome', 'Função', 'Data', 'Evento'])
                    
                    # Selecionar voluntário
                    vol_id = st.selectbox("Selecione o Voluntário:", df_edit['ID'], format_func=lambda x: f"{df_edit[df_edit['ID']==x]['Nome'].values[0]} ({df_edit[df_edit['ID']==x]['Data'].values[0]})")
                    
                    # Pegar função atual
                    curr_role = df_edit[df_edit['ID']==vol_id]['Função'].values[0]
                    st.caption(f"Função atual: {curr_role}")
                    
                    # Nova função
                    new_role = st.selectbox("Nova Função:", ["Som", "Projeção", "Câmera", "Transmissão", "Luz", "Fotografia"], key="nr_sel")
                    
                    c_e1, c_e2 = st.columns(2)
                    if c_e1.button("💾 Salvar Troca"):
                        try:
                            db.update_volunteer_role(vol_id, new_role)
                            st.success("Função atualizada!")
                            time.sleep(1); st.rerun()
                        except AttributeError:
                            st.error("Erro: Adicione 'update_volunteer_role' ao database.py")
                    
                    if c_e2.button("🗑️ Remover"):
                        db.delete_volunteer(vol_id)
                        st.rerun()

    elif selected == "Tarefas":
        st.title("📋 Kanban")
        
        # Adicionar Tarefa
        with st.expander("➕ Nova Tarefa", expanded=False):
            with st.form("nt"):
                c1,c2,c3,c4 = st.columns([4,2,2,1])
                t=c1.text_input("Tarefa"); p=c2.selectbox("Prio",["Alta","Média"]); d=c3.date_input("Prazo")
                if c4.form_submit_button("Add"): db.add_kanban_task(st.session_state['user_id'],t,p,d); st.rerun()

        # Visualização Kanban com Títulos
        tasks = db.get_kanban_tasks(st.session_state['user_id'])
        c_todo, c_doing, c_done = st.columns(3)
        
        # Renderizador de Card
        def render_card(t, col):
            bord = "#d73a49" if t[3]=="Alta" else "#d29922" if t[3]=="Média" else "#2ea043"
            with col.container():
                st.markdown(f"""
                <div style="border-left: 4px solid {bord}; background:#161B22; padding:10px; margin-bottom:8px; border-radius:4px; box-shadow: 0 1px 2px rgba(0,0,0,0.3);">
                    <div style="font-weight:600; font-size:14px;">{t[1]}</div>
                    <div style="font-size:11px; color:#8b949e; margin-top:4px;">📅 {t[4]} • {t[3]}</div>
                </div>
                """, unsafe_allow_html=True)
                b1, b2 = col.columns(2)
                if t[2]=='todo' and b1.button("▶️", key=f"s{t[0]}"): db.update_kanban_status(t[0],'doing'); st.rerun()
                if t[2]=='doing' and b1.button("✅", key=f"f{t[0]}"): db.update_kanban_status(t[0],'done'); st.rerun()
                if b2.button("🗑️", key=f"d{t[0]}"): db.update_kanban_status(t[0],'delete'); st.rerun()

        # COLUNAS COM CABEÇALHOS EXPLÍCITOS
        with c_todo:
            st.markdown("<div class='kanban-header' style='background-color: #d73a49;'>📝 A FAZER</div>", unsafe_allow_html=True)
            for t in tasks: 
                if t[2]=='todo': render_card(t, c_todo)
        
        with c_doing:
            st.markdown("<div class='kanban-header' style='background-color: #d29922;'>🔨 EM ANDAMENTO</div>", unsafe_allow_html=True)
            for t in tasks: 
                if t[2]=='doing': render_card(t, c_doing)
        
        with c_done:
            st.markdown("<div class='kanban-header' style='background-color: #2ea043;'>✅ CONCLUÍDO</div>", unsafe_allow_html=True)
            for t in tasks: 
                if t[2]=='done': render_card(t, c_done)

    elif selected == "Config":
        st.title("⚙️ Configuração")
        with st.form("cf"):
            nm = st.text_input("Nome Igreja", bk['name'])
            l = st.file_uploader("Logo")
            if st.form_submit_button("Salvar"):
                lb = l.read() if l else bk.get('logo')
                db.save_brand_kit(st.session_state['user_id'], nm, bk['p_col'], bk['s_col'], lb)
                st.session_state['brand_kit']['name'] = nm
                if lb: st.session_state['brand_kit']['logo'] = lb
                st.rerun()

if __name__ == "__main__":
    if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
    if st.session_state['logged_in']: main_app()
    else: login_screen()