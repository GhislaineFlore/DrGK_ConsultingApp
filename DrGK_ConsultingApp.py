"""import streamlit as st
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
st.markdown('
    <style>
    .stButton>button { width: 100%; border-radius: 8px; height: 50px; font-size: 16px; }
    .main-title { text-align: center; color: #1E3A8A; font-size: 32px; font-weight: bold; margin-bottom: 30px; }
    </style>
', unsafe_allow_html=True)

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
    st.markdown("<div class='main-title'>💼 Dr. GK Consulting — Prise de Brief</div>", unsafe_allow_html=True)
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

    st.markdown(f"<div class='main-title'>📝 {txt['titre']} ({st.session_state.type_projet})</div>", unsafe_allow_html=True)
    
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
                    )"""


########################################################

#####CODE AVEC CORRECTION VOICE INDEPENDANT ET LANGUES DU MONDE -----------------------

"""import streamlit as st
from streamlit_mic_recorder import mic_recorder
from openai import OpenAI
from fpdf import FPDF
import io
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="Dr. GK Consulting", page_icon="💻", layout="centered")

# --- INITIALISATION DE L'API OPENAI ---
client = OpenAI(api_key=st.secrets.get("OPENAI_API_KEY", ""))

# --- STYLE VISUEL PERSONNALISÉ ---
st.markdown('
    <style>
    .stButton>button { width: 100%; border-radius: 8px; height: 45px; font-size: 15px; }
    .main-title { text-align: center; color: #1E3A8A; font-size: 32px; font-weight: bold; margin-bottom: 25px; }
    .stTextArea textarea { font-size: 15px; }
    .vocal-box { background-color: #F8FAFC; padding: 10px; border-radius: 8px; border-left: 4px solid #3B82F6; margin-bottom: 15px; }
    </style>
', unsafe_allow_html=True)

# --- FONCTION DE TRADUCTION DYNAMIQUE PAR IA ---
@st.cache_data(show_spinner=False)
def traduire_texte(texte, langue_cible):
    'Utilise OpenAI pour traduire dynamiquement l'interface dans n'importe quelle langue du monde'
    if langue_cible == "Français" or not client.api_key:
        return texte
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"Tu es un traducteur professionnel. Traduis le texte suivant en {langue_cible}. Conserve les variables ou formats spéciaux (ex: 'Dr. GK Consulting'). Renvoie UNIQUEMENT la traduction, sans commentaires."},
                {"role": "user", "content": texte}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return texte # En cas d'erreur, on garde le texte d'origine en français

# --- FONCTION ENVOI EMAIL ---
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

# --- FONCTION POUR GÉRER LE MICROPHONE OPTIONNEL ---
def zone_texte_avec_vocal(label_question, cle_unique, langue_client):
    'Affiche une question avec une option micro dédiée et optionnelle'
    st.markdown(f"##### {label_question}")
    
    # Encadré optionnel pour le micro
    with st.expander(traduire_texte("🎙️ Répondre à la voix (Optionnel)", langue_client), expanded=False):
        audio = mic_recorder(
            start_prompt=traduire_texte("🎙️ Démarrer l'enregistrement", langue_client), 
            stop_prompt=traduire_texte("⏹️ Arrêter", langue_client), 
            key=f"rec_{cle_unique}"
        )
        
        brief_texte = ""
        if audio:
            st.audio(audio['bytes'])
            if client.api_key:
                with st.spinner(traduire_texte("Transcription IA en cours...", langue_client)):
                    audio_file = io.BytesIO(audio['bytes'])
                    audio_file.name = "audio.wav"
                    transcription = client.audio.transcriptions.create(
                        model="whisper-1", 
                        file=audio_file
                    )
                    brief_texte = transcription.text
            else:
                st.error("Clé API manquante pour la fonction vocale.")
    
    # Zone de texte finale (pré-remplie par la voix si utilisée, sinon vide pour saisie clavier)
    valeur_finale = st.text_area(
        label=traduire_texte("Votre réponse (clavier ou modifiable après enregistrement vocal) :", langue_client),
        value=brief_texte,
        key=f"txt_{cle_unique}",
        height=100,
        label_visibility="collapsed"
    )
    st.write("")
    return valeur_finale

# --- GESTION DE LA NAVIGATION ---
if 'page' not in st.session_state:
    st.session_state.page = 'accueil'
    st.session_state.langue = 'Français'
    st.session_state.type_projet = ''

# --- ÉTAPE 1 : PAGE D'ACCUEIL ---
if st.session_state.page == 'accueil':
    st.markdown("<div class='main-title'>💼 Dr. GK Consulting — Prise de Brief</div>", unsafe_allow_html=True)
    st.write("Sélectionnez votre langue pour configurer l'interface complète :")
    
    # Liste complète des langues du monde
    liste_langues = [
        "Français", "English", "Español", "Deutsch", "Italiano", "Português", 
        "Nederlands", "Русский", "العربية", "中文", "日本語", "한국어", "Türkçe"
    ]
    st.session_state.langue = st.selectbox("Langue / Language", liste_langues)
    
    lbl_bienvenue = traduire_texte("Bienvenue. Veuillez choisir le service correspondant à votre démarche :", st.session_state.langue)
    st.write(lbl_bienvenue)
    
    col1, col2 = st.columns(2)
    with col1:
        btn_partenariat = traduire_texte("🤝 Partenariat", st.session_state.langue)
        if st.button(btn_partenariat):
            st.session_state.type_projet = "Partenariat"
            st.session_state.page = 'formulaire'
            st.rerun()
    with col2:
        btn_consultant = traduire_texte("💻 Service Consultant IT Entreprise", st.session_state.langue)
        if st.button(btn_consultant):
            st.session_state.type_projet = "Service Consultant IT Entreprise"
            st.session_state.page = 'formulaire'
            st.rerun()

# --- ÉTAPE 2 : LE FORMULAIRE INTERNATIONALE ---
elif st.session_state.page == 'formulaire':
    L = st.session_state.langue
    
    # Traduction automatique des titres de sections
    titre_page = traduire_texte("Fiche de cadrage simplifiée", L)
    st.markdown(f"<div class='main-title'>📝 {titre_page} ({traduire_texte(st.session_state.type_projet, L)})</div>", unsafe_allow_html=True)
    
    if st.button(traduire_texte("⬅️ Retour", L)):
        st.session_state.page = 'accueil'
        st.rerun()

    # SECTION 1 : INFORMATIONS GÉNÉRALES (Clavier classique)
    st.subheader(traduire_texte("🛠️ Informations générales", L))
    entreprise = st.text_input(traduire_texte("Nom de l'entreprise", L))
    nom_responsable = st.text_input(traduire_texte("Votre Nom & Fonction", L))
    contact = st.text_input(traduire_texte("Contact principal (Email / Tél)", L))
    nom_projet = st.text_input(traduire_texte("Nom du projet (Optionnel)", L))
    
    st.divider()
    
    # SECTION 2 : VOS PROCESSUS ET ATTENTES (Chaque question a son micro optionnel)
    st.subheader(traduire_texte("🎯 Contenu et enjeux du projet", L))
    
    q_obj = traduire_texte("1. Quel est l'objectif principal du projet ?", L)
    obj_projet = zone_texte_avec_vocal(q_obj, "objectif", L)
    
    q_proc = traduire_texte("2. Comment faites-vous aujourd'hui ? (Votre méthode actuelle, Excel, papier...)", L)
    processus = zone_texte_avec_vocal(q_proc, "processus", L)
    
    q_util = traduire_texte("3. Qui va utiliser cet outil au quotidien dans votre équipe, et combien sont-ils ?", L)
    utilisateurs = zone_texte_avec_vocal(q_util, "utilisateurs", L)
    
    q_urg = traduire_texte("4. Que se passe-t-il si on ne fait rien et qu'on laisse la situation actuelle durer ?", L)
    urgence = zone_texte_avec_vocal(q_urg, "urgence", L)
    
    q_risk = traduire_texte("5. Selon vous, quel est le plus grand risque ou blocage à éviter sur ce projet ?", L)
    risque = zone_texte_avec_vocal(q_risk, "risque", L)
    
    st.divider()
    
    # SECTION 3 : CADRAGE FINANCIER ET PLANNING (Saisie classique)
    st.subheader(traduire_texte("💼 Budget, Délais & Disponibilité", L))
    budget = st.text_input(traduire_texte("Budget ou enveloppe budgétaire envisagée", L))
    dates = st.text_input(traduire_texte("Dates clés souhaitées (Date de début et Date limite)", L))
    dispo = st.text_input(traduire_texte("Temps disponible par semaine pour nos réunions et validations (Ex: 2h/semaine)", L))

    # --- SOUUMISSION ET IMPRESSION PDF ---
    st.write("")
    btn_valider = traduire_texte("🚀 Valider et envoyer mon dossier complet à Dr. GK", L)
    if st.button(btn_valider):
        if not entreprise or not nom_responsable:
            st.error(traduire_texte("Veuillez remplir au moins le nom de l'entreprise et votre nom.", L))
        else:
            with st.spinner(traduire_texte("Traitement de votre dossier et envoi en cours...", L)):
                # Création du document PDF (Largeur fixée à 190 pour éviter l'erreur FPDF horizontal space)
                pdf = FPDF()
                pdf.add_page()
                
                # En-tête officielle du cabinet
                pdf.set_font("Arial", "B", 14)
                pdf.cell(190, 8, "DOCUMENT DE CADRAGE PROJET", ln=True, align="C")
                pdf.cell(190, 8, "Expertise IT & Solutions Entreprises", ln=True, align="C")"""


### CODE 3 AVEC DYNAMISME-----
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

# --- CONFIGURATION SÉCURISÉE DE LA PAGE ---
st.set_page_config(page_title="Dr. GK Consulting", page_icon="💻", layout="centered")
client = OpenAI(api_key=st.secrets.get("OPENAI_API_KEY", ""))

# --- GRAPHISME ET DESIGN DES BOUTONS ---
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 8px; height: 48px; font-size: 16px; font-weight: bold; }
    .main-title { text-align: center; color: #1E3A8A; font-size: 32px; font-weight: bold; margin-bottom: 20px; }
    .instruction-box { background-color: #F0FDF4; padding: 12px; border-radius: 8px; border-left: 4px solid #16A34A; margin-bottom: 15px; font-size: 14px; color: #14532D; }
    .vocal-container { background-color: #F8FAFC; padding: 10px; border-radius: 6px; border: 1px dashed #CBD5E1; margin-bottom: 10px; }
    </style>
""", unsafe_allow_html=True)

# --- MOTEUR DE TRADUCTION DYNAMIQUE IA (REMPLACE LE CODE EN DUR) ---
def traduire_interface(texte_source, langue_cible):
    """Traduit dynamiquement n'importe quel texte de l'interface dans la langue choisie par le client"""
    if langue_cible == "Français" or not client.api_key:
        return texte_source
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"Tu es un traducteur professionnel. Traduis le texte suivant en {langue_cible}. Ne change pas les noms propres comme 'Dr. GK Consulting'. Renvoie UNIQUEMENT la traduction brute, sans guillemets ni commentaires."},
                {"role": "user", "content": texte_source}
            ],
            temperature=0.2
        )
        return response.choices.message.content.strip()
    except:
        return texte_source

# --- MOTEUR D'ANALYSE ET GÉNÉRATION DE SOLUTION IA (POUR VOUS EN FRANÇAIS) ---
def generer_solution_ia_en_francais(donnees_client, service):
    """Analyse les réponses du client (quelle que soit sa langue) et génère une proposition en Français"""
    if not client.api_key:
        return "Clé API OpenAI manquante pour générer la solution."
    
    contexte_client = "\n".join([f"- {priorite}: {reponse}" for priorite, reponse in donnees_client])
    
    prompt = f"""
    Tu es l'expert en architecture informatique du cabinet 'Dr. GK Consulting'.
    Analyse le besoin suivant soumis par un client pour un service de type '{service}'. 
    IMPORTANT : Les réponses du client peuvent être dans n'importe quelle langue (italien, anglais, espagnol...). Tu dois les comprendre et rédiger ton rapport UNIQUEMENT en Français.
    
    Voici les détails du brief client :
    {contexte_client}
    
    Rédige un rapport technique complet et structuré en Français :
    1. SYNTHÈSE DU BESOIN & ENJEUX BUSINESS
    2. ARCHITECTURE TECHNIQUE CIBLE PROPOSÉE (Outils, serveurs, frameworks ou Cloud recommandés)
    3. PLAN D'ACTION ESTIMATIF EN 4 ÉTAPES
    4. SÉCURITÉ & CONFORMITÉ (Points de vigilance, RGPD)
    
    Sois pragmatique et direct. N'utilise aucun caractère de mise en forme Markdown complexe (pas d'étoiles *).
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )
        return response.choices.message.content.strip()
    except Exception as e:
        return f"Erreur lors de la génération de la solution technique : {e}"

# --- FONCTION D'ENVOI SMTP ---
def envoyer_email_complet(pdf_client, pdf_solution, nom_entreprise, nom_client):
    try:
        server = smtplib.SMTP_SSL(st.secrets["SMTP_SERVER"], int(st.secrets["SMTP_PORT"]))
        server.login(st.secrets["SENDER_EMAIL"], st.secrets["SENDER_PASSWORD"])
        
        msg = MIMEMultipart()
        msg['From'] = st.secrets["SENDER_EMAIL"]
        msg['To'] = st.secrets["RECEIVER_EMAIL"]
        msg['Subject'] = f"🔔 [Nouveau Brief & Solution IA] : {nom_entreprise} par {nom_client}"
        
        corps = f"Bonjour Dr. GK,\n\nUn nouveau client a validé sa fiche de cadrage.\n\nVous trouverez 2 fichiers PDF joints :\n1. Le brief officiel du client (dans sa langue).\n2. Votre proposition de solution technique préliminaire (générée automatiquement en Français par l'IA).\n\nCabinet Dr. GK Consulting."
        msg.attach(MIMEText(corps, 'plain'))

        part1 = MIMEBase('application', "octet-stream")
        part1.set_payload(pdf_client)
        encoders.encode_base64(part1)
        part1.add_header('Content-Disposition', f'attachment; filename="Brief_Client_{nom_entreprise.replace(" ", "_")}.pdf"')
        msg.attach(part1)

        part2 = MIMEBase('application', "octet-stream")
        part2.set_payload(pdf_solution)
        encoders.encode_base64(part2)
        part2.add_header('Content-Disposition', f'attachment; filename="SOLUTION_IA_Privee_{nom_entreprise.replace(" ", "_")}.pdf"')
        msg.attach(part2)
        
        server.sendmail(st.secrets["SENDER_EMAIL"], st.secrets["RECEIVER_EMAIL"], msg.as_string())
        server.quit()
        return True
    except:
        return False

# --- COMPOSANT QUESTION DYNAMIQUE COMPLÈTE ---
def creer_question_dynamique(label_en_francais, cle_unique, langue_cible):
    # Traduction en temps réel de la question pour le client
    label_traduit = traduire_interface(label_en_francais, langue_cible)
    st.markdown(f"##### {label_traduit}")
    
    instruction = f"💡 **Comment répondre ?** Vous avez le choix : écrivez directement votre réponse au clavier ci-dessous, **OU** ouvrez le volet micro pour dicter votre réponse dans votre langue. Votre voix sera automatiquement transformée en texte et insérée dans le PDF."
    st.markdown(f"<div class='instruction-box'>{traduire_interface(instruction, langue_cible)}</div>", unsafe_allow_html=True)
    
    with st.expander(traduire_interface("🎙️ Option Vocale (Cliquez pour dicter)", langue_cible), expanded=False):
        st.markdown("<div class='vocal-container'>", unsafe_allow_html=True)
        audio = mic_recorder(
            start_prompt=traduire_interface("🎙️ Parler", langue_cible), 
            stop_prompt=traduire_interface("⏹️ Arrêter", langue_cible), 
            key=f"rec_{cle_unique}"
        )
        st.markdown("</div>", unsafe_allow_html=True)
        
        brief_texte = ""
        if audio and client.api_key:
            with st.spinner(traduire_interface("Transcription de votre voix en texte...", langue_cible)):
                audio_file = io.BytesIO(audio['bytes'])
                audio_file.name = "audio.wav"
                # Whisper détecte automatiquement si le client parle italien, espagnol, allemand, etc.
                transcription = client.audio.transcriptions.create(model="whisper-1", file=audio_file)
                brief_texte = transcription.text

    reponse_finale = st.text_area(
        label=traduire_interface("Votre texte final (modifiable au clavier) :", langue_cible),
        value=brief_texte,
        key=f"txt_{cle_unique}",
        height=110
    )
    st.write("---")
    return label_traduit, reponse_finale

# --- GESTION DE LA NAVIGATION ---
if 'page' not in st.session_state:
    st.session_state.page = 'accueil'
    st.session_state.langue = 'Français'
    st.session_state.type_projet = ''

L = st.session_state.langue

# --- ÉTAPE 1 : INTERFACE D'ACCUEIL ---
if st.session_state.page == 'accueil':
    st.markdown("<div class='main-title'>💼 Dr. GK Consulting — Prise de Brief</div>", unsafe_allow_html=True)
    
    st.write("🌍 Choisissez votre langue / Select your language / Scegli la tua lingua :")
    liste_langues = ["Français", "English", "Español", "Italiano", "Deutsch", "Português", "العربية", "中文"]
    nouvelle_langue = st.selectbox("Language select", liste_langues, label_visibility="collapsed")
    
    if nouvelle_langue != st.session_state.langue:
        st.session_state.langue = nouvelle_langue
        st.rerun()

    st.write(traduire_interface("Bienvenue. Veuillez choisir l'option qui correspond à votre démarche :", L))
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button(traduire_interface("🤝 Demande de Partenariat", L)):
            st.session_state.update({'type_projet': 'Partenariat', 'page': 'formulaire'})
            st.rerun()
    with col2:
        if st.button(traduire_interface("💻 Service Consultant IT Entreprise", L)):
            st.session_state.update({'type_projet': 'Consulting IT Entreprise', 'page': 'formulaire'})
            st.rerun()

# --- ÉTAPE 2 : LE FORMULAIRE 100% DYNAMIQUE ---
elif st.session_state.page == 'formulaire':
    st.markdown(f"<div class='main-title'>📝 {traduire_interface('Fiche de cadrage officielle', L)}</div>", unsafe_allow_html=True)
    st.subheader(f"🏷️ {traduire_interface('Service', L)} : {traduire_interface(st.session_state.type_projet, L)} ({L})")
    
    if st.button(traduire_interface("⬅️ Choisir un autre service", L)):
        st.session_state.page = 'accueil'
        st.rerun()
    st.write("")

    # Bloc 1 : Coordonnées
    st.subheader(traduire_interface("🛠️ Informations générales", L))
    entreprise = st.text_input(traduire_interface("Nom de l'entreprise", L))
    nom_responsable = st.text_input(traduire_interface("Votre Nom & Fonction", L))
    contact = st.text_input(traduire_interface("Contact direct (Email / Téléphone)", L))
    nom_projet = st.text_input(traduire_interface("Nom du projet (Si existant)", L))
    st.write("---")

    # Bloc 2 : Questions Métiers dynamiques
    st.subheader(traduire_interface("🎯 Contenu et enjeux business de votre projet", L))
    
    lbl_q1, obj_projet = creer_question_dynamique("1. Quel est l'objectif principal du projet ?", "obj", L)
