import customtkinter as ctk
from tkcalendar import DateEntry
import serial
import threading
import csv
from datetime import datetime
import tkinter as tk

porta_serial = "COM5"
taxa = 115200
tema_atual = "light"

salas = [
    "1TIMB", "2TAC", "3TIB",
    "Lab01", "Lab02",
    "Secretaria", "Direção"
]

componentes_salas = {}
ultimo_movimento = {s: "--:--:--" for s in salas}
historico_movimentos = []

ctk.set_appearance_mode(tema_atual)
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Sentinela Escolar")
root.geometry("700x500")

top_frame = ctk.CTkFrame(root, fg_color="transparent")
top_frame.pack(fill="x", pady=10, padx=10)

titulo = ctk.CTkLabel(top_frame, text="Sentinela Escolar",
                      font=("Helvetica", 26, "bold"))
titulo.pack(side="left", padx=10)

btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
btn_frame.pack(side="right")

btn_config = ctk.CTkButton(btn_frame, text="⚙ Configurações",
                           width=120, command=lambda: abrir_config())
btn_config.pack(side="left", padx=5)

btn_logs = ctk.CTkButton(btn_frame, text="Registros",
                         width=120, command=lambda: abrir_logs())
btn_logs.pack(side="left", padx=5)

frame_salas = ctk.CTkScrollableFrame(root, width=660, height=400)
frame_salas.pack(pady=10, padx=10)

def criar_card_sala(nome_sala):
    card = ctk.CTkFrame(frame_salas, fg_color="white",
                        border_color="#cccccc", border_width=1, corner_radius=8)
    card.pack(pady=7, fill="x", padx=10)

    nome = ctk.CTkLabel(card, text=nome_sala, text_color="black",
                        font=("Helvetica", 15, "bold"))
    nome.grid(row=0, column=0, padx=10, pady=10, sticky="w")

    status_circle = ctk.CTkLabel(card, text="●", font=("Arial", 22),
                                 text_color="#2ecc71")
    status_circle.grid(row=0, column=1, padx=15)

    status_label = ctk.CTkLabel(card, text="Sem movimento", text_color="#2ecc71",
                                font=("Helvetica", 13))
    status_label.grid(row=0, column=2, padx=10)

    ultimo_label = ctk.CTkLabel(card, text="Último movimento: --:--:--",
                                text_color="black", font=("Helvetica", 12))
    ultimo_label.grid(row=0, column=3, padx=20)

    horario_label = ctk.CTkLabel(card, text="Hora atual: --:--:--",
                                 text_color="blue", font=("Helvetica", 12))
    horario_label.grid(row=1, column=0, columnspan=4, sticky="w", padx=10, pady=(0,5))

    componentes_salas[nome_sala] = {
        "circle": status_circle,
        "status": status_label,
        "ultimo": ultimo_label,
        "horario": horario_label,
        "animando": False
    }

for s in salas:
    criar_card_sala(s)

fade_colors = [
    "#e74c3c", "#e96b5b", "#ea8a8a", "#ecaaaa", "#eecccc", "#f0e5e5"
]

def animar_bolinha(sala, index=0):
    comp = componentes_salas[sala]
    circle = comp["circle"]
    if comp["animando"]:
        circle.configure(text_color=fade_colors[index])
        index = (index + 1) % len(fade_colors)
        root.after(150, animar_bolinha, sala, index)
    else:
        circle.configure(text_color="#2ecc71")

def salvar_csv(sala, status, horario):
    with open("movimentos.csv", mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([horario, sala, status])

def salvar_historico_arquivo(evento):
    with open("historico_logs.txt", "a", encoding="utf-8") as file:
        file.write(evento + "\n")

def atualizar_interface(sala, leitura):
    if sala not in componentes_salas:
        return

    comp = componentes_salas[sala]
    status_lbl = comp["status"]
    ultimo_lbl = comp["ultimo"]
    hora = datetime.now().strftime("%H:%M:%S")

    if leitura == "1":
        status_lbl.configure(text="Movimento detectado", text_color="#e74c3c")
        comp["animando"] = True
        animar_bolinha(sala)

        ultimo_movimento[sala] = hora
        ultimo_lbl.configure(text=f"Último movimento: {hora}")

        salvar_csv(sala, "movimento", hora)

        evento = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Sala {sala} → Movimento detectado"
        historico_movimentos.append(evento)
        salvar_historico_arquivo(evento)
        atualizar_janela_logs()

    else:
        status_lbl.configure(text="Sem movimento", text_color="#2ecc71")
        comp["animando"] = False

def atualizar_horarios():
    agora = datetime.now().strftime("%H:%M:%S")
    for comp in componentes_salas.values():
        comp["horario"].configure(text=f"Hora atual: {agora}")
    root.after(1000, atualizar_horarios)

atualizar_horarios()

def abrir_config():
    config = ctk.CTkToplevel(root)
    config.title("Configurações")
    config.geometry("350x300")
    config.grab_set()

    ctk.CTkLabel(config, text="Configurações", font=("Helvetica", 20, "bold")
                 ).pack(pady=15)

    porta_entry = ctk.CTkEntry(config)
    porta_entry.insert(0, porta_serial)
    porta_entry.pack()

    ctk.CTkLabel(config, text="Baud Rate:").pack(pady=5)
    baud_entry = ctk.CTkEntry(config)
    baud_entry.insert(0, taxa)
    baud_entry.pack()

    ctk.CTkLabel(config, text="Tema:").pack(pady=5)
    tema_menu = ctk.CTkOptionMenu(config, values=["Light", "Dark", "System"])
    tema_menu.set(tema_atual)
    tema_menu.pack()

    def salvar():
        global porta_serial, taxa, tema_atual
        porta_serial = porta_entry.get()
        taxa = int(baud_entry.get())
        tema_atual = tema_menu.get()
        ctk.set_appearance_mode(tema_atual)
        config.destroy()

    ctk.CTkButton(config, text="Salvar", width=120, command=salvar).pack(pady=15)
    ctk.CTkButton(config, text="Fechar", width=120,
                  fg_color="gray", command=config.destroy).pack()

def abrir_logs():
    reg_win = ctk.CTkToplevel(root)
    reg_win.title("Registros")
    reg_win.geometry("600x450")
    reg_win.grab_set()

    root.registros_janela = reg_win

    titulo = ctk.CTkLabel(reg_win, text="Registros", font=("Helvetica", 22, "bold"))
    titulo.pack(pady=10)

    def limpar_registros():
        historico_movimentos.clear()
        open("historico_logs.txt", "w").close()
        atualizar_janela_logs()

    btn_limpar_registros = ctk.CTkButton(
        reg_win,
        text="🗑 Limpar Registros",
        width=150,
        fg_color="#c0392b",
        hover_color="#e74c3c",
        command=limpar_registros
    )
    btn_limpar_registros.pack(pady=5)

    filtros_frame = ctk.CTkFrame(reg_win)
    filtros_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(filtros_frame, text="🔍 Buscar:").grid(row=0, column=0, padx=5, pady=5)
    campo_busca = ctk.CTkEntry(filtros_frame, width=180)
    campo_busca.grid(row=0, column=1, padx=5)

    ctk.CTkLabel(filtros_frame, text="De:").grid(row=0, column=2, padx=5)
    data_inicio = DateEntry(filtros_frame, width=12, date_pattern='dd/mm/yyyy')
    data_inicio.grid(row=0, column=3, padx=5)

    ctk.CTkLabel(filtros_frame, text="Até:").grid(row=0, column=4, padx=5)
    data_fim = DateEntry(filtros_frame, width=12, date_pattern='dd/mm/yyyy')
    data_fim.grid(row=0, column=5, padx=5)

    registros_text = tk.Text(reg_win, state="disabled", font=("Consolas", 13))
    registros_text.pack(fill="both", expand=True, padx=10, pady=10)

    root.registros_text = registros_text
    root.campo_busca = campo_busca
    root.data_inicio = data_inicio
    root.data_fim = data_fim

    campo_busca.bind("<KeyRelease>", lambda e: atualizar_janela_logs())
    data_inicio.bind("<<DateEntrySelected>>", lambda e: atualizar_janela_logs())
    data_fim.bind("<<DateEntrySelected>>", lambda e: atualizar_janela_logs())

    def ao_fechar():
        if hasattr(root, "registros_text"):
            del root.registros_text
        reg_win.destroy()
    reg_win.protocol("WM_DELETE_WINDOW", ao_fechar)

    atualizar_janela_logs()

def atualizar_janela_logs():
    if hasattr(root, "registros_text"):
        txt = root.registros_text
        busca = root.campo_busca.get().lower()
        data_ini = datetime.strptime(root.data_inicio.get(), "%d/%m/%Y")
        data_fim = datetime.strptime(root.data_fim.get(), "%d/%m/%Y")

        txt.configure(state="normal")
        txt.delete("1.0", "end")

        eventos_filtrados = []

        for evento in historico_movimentos:
            if busca and busca not in evento.lower():
                continue

            try:
                data_evento_str = evento[1:11]
                data_evento = datetime.strptime(data_evento_str, "%Y-%m-%d")
                if not (data_ini <= data_evento <= data_fim):
                    continue
            except:
                pass

            eventos_filtrados.append(evento)

        if not eventos_filtrados:
            txt.insert("end", "\nNão houve nenhum movimento registrado neste período.\n", "nenhum")
            txt.tag_configure("nenhum", foreground="#555555", justify="center",
                              font=("Helvetica", 14, "italic"))
        else:
            for idx, e in enumerate(eventos_filtrados):
                if "Movimento detectado" in e:
                    cor = "#e74c3c"
                elif "Sem movimento" in e:
                    cor = "#2ecc71"
                else:
                    cor = "#000000"
                tag = f"evento{idx}"
                txt.insert("end", e + "\n", tag)
                txt.tag_configure(tag, foreground=cor, font=("Consolas", 12))

        txt.configure(state="disabled")
        txt.yview_moveto(1.0)

def ler_serial():
    global porta_serial, taxa
    try:
        ser = serial.Serial(porta_serial, taxa, timeout=1)
        print(f"Conectado à porta {porta_serial}")
    except:
        print("Falha ao abrir porta serial")
        return

    while True:
        linha = ser.readline().decode(errors="ignore").strip()
        if linha:
            try:
                sala, leitura = linha.split(";")
                root.after(0, atualizar_interface, sala, leitura)
            except:
                pass

threading.Thread(target=ler_serial, daemon=True).start()
root.mainloop()
