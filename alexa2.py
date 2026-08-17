import os
import threading
import time
import webbrowser
import tkinter as tk
import speech_recognition as sr
import pyautogui 
import ctypes
import pygetwindow as gw 
from screeninfo import get_monitors 

# ── CONFIGURAÇÕES ─────────────────────────────────────────────────
# As configurações sensíveis (caminhos e URLs internas da empresa) devem
# ser definidas via variáveis de ambiente ou no arquivo config_local.py
# (não versionado — veja config_local.example.py). Nada de dados internos
# fica hardcoded aqui, para permitir publicar este repositório com segurança.
IDIOMA = os.environ.get("EI_IDIOMA", "pt-BR")
CAMINHO_DIGIFORT = os.environ.get(
    "EI_CAMINHO_DIGIFORT",
    r"C:\Program Files (x86)\Digifort\Digifort Enterprise 7.2.0\Surveillance.exe"
)

# Sites de exemplo/genéricos. Sobrescreva com suas próprias URLs internas
# em config_local.py (copie config_local.example.py) ou via variáveis de
# ambiente, sem commitar dados sensíveis no repositório.
SITES = {
    "youtube": "https://www.youtube.com",
    "whatsapp": "https://web.whatsapp.com",
    "gmail": "https://mail.google.com",
    "intranet": os.environ.get("EI_URL_INTRANET", "https://intranet.example.com"),
    "helpdesk": os.environ.get("EI_URL_HELPDESK", "https://helpdesk.example.com"),
    "sistema-interno": os.environ.get("EI_URL_SISTEMA_INTERNO", "https://sistema-interno.example.com"),
}

# Se existir um config_local.py, ele pode sobrescrever/estender SITES e
# demais constantes acima (ex.: SITES.update({...})).
try:
    from config_local import *  # noqa: F401,F403
except ImportError:
    pass

escutando = True  
janelas_blackout = []

# ── FUNÇÕES DE TELA (OTIMIZADAS PARA MULTI-MONITOR) ───────────────
def ativar_blackout():
    global janelas_blackout
    if not janelas_blackout:
        try:
            # Força a atualização da lista de monitores toda vez que ativa
            for m in get_monitors():
                janela = tk.Toplevel(root)
                # Define posição exata e remove decorações do Windows
                janela.geometry(f"{m.width}x{m.height}+{m.x}+{m.y}")
                janela.overrideredirect(True)
                janela.configure(bg="black")
                janela.attributes("-topmost", True)
                janela.config(cursor="none")
                # Impede que a janela apareça na barra de tarefas
                janela.withdraw() 
                janela.deiconify()
                janelas_blackout.append(janela)
            log(f"Blackout: {len(janelas_blackout)} telas apagadas.", "#ff5252")
        except Exception as e:
            log(f"Erro ao mapear monitores: {e}", "#ff5252")

def desativar_blackout():
    global janelas_blackout
    if janelas_blackout:
        for janela in janelas_blackout:
            try:
                janela.destroy()
            except:
                pass
        janelas_blackout = []
        log("Telas restauradas.", "#00e676")

def trazer_para_frente(nome_janela):
    try:
        janelas = [j for j in gw.getAllWindows() if nome_janela.lower() in j.title.lower()]
        if janelas:
            j = janelas[0]
            if j.isMinimized: j.restore()
                
            # Traz para frente usando comando do Windows para evitar falhas de foco
            j.activate()
            return True
    except:
        pass
    return False

# ── PROCESSAMENTO DE COMANDOS ─────────────────────────────────────
def executar_comando(texto):
    t = texto.lower()
    log(f">> Ouvi: {t}", "#5a6070")

    # Comandos de Tela
    if any(x in t for x in ["apagar tela", "desligar tela", "modo escuro", "apaga tudo"]):
        root.after(0, ativar_blackout)
        return

    elif any(x in t for x in ["acender", "ligar tela", "acorda", "mostrar tela", "restaurar"]):
        root.after(0, desativar_blackout)
        return

    elif any(x in t for x in ["bloquear", "bloqueia"]):
        ctypes.windll.user32.LockWorkStation()
        return

    # Comandos de Sistema/TI
    elif any(x in t for x in ["câmera", "camera", "digifort", "monitoramento"]): 
        if not trazer_para_frente("Surveillance"):
            if os.path.exists(CAMINHO_DIGIFORT): 
                log("Iniciando Digifort...", "#b388ff")
                os.startfile(CAMINHO_DIGIFORT)
            else:
                log("Digifort não instalado.", "#ff5252")
        return

    elif any(x in t for x in ["outlook", "e-mail", "email"]):
        os.system("start outlook")
        return

    # Busca em Sites
    for site, url in SITES.items():
        if site in t:
            webbrowser.open(url)
            log(f"Abrindo {site}...", "#00d4ff")
            return

    # Atalhos de Teclado
    if "minimizar" in t: pyautogui.hotkey('win', 'd')
    elif "print" in t: pyautogui.hotkey('win', 'shift', 's')

# ── LÓGICA DE ÁUDIO ───────────────────────────────────────────────
def loop_escuta():
    r = sr.Recognizer()
    # Melhorias na sensibilidade
    r.energy_threshold = 120 
    r.dynamic_energy_threshold = True
    r.pause_threshold = 0.8 # Espera um pouco mais para terminar a frase

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=1)
        log("EI CONTROLE V2: PRONTO", "#00e676")
        
        while True:
            try:
                set_estado("ouvindo")
                audio = r.listen(source, timeout=None, phrase_time_limit=5)
                set_estado("processando")
                comando = r.recognize_google(audio, language=IDIOMA)
                executar_comando(comando)
            except sr.UnknownValueError:
                pass # Não entendeu o que foi dito
            except Exception as e:
                time.sleep(1)

# ── INTERFACE GRÁFICA ─────────────────────────────────────────────
def log(msg, color="#e8eaf0"):
    log_box.configure(state="normal")
    log_box.insert("end", f" {msg}\n", msg)
    log_box.tag_config(msg, foreground=color)
    log_box.configure(state="disabled")
    log_box.see("end")

def set_estado(st):
    if st == "ouvindo": orb.config(text="● AGUARDANDO", fg="#00e676")
    elif st == "processando": orb.config(text="○ PROCESSANDO", fg="#b388ff")

root = tk.Tk()
root.title("EI CONTROLE - PLATLOG")
root.geometry("400x520")
root.configure(bg="#0d0f14")

orb = tk.Label(root, text="STATUS", font=("Consolas", 11, "bold"), bg="#0d0f14", fg="#e8eaf0")
orb.pack(pady=10)

log_box = tk.Text(root, bg="#13161e", fg="#e8eaf0", font=("Consolas", 9), 
                  state="disabled", borderwidth=0, padx=10, pady=10)
log_box.pack(fill="both", expand=True, padx=20, pady=20)

threading.Thread(target=loop_escuta, daemon=True).start()
root.mainloop()