import streamlit as st
from streamlit_mic_recorder import mic_recorder
from openai import OpenAI
from fpdf import FPDF
import io
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# --- CONFIGURATION DE LA PAGE (SUR LE NAVIGATEUR) ---
st.set_page_config(page_title="Dr. GK Consulting", page_icon="💻", layout="centered")

# --- INITIALISATION DE L'API OPENAI ---
client = OpenAI(api_key=st.secrets.get("OPENAI_API_KEY", ""))

# --- STYLE VISUEL PERSONNALISÉ ---
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 8px; height: 50px; font-size: 16px; }
    .main-title { text-align: center; color: #1E3A8A; font-size: 32px; font-weight: bold; margin-bottom: 30px; }
    </style>
""", unsafe_index=True)

# --- FONCTION D'ENVOI AUTOMATIQUE PAR EMAIL ---
def envoyer_email_cadre(pdf_data, nom_entreprise, nom_client):
    try:
        server_smtp = st.secrets["SMTP_SERVER"]
        port_smtp = int(st.secrets["SMTP_PORT"])
        expediteur = st.secrets["SENDER_EMAIL"]
        mot_de_passe = st.secrets["SENDER_PASSWORD"]
        destinataire = st.secrets["RECEIVER_EMAIL"]

        msg = MIMEMultipart()
        msg['From'] = expediteur
        msg['To'] = destinataire
        msg['Subject'] = f"🔔 Nouveau Brief Projet : {nom_entreprise} par {nom_client}"
        
        corps = f"Bonjour Dr. GK,\n\nUn nouveau client a complété sa demande via votre application.\nVous trouverez la fiche de cadrage PDF officielle ci-jointe.\n\nCabinet Dr. GK Consulting."
        msg.attach(MIMEText(corps, 'plain'))

        part = MIMEBase('application', "octet-stream")
        part.set_payload(pdf_data)
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename="Brief_DrGK_{nom_entreprise.replace(" ", "_")}.pdf"')
        msg.attach(part)

        server = smtplib.SMTP_SSL(server_smtp, port_smtp)
        server.login(expediteur, mot_de_passe)
        server.sendmail(expediteur, destinataire, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        st.error(f"Erreur technique lors du transfert automatique de l'email : {e}")
        return False

# --- GESTION DE LA NAVIGATION ---
if 'page' not in st.session_state:
    st.session_state.page = 'accueil'
    st.session_state.langue = 'Français'
    st.session_state.type_projet = ''

# --- ÉTAPE 1 : PAGE D'ACCUEIL ---
if st.session_state.page == 'accueil':
    st.markdown("<div class='main-title'>💼 Dr. GK Consulting — Prise de Brief</div>", unsafe_index=True)
    st.write("Sélectionnez l'option qui correspond à votre besoin pour démarrer :")
    
    st.session_state.langue = st.selectbox("Choisissez votre langue / Choose your language", ["Français", "English"])
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🤝 Partenariat"):
            st.session_state.type_projet = "Partenariat"
            st.session_state.page = 'formulaire'
            st.rerun()
    with col2:
        if st.button("💻 Service Consultant IT Entreprise"):
            st.session_state.type_projet = "Service Consultant IT Entreprise"
            st.session_state.page = 'formulaire'
            st.rerun()

# --- ÉTAPE 2 : LE FORMULAIRE DYNAMIQUE ---
elif st.session_state.page == 'formulaire':
    txt = {
        "Français": {"titre": "Fiche Projet", "label_entreprise": "Nom de l'entreprise", "label_nom": "Votre Nom & Fonction", "label_contact": "Contact principal (Email / Tél)", "label_nom_projet": "Nom du projet", "label_obj": "Quel est l'objectif principal ?", "label_process": "Comment faites-vous aujourd'hui ?", "label_utilisateurs": "Qui va l'utiliser et combien sont-ils ?", "label_urgency": "Que se passe-t-il si on ne fait rien ?", "label_risk": "Le plus grand risque à éviter selon vous ?", "label_budget": "Budget envisagé", "label_dates": "Dates clés (Début & Deadline)", "label_dispo": "Temps disponible par semaine pour le projet", "vocal_btn": "🎙️ Enregistrer une réponse vocale au lieu d'écrire", "transcription": "Transcription générée :", "generer": "🚀 Valider et envoyer mon dossier complet à Dr. GK", "retour": "⬅️ Retour"},
        "English": {"titre": "Project Brief", "label_entreprise": "Company Name", "label_nom": "Your Name & Role", "label_contact": "Main Contact (Email / Phone)", "label_nom_projet": "Project Name", "label_obj": "What is the main objective?", "label_process": "How do you do it today?", "label_utilisateurs": "Who will use it and how many are they?", "label_urgency": "What happens if nothing is done?", "label_risk": "Biggest risk to avoid in your opinion?", "label_budget": "Estimated budget", "label_dates": "Key dates (Start & Deadline)", "label_dispo": "Available time per week for the project", "vocal_btn": "🎙️ Record a vocal answer instead of writing", "transcription": "Generated transcription:", "generer": "🚀 Validate and send my brief to Dr. GK", "retour": "⬅️ Back"}
    }[st.session_state.langue]

    st.markdown(f"<div class='main-title'>📝 {txt['titre']} ({st.session_state.type_projet})</div>", unsafe_index=True)
    
    if st.button(txt['retour']):
        st.session_state.page = 'accueil'
        st.rerun()

    # Collecte des informations
    entreprise = st.text_input(txt['label_entreprise'])
    nom_responsable = st.text_input(txt['label_nom'])
    contact = st.text_input(txt['label_contact'])
    nom_projet = st.text_input(txt['label_nom_projet'])
    
    st.divider()
    st.subheader(txt['label_obj'])
    st.write(txt['vocal_btn'])
    
    # Enregistreur microphone
    audio = mic_recorder(start_prompt="🔴 Record", stop_prompt="⏹️ Stop", key='recorder')
    
    brief_texte = ""
    if audio:
        st.audio(audio['bytes'])
        if client.api_key:
            with st.spinner("Transcription en cours..."):
                audio_file = io.BytesIO(audio['bytes'])
                audio_file.name = "audio.wav"
                transcription = client.audio.transcriptions.create(
                    model="whisper-1", 
                    file=audio_file,
                    language="fr" if st.session_state.langue == "Français" else "en"
                )
                brief_texte = transcription.text
        else:
            st.error("Clé API OpenAI manquante pour la transcription.")
            
    obj_projet = st.text_area("Texte du brief (modifiable après transcription) :", value=brief_texte, height=150)
    
    processus = st.text_area(txt['label_process'])
    utilisateurs = st.text_input(txt['label_utilisateurs'])
    urgence = st.text_area(txt['label_urgency'])
    risque = st.text_area(txt['label_risk'])
    
    st.divider()
    budget = st.text_input(txt['label_budget'])
    dates = st.text_input(txt['label_dates'])
    dispo = st.text_input(txt['label_dispo'])

    # --- ENREGISTREMENT, CRÉATION PDF PROFESSIONNEL ET EMAIL ---
    if st.button(txt['generer']):
        if not entreprise or not nom_responsable:
            st.error("Veuillez remplir au moins le nom de l'entreprise et votre nom.")
        else:
            with st.spinner("Traitement du document et envoi de l'email..."):
                # Initialisation de la mise en page PDF
                pdf = FPDF()
                pdf.add_page()
                
                # En-tête professionnelle demandée
                pdf.set_font("Arial", "B", 14)
                pdf.cell(0, 8, "DOCUMENT DE CADRAGE PROJET", ln=True, align="C")
                pdf.cell(0, 8, "Expertise IT & Solutions Entreprises", ln=True, align="C")
                pdf.cell(0, 8, "Cabinet : Dr. GK Consulting", ln=True, align="C")
                pdf.ln(4)
                pdf.cell(0, 0, "", "T", ln=True) # Ligne horizontale
                pdf.ln(10)
                
                # Organisation des données
                data = [
                    (txt['label_entreprise'], entreprise), (txt['label_nom'], nom_responsable),
                    (txt['label_contact'], contact), (txt['label_nom_projet'], nom_projet),
                    (txt['label_obj'], obj_projet), (txt['label_process'], processus),
                    (txt['label_utilisateurs'], utilisateurs), (txt['label_urgency'], urgence),
                    (txt['label_risk'], risque), (txt['label_budget'], budget),
                    (txt['label_dates'], dates), (txt['label_dispo'], dispo)
                ]
                
                for label, val in data:
                    pdf.set_font("Arial", "B", 11)
                    pdf.multi_cell(0, 8, f"{label}:")
                    pdf.set_font("Arial", "", 11)
                    pdf.multi_cell(0, 8, f"{val if val else 'Non spécifié'}")
                    pdf.ln(4)
                    
                pdf_output = pdf.output(dest='S').encode('latin-1', errors='ignore')
                
                # Envoi direct par courriel
                email_envoye = envoyer_email_cadre(pdf_output, entreprise, nom_responsable)
                
                if email_envoye:
                    st.success("✅ Parfait ! Vos données ont été analysées et envoyées au cabinet Dr. GK Consulting.")
                    st.balloons()
                    
                    # Option de téléchargement local (Format : Brief_DrGK_[Nom_Entreprise].pdf)
                    st.download_button(
                        label="📥 Télécharger votre exemplaire (PDF)",
                        data=pdf_output,
                        file_name=f"Brief_DrGK_{entreprise.replace(' ', '_')}.pdf",
                        mime="application/pdf"
                    )
