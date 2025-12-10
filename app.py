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
import json

# --- 1. CONFIGURAÇÃO ---
st.set_page_config(
    page_title="Midii Studio Pro", 
    page_icon="💠", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- 2. CSS & ESTILO ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    header[data-testid="stHeader"] {background-color: transparent;}
    .stDeployButton, footer, #MainMenu {display: none !important;}
    .stApp {background-color: #0E1117;}
    section[data-testid="stSidebar"] {background-color: #161B22; border-right: 1px solid #30363D;}
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"], .stDateInput input {
        background-color: #0D1117 !important; border: 1px solid #30363D; color: #E6EDF3 !important; border-radius: 6px;
    }
    div.stButton > button {
        background: linear-gradient(180deg, #238636 0%, #2EA043 100%); color: white; border: 1px solid rgba(240, 246, 252, 0.1); border-radius: 6px; font-weight: 600; width: 100%;
    }
    .kanban-header { padding: 10px; border-radius: 5px; text-align: center; font-weight: bold; margin-bottom: 15px; color: white; }
    
    /* BLOQUEIO DE PLANO */
    .upgrade-card {
        background: #161B22; border: 1px solid #d29922; padding: 40px; border-radius: 12px; text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. CONFIGURAÇÕES ---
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

def check_permission(feature_key):
    """Verifica se o plano atual permite a funcionalidade"""
    user_feats = st.session_state.get('user_features', [])
    return feature_key in user_feats

def show_upgrade_block(feature_name):
    """Mostra tela de bloqueio se não tiver permissão"""
    st.markdown(f"""
    <div class="upgrade-card">
        <h1>🔒 Funcionalidade Bloqueada</h1>
        <p>O recurso <b>{feature_name}</b> está disponível apenas nos planos superiores.</p>
        <p>Fale com o administrador para atualizar seu plano.</p>
    </div>
    """, unsafe_allow_html=True)

# (Funções de geração mantidas - omitidas para brevidade, mas devem estar aqui no código final)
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
    try: return genai.GenerativeModel(MODELO_INTERNO).generate_content(f"Texto bíblico NVI de {ref}").text.strip()
    except: return None
def gerar_pack(c): return genai.GenerativeModel(MODELO_INTERNO).generate_content(f"Gere pack midia igreja para: {c}").text
def extrair_pdf(f): return "".join([p.extract_text() for p in PdfReader(f).pages])
def gerar_word(c): d=Document(); d.add_paragraph(c); b=io.BytesIO(); d.save(b); b.seek(0); return b
def gerar_link_whatsapp(t): return f"https://wa.me/?text={urllib.parse.quote(t)}"
def gerar_qr_code(l):
    qr = qrcode.QRCode(box_size=10, border=2); qr.add_data(l); qr.make(fit=True); img = qr.make_image(fill_color="black", back_color="white"); buf = io.BytesIO(); img.save(buf, format="PNG"); return buf.getvalue()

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
                    user = db.login_user(email, senha) # Retorna (id, email, role, plan)
                    if user:
                        st.session_state.update({
                            'user_id': user[0], 
                            'user_email': user[1], 
                            'user_role': user[2], 
                            'user_plan': user[3],
                            'logged_in': True
                        })
                        # Carregar permissões do plano
                        st.session_state['user_features'] = db.get_user_features(user[3])
                        
                        bk = db.get_brand_kit(user[0])
                        st.session_state['brand_kit'] = {'name': bk[0], 'p_col': bk[1], 's_col': bk[2], 'logo': bk[3]} if bk else None
                        st.rerun()
                    else: st.error("Dados incorretos.")
            with tab_up:
                n_em = st.text_input("Novo Email", key="r_email")
                n_ps = st.text_input("Nova Senha", type="password", key="r_pass")
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("CADASTRAR", use_container_width=True):
                    if db.register_user(n_em, n_ps): st.success("Sucesso! O plano padrão é Start.")

# --- 6. MAIN APP ---
def main_app():
    if 'pack_gerado' not in st.session_state: st.session_state['pack_gerado'] = None
    if 'conteudo_base' not in st.session_state: st.session_state['conteudo_base'] = ""
    
    bk = st.session_state.get('brand_kit') or {'name': 'Minha Igreja', 'p_col': '#1E1E1E', 's_col': '#FFD700', 'logo': None}
    
    # Atualizar permissões (caso tenha mudado no admin)
    st.session_state['user_features'] = db.get_user_features(st.session_state['user_plan'])

    with st.sidebar:
        logo_img = get_logo_image(bk.get('logo'))
        c_l1, c_l2, c_l3 = st.columns([1, 2, 1])
        with c_l2:
            if isinstance(logo_img, str): st.image(logo_img, width=120)
            elif logo_img: st.image(logo_img, width=120)
        
        # Etiqueta do Plano
        plan_color = "#238636" if st.session_state['user_plan'] == "Vision" else "#d29922" if st.session_state['user_plan'] == "Pro" else "#8b949e"
        st.markdown(f"""
        <div style='text-align: center; margin-bottom: 20px;'>
            <span style='background-color: {plan_color}; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: bold;'>
                {st.session_state['user_plan'].upper()}
            </span>
        </div>
        """, unsafe_allow_html=True)

        # Definição do Menu (Admin vê opção extra)
        menu_options = ["Dashboard", "Entrada", "Pack AI", "Social", "Escalas", "Tarefas", "Ferramentas", "Config"]
        menu_icons = ["house", "mic", "lightning", "calendar-check", "people", "kanban", "tools", "gear"]
        
        if st.session_state['user_role'] == 'admin':
            menu_options.insert(0, "Admin")
            menu_icons.insert(0, "shield-lock")

        selected = option_menu(
            menu_title=None,
            options=menu_options,
            icons=menu_icons,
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

    # 0. ADMIN (SÓ PARA ADMINS)
    if selected == "Admin":
        if st.session_state['user_role'] != 'admin':
            st.error("Acesso negado.")
        else:
            st.title("🛡️ Administração do Sistema")
            
            t_fin, t_users = st.tabs(["💰 Planos e Preços", "👥 Gerenciar Usuários"])
            
            with t_fin:
                st.markdown("##### Planos Ativos")
                plans = db.get_plans()
                # Exibir Planos
                cols = st.columns(3)
                for idx, p in enumerate(plans):
                    # p = (name, price, features)
                    with cols[idx].container(border=True):
                        st.markdown(f"### {p[0]}")
                        new_price = st.number_input(f"Valor (R$)", value=p[1], key=f"price_{p[0]}")
                        if st.button("Atualizar Preço", key=f"btn_{p[0]}"):
                            db.update_plan_price(p[0], new_price)
                            st.success("Atualizado!")
                            time.sleep(1); st.rerun()
                        st.caption(f"Features: {len(json.loads(p[2]))} ativas")
            
            with t_users:
                st.markdown("##### Usuários Cadastrados")
                all_users = db.get_all_users()
                # Tabela de Usuários
                df_u = pd.DataFrame(all_users, columns=['ID', 'Email', 'Role', 'Plano Atual'])
                st.dataframe(df_u, use_container_width=True)
                
                with st.expander("✏️ Alterar Plano do Usuário"):
                    u_sel = st.selectbox("Usuário", df_u['ID'], format_func=lambda x: df_u[df_u['ID']==x]['Email'].values[0])
                    p_sel = st.selectbox("Novo Plano", ["Start", "Pro", "Vision"])
                    if st.button("Salvar Alteração"):
                        db.update_user_plan(u_sel, p_sel)
                        st.success(f"Plano alterado para {p_sel}!")
                        time.sleep(1); st.rerun()

    elif selected == "Dashboard":
        st.title(f"Olá, {bk['name']}")
        tasks = db.get_kanban_tasks(st.session_state['user_id'])
        pending = len([t for t in tasks if t[2]=='todo'])
        posts = db.get_social_posts(st.session_state['user_id'])
        next_post = posts[0][1] if posts else "Nenhum"
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Tarefas Pendentes", pending)
        c2.metric("Próximo Post", str(next_post))
        c3.metric("Plano", st.session_state['user_plan'])

    elif selected == "Entrada":
        st.title("🎙️ Entrada")
        t1, t2 = st.tabs(["Texto", "Arquivo"])
        with t1: st.session_state['conteudo_base'] = st.text_area("Texto base", st.session_state['conteudo_base'], height=200)
        with t2:
            f = st.file_uploader("PDF/PPTX")
            if f: st.session_state['conteudo_base'] = extrair_pdf(f); st.success("Lido!")
            
    elif selected == "Pack AI":
        st.title("⚡ Pack IA")
        # VERIFICAÇÃO DE PLANO
        if not check_permission("ai_pack"):
            show_upgrade_block("Pack IA (Inteligência Artificial)")
        else:
            if st.button("Gerar Pack"):
                st.session_state['pack_gerado'] = gerar_pack(st.session_state['conteudo_base']); st.rerun()
            if st.session_state['pack_gerado']:
                st.markdown(st.session_state['pack_gerado'])
                st.download_button("Baixar DOCX", gerar_word(st.session_state['pack_gerado']), "pack.docx")

    elif selected == "Social":
        st.title("📅 Redes Sociais")
        if not check_permission("social"):
            show_upgrade_block("Gestão de Redes Sociais")
        else:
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
        # Escalas disponível no Free, mas vamos manter sem bloqueio
        tab_view, tab_manage = st.tabs(["📅 Visualizar", "⚙️ Gerenciar"])
        with tab_view:
            vols = db.get_volunteers(st.session_state['user_id'])
            if vols:
                st.download_button("🖨️ PDF", gerar_pdf_escala(vols, bk['name']), "escala.pdf")
                df_v = pd.DataFrame(vols, columns=['ID', 'Nome', 'Função', 'Data', 'Evento'])
                df_v['Data'] = pd.to_datetime(df_v['Data']).dt.strftime('%d/%m/%Y')
                st.table(df_v[['Data', 'Evento', 'Nome', 'Função']])
        with tab_manage:
            c_add, c_edit = st.columns(2)
            with c_add:
                with st.form("add_v"):
                    n = st.text_input("Nome"); r = st.selectbox("Função", ["Som", "Projeção", "Câmera", "Luz"]); d = st.date_input("Data"); e = st.selectbox("Evento", ["Culto Domingo", "Culto Quarta", "Jovens"])
                    if st.form_submit_button("Agendar"): db.add_volunteer(st.session_state['user_id'], n, r, d, e); time.sleep(1); st.rerun()
            with c_edit:
                if vols:
                    df_edit = pd.DataFrame(vols, columns=['ID', 'Nome', 'Função', 'Data', 'Evento'])
                    vol_id = st.selectbox("Editar:", df_edit['ID'], format_func=lambda x: f"{df_edit[df_edit['ID']==x]['Nome'].values[0]}")
                    new_role = st.selectbox("Nova Função:", ["Som", "Projeção", "Câmera", "Luz"], key="nr_sel")
                    c1, c2 = st.columns(2)
                    if c1.button("Salvar"): db.update_volunteer_role(vol_id, new_role); st.rerun()
                    if c2.button("Remover"): db.delete_volunteer(vol_id); st.rerun()

    elif selected == "Tarefas":
        st.title("📋 Kanban")
        with st.expander("➕ Nova Tarefa", expanded=False):
            with st.form("nt"):
                c1,c2,c3,c4 = st.columns([4,2,2,1])
                t=c1.text_input("Tarefa"); p=c2.selectbox("Prio",["Alta","Média"]); d=c3.date_input("Prazo")
                if c4.form_submit_button("Add"): db.add_kanban_task(st.session_state['user_id'],t,p,d); st.rerun()
        
        tasks = db.get_kanban_tasks(st.session_state['user_id'])
        c_todo, c_doing, c_done = st.columns(3)
        def render_card(t, col):
            bord = "#d73a49" if t[3]=="Alta" else "#d29922" if t[3]=="Média" else "#2ea043"
            with col.container():
                st.markdown(f"<div style='border-left: 4px solid {bord}; background:#161B22; padding:10px; margin-bottom:8px; border-radius:4px;'><div style='font-weight:600;'>{t[1]}</div><div style='font-size:11px; color:#8b949e;'>📅 {t[4]} • {t[3]}</div></div>", unsafe_allow_html=True)
                b1, b2 = col.columns(2)
                if t[2]=='todo' and b1.button("▶️", key=f"s{t[0]}"): db.update_kanban_status(t[0],'doing'); st.rerun()
                if t[2]=='doing' and b1.button("✅", key=f"f{t[0]}"): db.update_kanban_status(t[0],'done'); st.rerun()
                if b2.button("🗑️", key=f"d{t[0]}"): db.update_kanban_status(t[0],'delete'); st.rerun()
        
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

    elif selected == "Ferramentas":
        st.title("🛠️ Ferramentas")
        if not check_permission("ferramentas"):
            show_upgrade_block("Utilitários (PPTX e WhatsApp)")
        else:
            t1, t2 = st.tabs(["PPTX", "WhatsApp"])
            with t1:
                txt = st.text_area("Texto slides")
                if st.button("Gerar PPTX"): st.download_button("Baixar", gerar_pptx_real(txt.split('\n')), "slides.pptx")
            with t2:
                msg = st.text_input("Mensagem")
                if msg: st.code(gerar_link_whatsapp(msg))

    elif selected == "Config":
        st.title("⚙️ Configuração")
        with st.form("cf"):
            nm = st.text_input("Nome Igreja", bk['name'])
            l = st.file_uploader("Logo")
            if st.form_submit_button("Salvar"):
                lb = l.read() if l else bk.get('logo')
                db.save_brand_kit(st.session_state['user_id'], nm, bk['p_col'], bk['s_col'], lb)
                st.rerun()

if __name__ == "__main__":
    if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False
    if st.session_state['logged_in']: main_app()
    else: login_screen()