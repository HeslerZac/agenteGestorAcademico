import os
import csv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from dotenv import load_dotenv

# SDK de IA (El moderno)
from google import genai

# Librerías de Google Calendar
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Cargar variables de entorno
load_dotenv()

# --- 1. HERRAMIENTAS DEL AGENTE (LAS QUE EJECUTA LA IA) ---

def leer_tareas():
    """Lee el archivo tareas.csv y devuelve su contenido."""
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base, "data", "tareas.csv")
    try:
        with open(path, mode='r', encoding='utf-8') as f:
            return str([r for r in csv.DictReader(f)])
    except Exception as e:
        return f"Error al leer CSV: {e}"

def crear_evento_calendar(tarea: str, curso: str, fecha_iso: str):
    """Crea un evento en Google Calendar 1 hora antes de la entrega."""
    SCOPES = ['https://www.googleapis.com/auth/calendar.events']
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    creds_p = os.path.join(base, 'credentials.json')
    token_p = os.path.join(base, 'token.json')
    
    print(f"\n[🤖 DEBUG] Intentando agendar '{tarea}'...")
    print(f"[🤖 DEBUG] Buscando credenciales en: {creds_p}")
    
    if not os.path.exists(creds_p):
        print(f"[🤖 DEBUG] ❌ EL ARCHIVO FÍSICAMENTE NO ESTÁ AHÍ")
    
    creds = None
    if os.path.exists(token_p):
        creds = Credentials.from_authorized_user_file(token_p, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            try:
                print("[🤖 DEBUG] Abriendo navegador para pedir permisos de Calendar...")
                flow = InstalledAppFlow.from_client_secrets_file(creds_p, SCOPES)
                creds = flow.run_local_server(port=0)
            except Exception as e:
                print(f"[🤖 DEBUG] ❌ Error de Google Auth: {e}")
                return f"❌ Error de Google Auth: {str(e)}"
                
        with open(token_p, 'w') as token: 
            token.write(creds.to_json())

    try:
        service = build('calendar', 'v3', credentials=creds)
        entrega = datetime.fromisoformat(fecha_iso)
        inicio = entrega - timedelta(hours=1)
        event = {
            'summary': f'ENTREGA: {tarea} ({curso})',
            'start': {'dateTime': inicio.isoformat(), 'timeZone': 'America/Guatemala'},
            'end': {'dateTime': entrega.isoformat(), 'timeZone': 'America/Guatemala'},
        }
        res = service.events().insert(calendarId='primary', body=event).execute()
        print(f"[🤖 DEBUG] ✅ Evento inyectado en la nube de Calendar.")
        return f"✅ Evento creado: {res.get('htmlLink')}"
    except Exception as e:
        print(f"[🤖 DEBUG] ❌ Error en la API de Calendar: {e}")
        return f"❌ Error en Calendar: {str(e)}"

def enviar_alerta_gmail(tarea: str, curso: str):
    """Envía un correo de alerta cuando una tarea está por vencer."""
    user = os.getenv("GMAIL_USER")
    pw = os.getenv("GMAIL_APP_PASSWORD").strip()
    dest = os.getenv("USER_EMAIL")
    
    msg = MIMEMultipart()
    msg['From'] = user
    msg['To'] = dest
    msg['Subject'] = f"ALERTA CRÍTICA: {tarea} PENDIENTE"
    msg.attach(MIMEText(f"Agente de IA informa:\n\nLa tarea '{tarea}' del curso '{curso}' requiere tu atención inmediata.", 'plain'))
    
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as s:
            s.starttls()
            s.login(user, pw)
            s.send_message(msg)
        return "✅ Correo enviado con éxito."
    except Exception as e:
        return f"❌ Error SMTP: {str(e)}"

# --- 2. CEREBRO DEL AGENTE (GEMINI IA) ---

def ejecutar_agente_ia():
    print(">>> Iniciando Agente Inteligente Universitario...")
    
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    
    # Cargar las instrucciones de tu archivo Markdown
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        with open(os.path.join(base, "GEMINI.md"), "r", encoding="utf-8") as f:
            instrucciones = f.read()
    except:
        instrucciones = "Eres un asistente académico. Lee las tareas y usa las herramientas para agendar y enviar alertas."

    # Se le pasan las herramientas a la IA
    config_agente = {
        "tools": [leer_tareas, crear_evento_calendar, enviar_alerta_gmail],
        "system_instruction": instrucciones,
        "temperature": 0.2
    }

    print("⏳ La IA está analizando el CSV y tomando decisiones...")
    
    try:
        # Usamos el modelo exacto que vimos que tienes habilitado en tu test
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Inicia tu análisis. Hoy es {datetime.now().isoformat()}. Lee el CSV y ejecuta las herramientas necesarias.",
            config=config_agente
        )
        
        print("\n" + "="*50)
        print("REPORTE FINAL DEL AGENTE IA")
        print("="*50)
        print(response.text)
        print("="*50)
        
    except Exception as e:
        print(f"\n❌ Error al contactar a la IA: {e}")

if __name__ == "__main__":
    ejecutar_agente_ia()