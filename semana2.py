"""
=============================================================
  ASISTENTE IA PARA TALLER MECANICO — Semana 2
=============================================================
  Novedades respecto a Semana 1:
    - Base de conocimiento ampliada: 7 sistemas, 32 sintomas
    - Motor conversacional mejorado: deteccion de urgencia
      critica con aviso visual destacado en la interfaz
    - Panel lateral con resumen del diagnostico activo
    - Historial de consultas de la sesion
    - Indicador de sistema detectado en tiempo real

  Requisitos:
    - Ollama instalado y corriendo
    - ollama pull llama3.2
    - pip install ollama

  Uso:
    python semana2_app.py
=============================================================
"""

import tkinter as tk
from tkinter import font, scrolledtext
import threading
import ollama

# ══════════════════════════════════════════════════════════════
# BASE DE CONOCIMIENTO AMPLIADA — Semana 2
# 7 sistemas / 32 sintomas
# ══════════════════════════════════════════════════════════════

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
            "humo_negro": {
                "descripcion": "Humo negro denso por el escape",
                "causas": ["Mezcla de combustible demasiado rica", "Inyectores sucios o defectuosos", "Filtro de aire obstruido", "Fallo en sensor de masa de aire (MAF)"],
                "urgencia": "media",
                "accion": "Llevar al taller. Consumo de combustible elevado y posible dano al catalizador."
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
                "urgencia": "critica",
                "accion": "Parar inmediatamente. No abrir el tapon del radiador en caliente. Llamar asistencia."
            },
            "consumo_excesivo": {
                "descripcion": "El coche gasta mucho mas combustible de lo normal",
                "causas": ["Inyectores defectuosos", "Sensor de oxigeno (lambda) averiado", "Neumaticos con presion baja", "Filtro de aire sucio", "Problemas de encendido"],
                "urgencia": "baja",
                "accion": "Revisar presion de neumaticos y filtro de aire. Llevar a diagnostico electronico."
            },
            "vibra_ralenti": {
                "descripcion": "El motor vibra o tirita en ralenti o al arrancar",
                "causas": ["Bujia defectuosa o desgastada", "Bobina de encendido averiada", "Fallo en inyector", "Soporte de motor deteriorado"],
                "urgencia": "media",
                "accion": "Revisar bujias. Si la vibracion es fuerte, llevar al taller esta semana."
            },
        }
    },
    "frenos": {
        "descripcion": "Sistema de frenado del vehiculo",
        "sintomas": {
            "chirrido_frenando": {
                "descripcion": "Ruido agudo al presionar el freno",
                "causas": ["Pastillas de freno desgastadas (indicador de desgaste activo)", "Disco oxidado superficialmente", "Cuerpo extrano entre pastilla y disco"],
                "urgencia": "media",
                "accion": "Revisar pastillas en el proximo mantenimiento. Si el ruido es constante, ir al taller."
            },
            "pedal_blando": {
                "descripcion": "El pedal de freno baja hasta el suelo o se siente esponjoso",
                "causas": ["Aire en el circuito de frenos", "Fuga de liquido de frenos", "Bomba de freno desgastada", "Manguito de freno deteriorado"],
                "urgencia": "critica",
                "accion": "NO CONDUCIR. Riesgo de accidente grave. Llamar grua inmediatamente."
            },
            "vibracion_frenando": {
                "descripcion": "El volante o el coche vibra al frenar",
                "causas": ["Discos de freno deformados (combados)", "Fijacion de rueda aflojada", "Pastillas con depositos en disco"],
                "urgencia": "media",
                "accion": "Llevar al taller. Evitar frenadas bruscas hasta revisar."
            },
            "tira_un_lado": {
                "descripcion": "El coche se va hacia un lado al frenar",
                "causas": ["Calibrador de freno bloqueado en un lado", "Presion desigual en neumaticos", "Fuga en un circuito de freno"],
                "urgencia": "alta",
                "accion": "Llevar al taller urgente. Peligro de perdida de control."
            },
            "ruido_metalico_continuo": {
                "descripcion": "Ruido metalico constante que no desaparece al frenar",
                "causas": ["Pastillas completamente consumidas — disco en contacto con metal", "Piedra o cuerpo extrano atrapado"],
                "urgencia": "alta",
                "accion": "Ir al taller hoy. El disco puede estar danandose de forma irreversible."
            },
        }
    },
    "transmision": {
        "descripcion": "Caja de cambios y sistema de transmision",
        "sintomas": {
            "dificultad_cambiar": {
                "descripcion": "Cuesta meter o sacar marchas",
                "causas": ["Nivel de aceite de caja bajo", "Embrague desgastado o mal regulado", "Sincronizadores desgastados", "Varillaje de cambio desajustado"],
                "urgencia": "baja",
                "accion": "Revisar en proximo mantenimiento. Evitar forzar la palanca."
            },
            "ruido_neutro": {
                "descripcion": "Ruido o vibracion con el coche parado en punto muerto",
                "causas": ["Rodamiento de entrada de caja desgastado", "Nivel de aceite de transmision bajo"],
                "urgencia": "baja",
                "accion": "Llevar a revision. No es urgente si el ruido no empeora."
            },
            "patina_embrague": {
                "descripcion": "Las revoluciones suben pero el coche no acelera proporcionalmente",
                "causas": ["Embrague desgastado al limite", "Embrague quemado", "Cilindro de embrague con fuga"],
                "urgencia": "media",
                "accion": "Reducir uso del embrague al minimo. Llevar al taller esta semana."
            },
            "golpe_al_cambiar": {
                "descripcion": "Se nota un golpe o tiron brusco al meter o sacar una marcha",
                "causas": ["Sincronizador desgastado en esa marcha", "Aceite de caja degradado", "Fallo en horquilla de cambio"],
                "urgencia": "media",
                "accion": "Llevar al taller. Evitar esa marcha si es posible hasta la revision."
            },
        }
    },
    "electrico": {
        "descripcion": "Sistema electrico y electronico del vehiculo",
        "sintomas": {
            "bateria_descargada": {
                "descripcion": "El coche no arranca, sin respuesta electrica",
                "causas": ["Bateria agotada por edad (mas de 4-5 anos)", "Alternador no carga la bateria", "Consumo parasito", "Bateria defectuosa"],
                "urgencia": "media",
                "accion": "Arrancar con cables o cargador. Si se repite, revisar alternador y bateria."
            },
            "testigos_encendidos": {
                "descripcion": "Pilotos de aviso en el cuadro de instrumentos encendidos",
                "causas": ["Depende del testigo: motor, frenos, ABS, airbag, aceite, temperatura, ESP"],
                "urgencia": "variable",
                "accion": "Testigos rojos = parar. Testigos amarillos = precaucion y revisar pronto."
            },
            "luces_parpadean": {
                "descripcion": "Las luces del coche parpadean o tienen intensidad inestable",
                "causas": ["Alternador con salida inestable", "Masa electrica suelta o oxidada", "Rele defectuoso"],
                "urgencia": "media",
                "accion": "Llevar al taller. Puede afectar a sistemas de seguridad como ABS o airbag."
            },
            "centralita_fallo": {
                "descripcion": "Comportamiento erratico del motor, testigo motor encendido",
                "causas": ["Sensor MAF, lambda u otro sensor defectuoso", "Fallo en centralita ECU", "Problema en cableado o conector"],
                "urgencia": "media",
                "accion": "Necesita diagnostico electronico con escaner OBD. Llevar al taller."
            },
            "no_carga_bateria": {
                "descripcion": "La bateria se descarga aunque el coche este apagado",
                "causas": ["Consumo parasito (dispositivo que no se apaga)", "Diodo del alternador en cortocircuito", "Modulo electronico con fallo"],
                "urgencia": "media",
                "accion": "Medir consumo en reposo. Si supera 50mA, buscar el circuito culpable."
            },
        }
    },
    "neumaticos": {
        "descripcion": "Neumaticos, llantas y suspension",
        "sintomas": {
            "vibracion_volante": {
                "descripcion": "El volante vibra, especialmente a cierta velocidad",
                "causas": ["Ruedas descompensadas (necesitan equilibrado)", "Neumatico deformado internamente", "Rotula o barra de direccion desgastada"],
                "urgencia": "baja",
                "accion": "Hacer equilibrado de ruedas. Si persiste, revisar suspension y direccion."
            },
            "perdida_presion": {
                "descripcion": "Un neumatico pierde presion de forma repetida o rapida",
                "causas": ["Clavo o cuerpo extrano incrustado", "Valvula de inflado defectuosa", "Llanta danada o porosa"],
                "urgencia": "media",
                "accion": "Revisar y reparar o cambiar el neumatico. No conducir con presion baja."
            },
            "desgaste_irregular": {
                "descripcion": "El neumatico se desgasta mas por un lado o en el centro",
                "causas": ["Presion incorrecta de forma habitual", "Geometria de ruedas incorrecta (alineacion)", "Amortiguadores desgastados"],
                "urgencia": "baja",
                "accion": "Revisar presiones. Hacer alineacion de direccion en el taller."
            },
        }
    },
    "suspension": {
        "descripcion": "Amortiguadores, muelles y tren de rodaje",
        "sintomas": {
            "golpes_baches": {
                "descripcion": "El coche da golpes fuertes al pasar por baches o badenes",
                "causas": ["Amortiguadores desgastados o averiados", "Topes de goma de suspension deteriorados", "Muelle roto"],
                "urgencia": "media",
                "accion": "Revisar amortiguadores. Un muelle roto requiere atencion urgente."
            },
            "ruido_curvas": {
                "descripcion": "Ruido o chasquido al tomar curvas o girar el volante",
                "causas": ["Junta homoinetica desgastada o rota", "Rotula de suspension con holgura", "Barra estabilizadora con silentbloc deteriorado"],
                "urgencia": "media",
                "accion": "Revisar juntas homocineticas. Si el ruido es fuerte, ir al taller pronto."
            },
            "coche_ladeado": {
                "descripcion": "El coche se inclina mas de un lado o queda mas bajo por un lado",
                "causas": ["Muelle roto o muy desgastado", "Amortiguador completamente muerto en ese lado"],
                "urgencia": "alta",
                "accion": "Llevar al taller. Afecta gravemente a la seguridad y al frenado."
            },
        }
    },
    "refrigeracion": {
        "descripcion": "Sistema de refrigeracion del motor",
        "sintomas": {
            "pierde_refrigerante": {
                "descripcion": "El nivel de liquido refrigerante baja repetidamente sin ver fuga visible",
                "causas": ["Fuga interna por junta de culata", "Radiador poroso", "Tuberia deteriorada", "Tapon de expansion defectuoso"],
                "urgencia": "alta",
                "accion": "No conducir hasta localizar la fuga. Revisar si hay residuo en aceite (color cafe con leche)."
            },
            "calefaccion_no_calienta": {
                "descripcion": "La calefaccion del habitaculo no da calor o da poco",
                "causas": ["Nivel de refrigerante bajo", "Termostato bloqueado en posicion abierta", "Radiador de calefaccion obstruido", "Bomba de agua con poco caudal"],
                "urgencia": "baja",
                "accion": "Comprobar nivel de refrigerante. Si esta correcto, revisar termostato."
            },
            "burbujea_deposito": {
                "descripcion": "El deposito de refrigerante burbujea o tiene espuma",
                "causas": ["Gases de combustion entrando al circuito de refrigeracion", "Junta de culata soplada"],
                "urgencia": "critica",
                "accion": "Parar el vehiculo. Riesgo de dano grave al motor. Llamar asistencia."
            },
        }
    }
}


def obtener_contexto_kb() -> str:
    lineas = []
    for sistema, datos in KNOWLEDGE_BASE.items():
        lineas.append(f"\n## {sistema.upper()} — {datos['descripcion']}")
        for sk, s in datos["sintomas"].items():
            lineas.append(f"  [{sk}]: {s['descripcion']}")
            lineas.append(f"    Causas: {', '.join(s['causas'])}")
            lineas.append(f"    Urgencia: {s['urgencia']} | {s['accion']}")
    return "\n".join(lineas)


def detectar_urgencia(texto: str) -> str:
    """Detecta el nivel de urgencia mencionado en la respuesta del asistente."""
    t = texto.upper()
    if "CRITICA" in t:
        return "critica"
    elif "ALTA" in t:
        return "alta"
    elif "MEDIA" in t:
        return "media"
    elif "BAJA" in t:
        return "baja"
    return ""


def detectar_sistema(texto: str) -> str:
    """Detecta el sistema del vehiculo mencionado en la respuesta."""
    sistemas = {
        "motor": ["motor", "arranque", "combustion", "bujia", "inyector"],
        "frenos": ["freno", "pastilla", "disco", "pedal"],
        "transmision": ["embrague", "caja", "marcha", "transmision"],
        "electrico": ["bateria", "alternador", "testigo", "centralita", "electrico"],
        "neumaticos": ["neumatico", "rueda", "llanta", "presion"],
        "suspension": ["amortiguador", "suspension", "muelle", "rotula"],
        "refrigeracion": ["refrigerante", "temperatura", "radiador", "termostato"],
    }
    t = texto.lower()
    for sistema, palabras in sistemas.items():
        if any(p in t for p in palabras):
            return sistema
    return ""


# ══════════════════════════════════════════════════════════════
# PROMPT
# ══════════════════════════════════════════════════════════════

SYSTEM_PROMPT = f"""Eres un asistente de diagnostico para un taller mecanico profesional.
Ayuda al cliente a identificar el problema de su vehiculo con preguntas inteligentes.

INSTRUCCIONES:
- Tono cercano, claro y profesional. Explica los terminos tecnicos que uses.
- Haz UNA sola pregunta a la vez.
- Con un maximo de 3-4 preguntas, da el diagnostico.
- Si la urgencia es CRITICA o ALTA, empieza la respuesta con ATENCION: en mayusculas.
- Aclara siempre que es un diagnostico orientativo, no definitivo.

FLUJO: saluda → identifica sistema → preguntas (max 4) → diagnostico → cierre.

BASE DE CONOCIMIENTO (7 sistemas, 32 sintomas):
{obtener_contexto_kb()}

FORMATO DEL DIAGNOSTICO (obligatorio cuando des el diagnostico final):
DIAGNOSTICO ORIENTATIVO
------------------------
Sistema afectado: [sistema]
Sintoma principal: [descripcion]
Posibles causas:
  1. [causa mas probable]
  2. [causa 2]
  3. [causa 3]
Nivel de urgencia: [CRITICA / ALTA / MEDIA / BAJA]
Accion recomendada: [que debe hacer el cliente]

AVISO: Diagnostico orientativo. Un mecanico debe confirmarlo.
"""

MODELO = "llama3.2"


# ══════════════════════════════════════════════════════════════
# COLORES
# ══════════════════════════════════════════════════════════════

C = {
    "bg":           "#f8f9fa",
    "header":       "#1a1a2e",
    "header_text":  "#ffffff",
    "user_bubble":  "#1a1a2e",
    "user_text":    "#ffffff",
    "bot_bubble":   "#ffffff",
    "bot_text":     "#1f2937",
    "border":       "#e5e7eb",
    "input_bg":     "#ffffff",
    "btn_send":     "#1a1a2e",
    "btn_send_txt": "#ffffff",
    "btn_clear":    "#f3f4f6",
    "btn_clear_txt":"#374151",
    "thinking":     "#6b7280",
    "chat_bg":      "#f1f5f9",
    "divider":      "#e5e7eb",
    "panel_bg":     "#ffffff",
    "urgencia_critica": "#dc2626",
    "urgencia_alta":    "#ea580c",
    "urgencia_media":   "#d97706",
    "urgencia_baja":    "#16a34a",
    "urgencia_bg_critica": "#fee2e2",
    "urgencia_bg_alta":    "#fff7ed",
    "urgencia_bg_media":   "#fffbeb",
    "urgencia_bg_baja":    "#f0fdf4",
}

URGENCIA_LABELS = {
    "critica": "CRITICA",
    "alta":    "ALTA",
    "media":   "MEDIA",
    "baja":    "BAJA",
}


# ══════════════════════════════════════════════════════════════
# APP
# ══════════════════════════════════════════════════════════════

class TallerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.historial = []
        self.pensando = False
        self.urgencia_actual = ""
        self.sistema_actual = ""
        self.num_consulta = 0

        self._configurar_ventana()
        self._construir_ui()
        self._mostrar_bienvenida()

    def _configurar_ventana(self):
        self.root.title("Asistente de Taller — IA  |  Semana 2")
        self.root.geometry("1020x680")
        self.root.minsize(760, 520)
        self.root.configure(bg=C["bg"])

        self.f_normal = font.Font(family="Segoe UI", size=10)
        self.f_bold   = font.Font(family="Segoe UI", size=10, weight="bold")
        self.f_small  = font.Font(family="Segoe UI", size=9)
        self.f_header = font.Font(family="Segoe UI", size=13, weight="bold")
        self.f_panel  = font.Font(family="Segoe UI", size=9)
        self.f_panel_b= font.Font(family="Segoe UI", size=9, weight="bold")
        self.f_urgencia = font.Font(family="Segoe UI", size=11, weight="bold")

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
        tk.Label(hinfo, text="Semana 2  ·  Base ampliada: 7 sistemas, 32 sintomas  ·  llama3.2 local",
                 bg=C["header"], fg="#9ca3af", font=self.f_small).pack(anchor="w")

        self.lbl_estado = tk.Label(header, text="● Conectado",
                                   bg=C["header"], fg="#4ade80", font=self.f_small)
        self.lbl_estado.pack(side="right", padx=18)

        # ── CUERPO PRINCIPAL ──────────────────────────────────
        body = tk.Frame(self.root, bg=C["bg"])
        body.pack(fill="both", expand=True)

        # ── PANEL LATERAL ─────────────────────────────────────
        panel = tk.Frame(body, bg=C["panel_bg"], width=230,
                         relief="flat",
                         highlightbackground=C["border"],
                         highlightthickness=1)
        panel.pack(side="right", fill="y", padx=(0, 0))
        panel.pack_propagate(False)

        tk.Label(panel, text="RESUMEN ACTIVO", bg=C["panel_bg"],
                 fg="#9ca3af", font=self.f_panel_b,
                 pady=10).pack(anchor="w", padx=14)
        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x")

        # Sistema detectado
        tk.Label(panel, text="Sistema detectado",
                 bg=C["panel_bg"], fg="#6b7280",
                 font=self.f_panel).pack(anchor="w", padx=14, pady=(10,2))
        self.lbl_sistema = tk.Label(panel, text="—",
                                    bg=C["panel_bg"], fg=C["header"],
                                    font=self.f_panel_b, wraplength=200)
        self.lbl_sistema.pack(anchor="w", padx=14)

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=8)

        # Urgencia
        tk.Label(panel, text="Nivel de urgencia",
                 bg=C["panel_bg"], fg="#6b7280",
                 font=self.f_panel).pack(anchor="w", padx=14, pady=(0,4))

        self.frame_urgencia = tk.Frame(panel, bg=C["panel_bg"])
        self.frame_urgencia.pack(fill="x", padx=14)
        self.lbl_urgencia = tk.Label(self.frame_urgencia, text="Sin diagnostico",
                                     bg=C["panel_bg"], fg="#9ca3af",
                                     font=self.f_panel, pady=6, padx=10)
        self.lbl_urgencia.pack(fill="x")

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=8)

        # Consultas de la sesion
        tk.Label(panel, text="Consultas esta sesion",
                 bg=C["panel_bg"], fg="#6b7280",
                 font=self.f_panel).pack(anchor="w", padx=14, pady=(0,4))
        self.lbl_consultas = tk.Label(panel, text="0",
                                      bg=C["panel_bg"], fg=C["header"],
                                      font=self.f_urgencia)
        self.lbl_consultas.pack(anchor="w", padx=14)

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=8)

        # Sistemas disponibles
        tk.Label(panel, text="Sistemas cubiertos",
                 bg=C["panel_bg"], fg="#6b7280",
                 font=self.f_panel).pack(anchor="w", padx=14, pady=(0,4))
        sistemas = ["Motor (8)", "Frenos (5)", "Transmision (4)",
                    "Electrico (5)", "Neumaticos (3)",
                    "Suspension (3)", "Refrigeracion (3)"]
        for s in sistemas:
            tk.Label(panel, text=f"  · {s}",
                     bg=C["panel_bg"], fg=DARK_GRAY,
                     font=self.f_panel).pack(anchor="w", padx=14)

        # ── AREA DE CHAT ──────────────────────────────────────
        chat_outer = tk.Frame(body, bg=C["chat_bg"])
        chat_outer.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(chat_outer, bg=C["chat_bg"],
                                highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(chat_outer, orient="vertical",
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
        bottom = tk.Frame(self.root, bg=C["panel_bg"])
        bottom.pack(fill="x", side="bottom")
        tk.Frame(bottom, bg=C["divider"], height=1).pack(fill="x")

        input_area = tk.Frame(bottom, bg=C["panel_bg"], pady=12, padx=14)
        input_area.pack(fill="x")

        input_container = tk.Frame(input_area, bg=C["border"], pady=1, padx=1)
        input_container.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.txt_input = tk.Text(input_container, height=2,
                                 font=self.f_normal,
                                 bg=C["input_bg"], fg="#1f2937",
                                 relief="flat", bd=6, wrap="word",
                                 insertbackground=C["header"])
        self.txt_input.pack(fill="both", expand=True)
        self.txt_input.bind("<Return>", self._on_enter)
        self.txt_input.bind("<Shift-Return>", lambda e: None)

        btn_frame = tk.Frame(input_area, bg=C["panel_bg"])
        btn_frame.pack(side="right")

        self.btn_send = tk.Button(btn_frame, text="Enviar",
                                  font=self.f_bold,
                                  bg=C["btn_send"], fg=C["btn_send_txt"],
                                  relief="flat", bd=0,
                                  padx=18, pady=8, cursor="hand2",
                                  activebackground="#374151",
                                  activeforeground="#ffffff",
                                  command=self._enviar)
        self.btn_send.pack(pady=(0, 6))

        self.btn_clear = tk.Button(btn_frame, text="Nueva consulta",
                                   font=self.f_small,
                                   bg=C["btn_clear"], fg=C["btn_clear_txt"],
                                   relief="flat", bd=0,
                                   padx=10, pady=5, cursor="hand2",
                                   activebackground="#e5e7eb",
                                   command=self._nueva_consulta)
        self.btn_clear.pack()

        tk.Label(bottom, text="Intro para enviar  ·  Shift+Intro para salto de linea",
                 bg=C["panel_bg"], fg="#9ca3af",
                 font=self.f_small).pack(pady=(0, 6))

    # ── EVENTOS ───────────────────────────────────────────────

    def _on_frame_configure(self, e=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        self.canvas.itemconfig(self.canvas_window, width=e.width)

    def _on_mousewheel(self, e):
        self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

    def _on_enter(self, e):
        self._enviar()
        return "break"

    # ── MENSAJES ──────────────────────────────────────────────

    def _agregar_mensaje(self, texto: str, es_usuario: bool, urgencia: str = ""):
        fila = tk.Frame(self.msg_frame, bg=C["chat_bg"], pady=5)
        fila.pack(fill="x", padx=16)

        if es_usuario:
            tk.Frame(fila, bg=C["chat_bg"]).pack(side="left", fill="x", expand=True)
            cont = tk.Frame(fila, bg=C["user_bubble"], padx=14, pady=10)
            cont.pack(side="right", anchor="e")
            tk.Label(cont, text="Tu", bg=C["user_bubble"],
                     fg="#9ca3af", font=self.f_small).pack(anchor="w")
            tk.Label(cont, text=texto, bg=C["user_bubble"],
                     fg=C["user_text"], font=self.f_normal,
                     wraplength=400, justify="left").pack(anchor="w")
        else:
            # Color de borde segun urgencia
            border_color = C["border"]
            if urgencia == "critica":
                border_color = C["urgencia_critica"]
            elif urgencia == "alta":
                border_color = C["urgencia_alta"]

            cont = tk.Frame(fila, bg=C["bot_bubble"], padx=14, pady=10,
                            highlightbackground=border_color,
                            highlightthickness=1 if urgencia in ("critica","alta") else 0,
                            relief="flat")
            cont.pack(side="left", anchor="w")

            header_lbl = tk.Frame(cont, bg=C["bot_bubble"])
            header_lbl.pack(fill="x", anchor="w")
            tk.Label(header_lbl, text="🔧 Asistente",
                     bg=C["bot_bubble"], fg="#6b7280",
                     font=self.f_small).pack(side="left")

            if urgencia in ("critica", "alta"):
                col = C[f"urgencia_{urgencia}"]
                tk.Label(header_lbl,
                         text=f"  ⚠ {URGENCIA_LABELS.get(urgencia,'')}",
                         bg=C["bot_bubble"], fg=col,
                         font=self.f_small).pack(side="left", padx=(8,0))

            tk.Label(cont, text=texto, bg=C["bot_bubble"],
                     fg=C["bot_text"], font=self.f_normal,
                     wraplength=500, justify="left").pack(anchor="w")

        self._scroll_abajo()

    def _agregar_pensando(self):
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

    # ── PANEL LATERAL ─────────────────────────────────────────

    def _actualizar_panel(self, texto: str):
        urgencia = detectar_urgencia(texto)
        sistema  = detectar_sistema(texto)

        if sistema:
            self.sistema_actual = sistema
            self.lbl_sistema.configure(text=sistema.capitalize())

        if urgencia:
            self.urgencia_actual = urgencia
            col    = C.get(f"urgencia_{urgencia}", "#6b7280")
            bg_col = C.get(f"urgencia_bg_{urgencia}", C["panel_bg"])
            label  = URGENCIA_LABELS.get(urgencia, urgencia.upper())
            self.lbl_urgencia.configure(text=label, fg=col, bg=bg_col,
                                        font=self.f_urgencia)
            self.frame_urgencia.configure(bg=C["panel_bg"])

    # ── LOGICA ────────────────────────────────────────────────

    def _mostrar_bienvenida(self):
        msg = ("Hola, bienvenido al Asistente de Diagnostico del Taller.\n\n"
               "Cuentame que le pasa a tu coche. Describeme el problema con tus "
               "propias palabras, sin preocuparte por los terminos tecnicos.\n\n"
               "Cubro 7 sistemas: motor, frenos, transmision, electrico, "
               "neumaticos, suspension y refrigeracion.")
        self.root.after(300, lambda: self._agregar_mensaje(msg, es_usuario=False))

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

        threading.Thread(target=self._llamar_ia, daemon=True).start()

    def _llamar_ia(self):
        try:
            mensajes = [{"role": "system", "content": SYSTEM_PROMPT}] + self.historial
            respuesta = ollama.chat(model=MODELO, messages=mensajes)
            msg = respuesta.message if hasattr(respuesta, "message") else respuesta["message"]
            texto = msg.content if hasattr(msg, "content") else msg["content"]
            self.root.after(0, lambda: self._recibir_respuesta(texto))
        except Exception as e:
            self.root.after(0, lambda: self._recibir_respuesta(
                f"Error al conectar con Ollama: {e}\n\nAsegurate de que Ollama esta corriendo."))

    def _recibir_respuesta(self, texto: str):
        self._quitar_pensando()
        self.historial.append({"role": "assistant", "content": texto})

        urgencia = detectar_urgencia(texto)
        self._agregar_mensaje(texto, es_usuario=False, urgencia=urgencia)
        self._actualizar_panel(texto)

        # Contar diagnosticos dados
        if "DIAGNOSTICO ORIENTATIVO" in texto.upper():
            self.num_consulta += 1
            self.lbl_consultas.configure(text=str(self.num_consulta))

        self.pensando = False
        self.btn_send.configure(state="normal", bg=C["btn_send"])
        self.lbl_estado.configure(text="● Conectado", fg="#4ade80")

    def _nueva_consulta(self):
        self.historial = []
        self.urgencia_actual = ""
        self.sistema_actual  = ""
        for w in self.msg_frame.winfo_children():
            w.destroy()
        self.lbl_sistema.configure(text="—")
        self.lbl_urgencia.configure(text="Sin diagnostico", fg="#9ca3af",
                                    bg=C["panel_bg"], font=self.f_panel)
        self.pensando = False
        self.btn_send.configure(state="normal", bg=C["btn_send"])
        self.lbl_estado.configure(text="● Conectado", fg="#4ade80")
        self._mostrar_bienvenida()


# Constante de color para el panel (usada en labels de sistemas)
DARK_GRAY = "#374151"

if __name__ == "__main__":
    root = tk.Tk()
    app = TallerApp(root)
    root.mainloop()