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

# Variável global para controle de interrupção
parar_disparo = False

def disparo(mensagens_lista, linha_inicio, linha_fim):
    global parar_disparo
    parar_disparo = False
    
    lista_final = [m for m in mensagens_lista if m.strip() != ""]
    
    if not lista_final:
        label_status.configure(text="Erro: Insira uma mensagem!", text_color="red")
        reset_botoes()
        return

    if not os.path.exists('dados.xlsx'):
        label_status.configure(text="Erro: Arquivo não encontrado!", text_color="red")
        reset_botoes()
        return

    try:
        workbook = openpyxl.load_workbook('dados.xlsx', data_only=True)
        aba = workbook.active 
        
        # Converte inputs de range para inteiros
        inicio = int(linha_inicio) if linha_inicio.isdigit() else 1
        fim = int(linha_fim) if linha_fim.isdigit() else aba.max_row
    except Exception as e:
        label_status.configure(text="Erro no Range ou Excel!", text_color="red")
        reset_botoes()
        return

    # Pega as linhas dentro do range especificado
    todas_as_linhas = list(aba.iter_rows(min_row=inicio, max_row=fim))
    
    linhas_validas = []
    for l in todas_as_linhas:
        if len(l) >= 1 and l[0].value is not None:
            linhas_validas.append(l)

    total_contatos = len(linhas_validas)

    for i, linha in enumerate(linhas_validas, start=1):
        # VERIFICA SE O USUÁRIO CLICOU EM PARAR
        if parar_disparo:
            label_status.configure(text="Envio Interrompido pelo Usuário!", text_color="orange")
            break

        raw_numero = linha[0].value
        numero_str = re.sub(r"\D", "", str(raw_numero)).strip()
        
        if len(numero_str) < 10:
            continue

        label_status.configure(text=f"Enviando {i} de {total_contatos}...", text_color="#0c3d4e")

        msg_escolhida = random.choice(lista_final)
        link = f'https://web.whatsapp.com/send?phone={numero_str}&text={quote(msg_escolhida)}'
        webbrowser.open(link)
        
        # Espera carregar - você pode ajustar conforme sua internet
        sleep(20) 

        if parar_disparo: break # Check antes de simular teclas

        try:
            # 1. Prepara o texto no Clipboard
            root = _tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(msg_escolhida)
            root.update()
            root.destroy()

            # 2. Foco no navegador: Clica no meio da tela
            largura, altura = pyautogui.size()
            pyautogui.click(largura / 2, altura / 2) 
            sleep(2) # Espera o clique processar

            # 3. Cola a mensagem
            pyautogui.hotkey('ctrl', 'v')
            sleep(2) 

            # 4. ESTRATÉGIA DOS 3 TABS
            # Isso navega da caixa de texto para o botão de enviar
            pyautogui.press('tab')
            sleep(0.5)
        
            
            # 5. APERTA ENTER NO BOTÃO SELECIONADO
            pyautogui.press('enter')
            print(f"Envio realizado via 3 Tabs para {numero_str}")

            sleep(3)
            pyautogui.hotkey('ctrl', 'w') # Fecha a aba
            
        except Exception as e:
            print(f"Erro no envio: {e}")

        # Intervalo aleatório
        if i < total_contatos and not parar_disparo:
            tempo_espera = random.randint(60, 90)
            print(f"Aguardando {tempo_espera}s...")
            
            # Sleep picado para responder ao botão "Parar" mais rápido
            for _ in range(tempo_espera):
                if parar_disparo: break
                sleep(1)

    if not parar_disparo:
        label_status.configure(text="Disparos Concluídos!", text_color="green")
    
    reset_botoes()

def reset_botoes():
    btn_disparar.configure(state="normal", text="INICIAR DISPARO", fg_color="#00b300")
    btn_parar.configure(state="disabled")

def interromper():
    global parar_disparo
    parar_disparo = True
    label_status.configure(text="Parando... aguarde o ciclo atual.", text_color="red")

def iniciar_thread():
    msgs = [texto1.get(), texto2.get(), texto3.get(), texto4.get(), texto5.get()]
    btn_disparar.configure(state="disabled", text="DISPARANDO...", fg_color="gray")
    btn_parar.configure(state="normal")
    
    t = threading.Thread(target=lambda: disparo(msgs, ent_inicio.get(), ent_fim.get()))
    t.start()

# --- INTERFACE ---
ctk.set_appearance_mode("light")
janela = ctk.CTk(fg_color="#b3ddee")
janela.title("Aerton Tech Studio - Disparador Profissional")
janela.geometry("750x900")

# Logo
try:
    img_logo = ctk.CTkImage(light_image=Image.open("imagens/LEMBREJÁ.png"), size=(250, 100))
    ctk.CTkLabel(janela, image=img_logo, text="").pack(pady=10)
except:
    ctk.CTkLabel(janela, text="Aerton Tech Studio", font=("Arial", 25, "bold")).pack(pady=10)

label_status = ctk.CTkLabel(janela, text="Aguardando início...", font=("Arial", 16, "bold"))
label_status.pack(pady=5)

# --- FRAME RANGE ---
frame_range = ctk.CTkFrame(janela, fg_color="transparent")
frame_range.pack(pady=10)

ctk.CTkLabel(frame_range, text="Linha Início:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=5)
ent_inicio = ctk.CTkEntry(frame_range, width=80, placeholder_text="1")
ent_inicio.grid(row=0, column=1, padx=5)

ctk.CTkLabel(frame_range, text="Linha Fim:", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=5)
ent_fim = ctk.CTkEntry(frame_range, width=80, placeholder_text="1000")
ent_fim.grid(row=0, column=3, padx=5)

# --- MENSAGENS ---

mensagens_default = [
    "Opa, tudo bem? Vi seu contato lá no grupo de Mestres da Eletricidade e tomei a liberdade de te chamar para uma dúvida rápida, pode falar?",
    "Bom dia! Tudo certo? Notei que você também faz parte do grupo de Mestres da Eletricidade. Você ainda está prestando serviços na área de Elétrica?",
    "Fala, beleza? Peguei seu número lá no grupo de Mestres da Eletricidade. Vi que você trabalha com Elétrica e queria te perguntar uma coisa sobre o seu dia a dia de orçamentos, tem um minutinho?",
    "Olá, tudo bem? Aqui é da Aerton Tech. Vi seu perfil lá no grupo de Mestres da Eletricidade e achei que poderia te interessar uma ferramenta que estou lançando para profissionais da área. Posso te explicar do que se trata?",
    "Tudo bem por aí? Vi seu contato no grupo de Mestres da Eletricidade e salvei para uma parceria. Você costuma pegar muitos serviços por indicação ou tá buscando novos clientes?"
]

campos = []
for i in range(1, 6):
    ctk.CTkLabel(janela, text=f"Variante {i}:", font=("Arial", 12, "bold")).pack()
    txt = ctk.CTkEntry(janela, width=550, height=35, corner_radius=10, fg_color="white", text_color="black")
    txt.insert(0, mensagens_default[i-1])
    txt.pack(pady=2)
    campos.append(txt)

texto1, texto2, texto3, texto4, texto5 = campos

# --- BOTÕES ---
btn_disparar = ctk.CTkButton(janela, text="INICIAR DISPARO EM MASSA", command=iniciar_thread,
                             width=450, height=60, corner_radius=30, font=("Arial", 18, "bold"), fg_color="#00b300")
btn_disparar.pack(pady=20)

btn_parar = ctk.CTkButton(janela, text="PARAR DISPARO", command=interromper,
                          width=450, height=40, corner_radius=30, font=("Arial", 14, "bold"), 
                          fg_color="#ff4444", hover_color="#cc0000", state="disabled")
btn_parar.pack(pady=5)

footer = ctk.CTkLabel(janela, text="Os números devem estar na Coluna A do arquivo 'dados.xlsx'", font=("Arial", 10))
footer.pack(side="bottom", pady=10)

janela.mainloop()