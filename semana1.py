"""
=============================================================
  ASISTENTE IA PARA TALLER MECANICO — Interfaz de Escritorio
=============================================================
  Requisitos:
    - Ollama instalado y corriendo
    - Modelo descargado: ollama pull llama3.2
    - pip install ollama

  Uso:
    python semana1_app.py
=============================================================
"""

import tkinter as tk
from tkinter import scrolledtext, font
import threading
import ollama

# ──────────────────────────────────────────────────────────────
# BASE DE CONOCIMIENTO
# ──────────────────────────────────────────────────────────────

KNOWLEDGE_BASE = {
    "motor": {
        "descripcion": "Sistema de propulsion del vehiculo",
        "sintomas": {
            "humo_azul": {
                "descripcion": "Humo azulado por el escape",
                "causas": ["Quema de aceite por desgaste de segmentos", "Sello de valvulas deteriorado", "Turbo con fugas de aceite"],
                "urgencia": "media",
                "accion": "Revisar nivel de aceite. Llevar al taller en los proximos dias."
            },
            "humo_blanco": {
                "descripcion": "Humo blanco denso por el escape",
                "causas": ["Fuga de liquido refrigerante hacia camara de combustion", "Junta de culata averiada", "Grieta en bloque o culata"],
                "urgencia": "alta",
                "accion": "No arrancar el vehiculo. Riesgo de dano grave al motor. Llamar grua."
            },
            "ruido_golpeteo": {
                "descripcion": "Golpeteo metalico al acelerar o en ralenti",
                "causas": ["Desgaste de cojinetes de biela", "Holgura excesiva en valvulas", "Presion de aceite baja", "Piston deteriorado"],
                "urgencia": "alta",
                "accion": "Parar el vehiculo con seguridad. Riesgo de averia total del motor."
            },
            "no_arranca": {
                "descripcion": "El motor no gira o no enciende",
                "causas": ["Bateria descargada o defectuosa", "Motor de arranque averiado", "Bomba de combustible sin presion", "Fallo en centralita o inmovilizador"],
                "urgencia": "media",
                "accion": "Comprobar bateria. Si no hay respuesta electrica, llamar asistencia."
            },
            "sobrecalentamiento": {
                "descripcion": "Temperatura del motor sube al maximo",
                "causas": ["Falta de liquido refrigerante", "Termostato bloqueado", "Bomba de agua averiada", "Radiador obstruido", "Junta de culata"],
                "urgencia": "alta",
                "accion": "Parar inmediatamente. No abrir el tapon del radiador en caliente. Llamar asistencia."
            },
        }
    },
    "frenos": {
        "descripcion": "Sistema de frenado del vehiculo",
        "sintomas": {
            "chirrido_frenando": {
                "descripcion": "Ruido agudo al presionar el freno",
                "causas": ["Pastillas de freno desgastadas", "Disco de freno oxidado superficialmente", "Cuerpo extrano entre pastilla y disco"],
                "urgencia": "media",
                "accion": "Revisar pastillas en el proximo mantenimiento. Si el ruido es constante, acudir al taller."
            },
            "pedal_blando": {
                "descripcion": "El pedal de freno baja hasta el suelo o se siente esponjoso",
                "causas": ["Aire en el circuito de frenos", "Fuga de liquido de frenos", "Bomba de freno desgastada", "Manguito de freno deteriorado"],
                "urgencia": "critica",
                "accion": "No conducir el vehiculo. Riesgo de accidente. Llamar grua inmediatamente."
            },
            "vibracion_frenando": {
                "descripcion": "El volante o el coche vibra al frenar",
                "causas": ["Discos de freno deformados", "Fijacion de rueda aflojada", "Pastillas con depositos en disco"],
                "urgencia": "media",
                "accion": "Llevar al taller. Evitar frenadas bruscas hasta revisar."
            },
            "tira_un_lado": {
                "descripcion": "El coche derrapa hacia un lado al frenar",
                "causas": ["Pastilla o calibrador bloqueado en un lado", "Presion desigual en neumaticos", "Fuga en un circuito de freno"],
                "urgencia": "alta",
                "accion": "Llevar al taller urgente. Peligro de perdida de control."
            },
        }
    },
    "transmision": {
        "descripcion": "Caja de cambios y sistema de transmision",
        "sintomas": {
            "dificultad_cambiar": {
                "descripcion": "Cuesta meter o sacar marchas",
                "causas": ["Nivel de aceite de caja bajo", "Embrague desgastado o mal regulado", "Sincronizadores desgastados"],
                "urgencia": "baja",
                "accion": "Revisar en proximo mantenimiento. Evitar forzar la palanca."
            },
            "patina_embrague": {
                "descripcion": "Las revoluciones suben pero el coche no acelera proporcionalmente",
                "causas": ["Embrague desgastado al limite", "Embrague quemado", "Cilindro de embrague con fuga"],
                "urgencia": "media",
                "accion": "Reducir uso del embrague al minimo. Llevar al taller esta semana."
            },
        }
    },
    "electrico": {
        "descripcion": "Sistema electrico y electronico del vehiculo",
        "sintomas": {
            "bateria_descargada": {
                "descripcion": "El coche no arranca, sin respuesta electrica",
                "causas": ["Bateria agotada por edad", "Alternador no carga la bateria", "Consumo parasito", "Bateria defectuosa"],
                "urgencia": "media",
                "accion": "Arrancar con cables o cargador. Si se repite, revisar alternador y bateria."
            },
            "testigos_encendidos": {
                "descripcion": "Pilotos de aviso en el cuadro de instrumentos encendidos",
                "causas": ["Depende del testigo: motor, frenos, ABS, airbag, aceite, temperatura"],
                "urgencia": "variable",
                "accion": "Testigos rojos = parar. Testigos amarillos = precaucion. Consultar manual."
            },
        }
    },
    "neumaticos": {
        "descripcion": "Neumaticos, llantas y direccion",
        "sintomas": {
            "vibracion_volante": {
                "descripcion": "El volante vibra, especialmente a cierta velocidad",
                "causas": ["Ruedas descompensadas", "Neumatico deformado internamente", "Rotula o barra de direccion desgastada"],
                "urgencia": "baja",
                "accion": "Hacer equilibrado de ruedas. Si persiste, revisar suspension."
            },
            "perdida_presion": {
                "descripcion": "Un neumatico pierde presion de forma repetida o rapida",
                "causas": ["Clavo o cuerpo extrano incrustado", "Valvula de inflado defectuosa", "Llanta danada o porosa"],
                "urgencia": "media",
                "accion": "Revisar y reparar o cambiar el neumatico. No conducir con presion baja."
            },
        }
    }
}


def obtener_contexto_kb() -> str:
    lineas = []
    for sistema, datos in KNOWLEDGE_BASE.items():
        lineas.append(f"\n## Sistema: {sistema.upper()} — {datos['descripcion']}")
        for sk, s in datos["sintomas"].items():
            lineas.append(f"  [{sk}]: {s['descripcion']}")
            lineas.append(f"    Causas: {', '.join(s['causas'])}")
            lineas.append(f"    Urgencia: {s['urgencia']} | Accion: {s['accion']}")
    return "\n".join(lineas)


SYSTEM_PROMPT = f"""Eres un asistente de diagnostico para un taller mecanico profesional.
Ayuda al cliente a identificar el problema de su vehiculo con preguntas inteligentes.

INSTRUCCIONES:
- Tono cercano, claro y profesional.
- Una sola pregunta a la vez.
- Maximo 3-4 preguntas antes de dar el diagnostico.
- Si la urgencia es CRITICA o ALTA, indica que NO debe conducir.
- Aclara siempre que es un diagnostico orientativo.

FLUJO: saluda → identifica sistema → pregunta (max 4) → diagnostico → cierre.

BASE DE CONOCIMIENTO:
{obtener_contexto_kb()}

FORMATO DEL DIAGNOSTICO FINAL (usa exactamente este formato):
DIAGNOSTICO ORIENTATIVO
------------------------
Sistema afectado: [sistema]
Sintoma principal: [descripcion]
Posibles causas:
  1. [causa 1]
  2. [causa 2]
  3. [causa 3]
Nivel de urgencia: [CRITICA / ALTA / MEDIA / BAJA]
Accion recomendada: [accion]

AVISO: Diagnostico orientativo. Un mecanico debe confirmarlo.
"""

MODELO = "llama3.2"


# ──────────────────────────────────────────────────────────────
# COLORES Y ESTILOS
# ──────────────────────────────────────────────────────────────

C = {
    "bg":           "#f8f9fa",
    "sidebar":      "#ffffff",
    "header":       "#1a1a2e",
    "header_text":  "#ffffff",
    "user_bubble":  "#1a1a2e",
    "user_text":    "#ffffff",
    "bot_bubble":   "#ffffff",
    "bot_text":     "#1f2937",
    "border":       "#e5e7eb",
    "input_bg":     "#ffffff",
    "input_border": "#d1d5db",
    "btn_send":     "#1a1a2e",
    "btn_send_txt": "#ffffff",
    "btn_clear":    "#f3f4f6",
    "btn_clear_txt":"#374151",
    "thinking":     "#6b7280",
    "tag_critica":  "#dc2626",
    "tag_alta":     "#ea580c",
    "tag_media":    "#d97706",
    "tag_baja":     "#16a34a",
    "chat_bg":      "#f1f5f9",
    "divider":      "#e5e7eb",
}


# ──────────────────────────────────────────────────────────────
# APLICACION PRINCIPAL
# ──────────────────────────────────────────────────────────────

class TallerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.historial = []
        self.pensando = False

        self._configurar_ventana()
        self._construir_ui()
        self._mostrar_bienvenida()

    def _configurar_ventana(self):
        self.root.title("Asistente de Taller — IA")
        self.root.geometry("820x640")
        self.root.minsize(640, 480)
        self.root.configure(bg=C["bg"])
        self.root.resizable(True, True)

        # Fuentes
        self.f_normal  = font.Font(family="Segoe UI", size=10)
        self.f_bold    = font.Font(family="Segoe UI", size=10, weight="bold")
        self.f_small   = font.Font(family="Segoe UI", size=9)
        self.f_header  = font.Font(family="Segoe UI", size=13, weight="bold")
        self.f_title   = font.Font(family="Segoe UI", size=11, weight="bold")

    def _construir_ui(self):
        # ── HEADER ────────────────────────────────────────────
        header = tk.Frame(self.root, bg=C["header"], height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="🔧", bg=C["header"], fg=C["header_text"],
                 font=font.Font(size=18)).pack(side="left", padx=(18, 6), pady=10)

        hinfo = tk.Frame(header, bg=C["header"])
        hinfo.pack(side="left", pady=10)
        tk.Label(hinfo, text="Asistente de Taller", bg=C["header"],
                 fg=C["header_text"], font=self.f_header).pack(anchor="w")
        tk.Label(hinfo, text="Diagnóstico inteligente de averías · llama3.2 local",
                 bg=C["header"], fg="#9ca3af", font=self.f_small).pack(anchor="w")

        # Indicador de estado (punto verde/gris)
        self.lbl_estado = tk.Label(header, text="● Conectado", bg=C["header"],
                                   fg="#4ade80", font=self.f_small)
        self.lbl_estado.pack(side="right", padx=18)

        # ── AREA DE CHAT ──────────────────────────────────────
        chat_frame = tk.Frame(self.root, bg=C["chat_bg"])
        chat_frame.pack(fill="both", expand=True, padx=0, pady=0)

        self.canvas = tk.Canvas(chat_frame, bg=C["chat_bg"],
                                highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(chat_frame, orient="vertical",
                                 command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.msg_frame = tk.Frame(self.canvas, bg=C["chat_bg"])
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.msg_frame, anchor="nw")

        self.msg_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # ── BARRA INFERIOR ────────────────────────────────────
        bottom = tk.Frame(self.root, bg=C["sidebar"],
                          relief="flat", bd=0)
        bottom.pack(fill="x", side="bottom")

        # Línea separadora
        tk.Frame(bottom, bg=C["divider"], height=1).pack(fill="x")

        input_area = tk.Frame(bottom, bg=C["sidebar"], pady=12, padx=14)
        input_area.pack(fill="x")

        # Campo de texto
        input_container = tk.Frame(input_area, bg=C["input_border"],
                                   pady=1, padx=1)
        input_container.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.txt_input = tk.Text(input_container, height=2,
                                 font=self.f_normal,
                                 bg=C["input_bg"], fg=C["bot_text"],
                                 relief="flat", bd=6,
                                 wrap="word",
                                 insertbackground=C["header"])
        self.txt_input.pack(fill="both", expand=True)
        self.txt_input.bind("<Return>", self._on_enter)
        self.txt_input.bind("<Shift-Return>", lambda e: None)

        # Botones
        btn_frame = tk.Frame(input_area, bg=C["sidebar"])
        btn_frame.pack(side="right")

        self.btn_send = tk.Button(btn_frame, text="Enviar",
                                  font=self.f_bold,
                                  bg=C["btn_send"], fg=C["btn_send_txt"],
                                  relief="flat", bd=0,
                                  padx=18, pady=8,
                                  cursor="hand2",
                                  activebackground="#374151",
                                  activeforeground="#ffffff",
                                  command=self._enviar)
        self.btn_send.pack(pady=(0, 6))

        self.btn_clear = tk.Button(btn_frame, text="Nueva consulta",
                                   font=self.f_small,
                                   bg=C["btn_clear"], fg=C["btn_clear_txt"],
                                   relief="flat", bd=0,
                                   padx=10, pady=5,
                                   cursor="hand2",
                                   activebackground="#e5e7eb",
                                   command=self._nueva_consulta)
        self.btn_clear.pack()

        # Label de ayuda
        tk.Label(bottom,
                 text="Intro para enviar · Shift+Intro para salto de línea",
                 bg=C["sidebar"], fg="#9ca3af", font=self.f_small).pack(pady=(0, 6))

    # ── EVENTOS ───────────────────────────────────────────────

    def _on_frame_configure(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_enter(self, event):
        self._enviar()
        return "break"

    # ── MENSAJES ──────────────────────────────────────────────

    def _agregar_mensaje(self, texto: str, es_usuario: bool):
        """Añade un bloque de mensaje al chat."""
        fila = tk.Frame(self.msg_frame, bg=C["chat_bg"], pady=5)
        fila.pack(fill="x", padx=16)

        if es_usuario:
            # Mensaje del usuario — alineado a la derecha
            tk.Frame(fila, bg=C["chat_bg"]).pack(side="left", fill="x", expand=True)
            contenedor = tk.Frame(fila, bg=C["user_bubble"],
                                  padx=14, pady=10)
            contenedor.pack(side="right", anchor="e")
            tk.Label(contenedor, text="Tú", bg=C["user_bubble"],
                     fg="#9ca3af", font=self.f_small).pack(anchor="w")
            lbl = tk.Label(contenedor, text=texto,
                           bg=C["user_bubble"], fg=C["user_text"],
                           font=self.f_normal, wraplength=420,
                           justify="left", anchor="w")
            lbl.pack(anchor="w")
        else:
            # Mensaje del asistente — alineado a la izquierda
            contenedor = tk.Frame(fila, bg=C["bot_bubble"],
                                  padx=14, pady=10,
                                  relief="flat",
                                  highlightbackground=C["border"],
                                  highlightthickness=1)
            contenedor.pack(side="left", anchor="w")
            tk.Label(contenedor, text="🔧 Asistente",
                     bg=C["bot_bubble"], fg="#6b7280",
                     font=self.f_small).pack(anchor="w")
            lbl = tk.Label(contenedor, text=texto,
                           bg=C["bot_bubble"], fg=C["bot_text"],
                           font=self.f_normal, wraplength=480,
                           justify="left", anchor="w")
            lbl.pack(anchor="w")

        self._scroll_abajo()

    def _agregar_pensando(self):
        """Muestra el indicador 'Escribiendo...'"""
        self.frame_pensando = tk.Frame(self.msg_frame, bg=C["chat_bg"], pady=5)
        self.frame_pensando.pack(fill="x", padx=16, anchor="w")
        self.lbl_pensando = tk.Label(self.frame_pensando,
                                     text="🔧 Asistente  ·  Analizando...",
                                     bg=C["chat_bg"], fg=C["thinking"],
                                     font=self.f_small)
        self.lbl_pensando.pack(anchor="w")
        self._scroll_abajo()

    def _quitar_pensando(self):
        if hasattr(self, "frame_pensando"):
            self.frame_pensando.destroy()

    def _scroll_abajo(self):
        self.root.after(50, lambda: self.canvas.yview_moveto(1.0))

    # ── LOGICA ────────────────────────────────────────────────

    def _mostrar_bienvenida(self):
        bienvenida = ("Hola, bienvenido al Asistente de Diagnóstico del Taller.\n\n"
                      "Cuéntame, ¿qué le pasa a tu coche? Descríbeme el problema "
                      "con tus propias palabras, sin preocuparte por los términos técnicos.")
        self.root.after(300, lambda: self._agregar_mensaje(bienvenida, es_usuario=False))

    def _enviar(self):
        if self.pensando:
            return

        texto = self.txt_input.get("1.0", "end").strip()
        if not texto:
            return

        self.txt_input.delete("1.0", "end")
        self._agregar_mensaje(texto, es_usuario=True)
        self.historial.append({"role": "user", "content": texto})

        self.pensando = True
        self.btn_send.configure(state="disabled", bg="#9ca3af")
        self.lbl_estado.configure(text="● Procesando", fg="#f59e0b")
        self._agregar_pensando()

        hilo = threading.Thread(target=self._llamar_ia, daemon=True)
        hilo.start()

    def _llamar_ia(self):
        try:
            mensajes = [{"role": "system", "content": SYSTEM_PROMPT}] + self.historial
            respuesta = ollama.chat(model=MODELO, messages=mensajes)
            msg = respuesta.message if hasattr(respuesta, "message") else respuesta["message"]
            texto = msg.content if hasattr(msg, "content") else msg["content"]
            self.root.after(0, lambda: self._recibir_respuesta(texto))
        except Exception as e:
            self.root.after(0, lambda: self._recibir_respuesta(
                f"Error al conectar con Ollama: {e}\n\nAsegúrate de que Ollama está corriendo."))

    def _recibir_respuesta(self, texto: str):
        self._quitar_pensando()
        self.historial.append({"role": "assistant", "content": texto})
        self._agregar_mensaje(texto, es_usuario=False)

        self.pensando = False
        self.btn_send.configure(state="normal", bg=C["btn_send"])
        self.lbl_estado.configure(text="● Conectado", fg="#4ade80")

    def _nueva_consulta(self):
        """Limpia el chat e inicia una nueva sesión."""
        self.historial = []
        for widget in self.msg_frame.winfo_children():
            widget.destroy()
        self.pensando = False
        self.btn_send.configure(state="normal", bg=C["btn_send"])
        self.lbl_estado.configure(text="● Conectado", fg="#4ade80")
        self._mostrar_bienvenida()


# ──────────────────────────────────────────────────────────────
# ARRANQUE
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app = TallerApp(root)
    root.mainloop()