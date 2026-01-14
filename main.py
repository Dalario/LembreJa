import customtkinter as ctk
import openpyxl
import webbrowser
import pyautogui
from time import sleep
import random
import threading 
from PIL import Image
from urllib.parse import quote
import re
import tkinter as _tk
import os

def disparo(msg1, msg2, msg3):
    # Lista de mensagens ignorando campos vazios
    lista_mensagens = [m for m in [msg1, msg2, msg3] if m.strip() != ""]
    
    if not lista_mensagens:
        print("Erro: Insira pelo menos uma mensagem.")
        return

    if not os.path.exists('dados.xlsx'):
        print("Arquivo 'dados.xlsx' não encontrado.")
        return

    try:
        # data_only=True para pegar o valor e não a fórmula
        workbook = openpyxl.load_workbook('dados.xlsx', data_only=True)
        aba = workbook.active 
    except Exception as e:
        print(f"Erro ao abrir Excel: {e}")
        return

    # Loop pelos contatos
    for linha in aba.iter_rows(min_row=2, max_row=aba.max_row):
        raw_numero = linha[1].value # Coluna B
        
        if not raw_numero:
            continue

        # Limpa o número (deixa só dígitos)
        numero_str = re.sub(r"\D", "", str(raw_numero)).strip()
        
        if len(numero_str) < 10:
            print(f"Número inválido: {numero_str}")
            continue

        # 1. Escolhe mensagem aleatória
        msg_escolhida = random.choice(lista_mensagens)
        
        # 2. Monta o link e abre
        link = f'https://web.whatsapp.com/send?phone={numero_str}&text={quote(msg_escolhida)}'
        print(f"Enviando para {numero_str}...")
        webbrowser.open(link)
        
        # 3. Espera carregar o zap (ajuste conforme a velocidade da sua internet)
        sleep(18) 

        # 4. Envia via Clipboard para evitar erros de caracteres especiais
        try:
            root = _tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(msg_escolhida)
            root.update()
            root.destroy()

            pyautogui.hotkey('ctrl', 'v')
            sleep(1)
            pyautogui.press('enter')
            sleep(3)
            pyautogui.hotkey('ctrl', 'w') # Fecha a aba do navegador
        except Exception as e:
            print(f"Erro no envio para {numero_str}: {e}")

        # 5. INTERVALO ALEATÓRIO (90s a 180s)
        proximo_tempo = random.randint(90, 180)
        print(f"Mensagem enviada. Próximo disparo em {proximo_tempo} segundos...")
        sleep(proximo_tempo)

    print("Processo de disparo finalizado!")

def iniciar_thread():
    # Inicia o processo sem travar a janela
    btn_disparar.configure(state="disabled", text="Enviando...")
    t = threading.Thread(target=lambda: disparo(texto1.get(), texto2.get(), texto3.get()))
    t.start()

# --- INTERFACE GRÁFICA ---
ctk.set_appearance_mode("light")
janela = ctk.CTk(fg_color="#b3ddee")
janela.title("Aerton Tech - Disparador finUp")
janela.geometry("600x650")
janela.resizable(False, False)

# Logo
try:
    img_logo = ctk.CTkImage(Image.open("imagens/LEMBREJÁ.png"), size=(300, 120))
    ctk.CTkLabel(janela, image=img_logo, text="").pack(pady=20)
except:
    ctk.CTkLabel(janela, text="Aerton Tech Disparador", font=("Arial", 25, "bold")).pack(pady=20)

fonte_label = ctk.CTkFont(family="Arial", size=14, weight="bold")

# Campos de Mensagem
ctk.CTkLabel(janela, text="Mensagem Variante 1:", font=fonte_label, text_color="black").pack()
texto1 = ctk.CTkEntry(janela, width=450, height=45, corner_radius=10, fg_color="white", text_color="black")
texto1.pack(pady=5)

ctk.CTkLabel(janela, text="Mensagem Variante 2:", font=fonte_label, text_color="black").pack()
texto2 = ctk.CTkEntry(janela, width=450, height=45, corner_radius=10, fg_color="white", text_color="black")
texto2.pack(pady=5)

ctk.CTkLabel(janela, text="Mensagem Variante 3:", font=fonte_label, text_color="black").pack()
texto3 = ctk.CTkEntry(janela, width=450, height=45, corner_radius=10, fg_color="white", text_color="black")
texto3.pack(pady=5)

# Botão
btn_disparar = ctk.CTkButton(janela, text="INICIAR DISPARO EM MASSA", 
                             command=iniciar_thread,
                             width=400, height=70, 
                             corner_radius=20,
                             font=("Arial", 18, "bold"),
                             fg_color="#00b300", 
                             hover_color="#008000")
btn_disparar.pack(pady=40)

ctk.CTkLabel(janela, text="Certifique-se que o WhatsApp Web está logado no navegador padrão.", 
             font=("Arial", 10), text_color="#555").pack()

janela.mainloop()