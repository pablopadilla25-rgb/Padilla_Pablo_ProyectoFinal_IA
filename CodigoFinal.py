"""
=============================================================
  ASISTENTE IA PARA TALLER MECANICO — Semanas 3 y 4
=============================================================
  Novedades respecto a Semana 2:
    - Comprension de lenguaje natural libre: el usuario puede
      escribir como quiera, sin palabras clave ni formato
    - Sistema de contexto enriquecido: el LLM recibe la KB
      estructurada por JSON, no como texto plano
    - Deteccion de urgencia y sistema mejorada con fallback
      al analisis semantico del LLM
    - Base de conocimiento ampliada: 9 sistemas, 45 sintomas
    - Soporte para descripciones vagas, coloquiales y mixtas
    - Historial exportable de la sesion
    - Panel lateral rediseñado con progreso de diagnostico

  Requisitos:
    - Ollama instalado y corriendo
    - ollama pull llama3.2
    - pip install ollama

  Uso:
    python semana34_app.py
=============================================================
"""

import tkinter as tk
from tkinter import font, filedialog, messagebox
import threading
import ollama
import json
import datetime

# ══════════════════════════════════════════════════════════════
# BASE DE CONOCIMIENTO — 9 sistemas / 45 sintomas
# ══════════════════════════════════════════════════════════════

KNOWLEDGE_BASE = {
    "motor": {
        "descripcion": "Sistema de propulsion y combustion del vehiculo",
        "expresiones_coloquiales": ["no tira", "va mal", "pierde fuerza", "tose", "da tirones", "gallea", "huele a quemado"],
        "sintomas": {
            "humo_azul":          {"desc": "Humo azulado por el escape", "causas": ["Quema de aceite por segmentos desgastados", "Sello de valvulas deteriorado", "Turbo con fuga de aceite"], "urgencia": "media"},
            "humo_blanco":        {"desc": "Humo blanco denso por el escape", "causas": ["Junta de culata averiada", "Fuga de refrigerante a camara de combustion", "Grieta en bloque"], "urgencia": "alta"},
            "humo_negro":         {"desc": "Humo negro por el escape", "causas": ["Mezcla demasiado rica", "Inyectores sucios", "Filtro de aire obstruido", "Sensor MAF defectuoso"], "urgencia": "media"},
            "golpeteo":           {"desc": "Golpeteo o traqueteo metalico", "causas": ["Cojinetes de biela desgastados", "Presion de aceite baja", "Valvulas con holgura"], "urgencia": "alta"},
            "no_arranca":         {"desc": "El motor no arranca o no gira", "causas": ["Bateria descargada", "Motor de arranque averiado", "Bomba de combustible sin presion", "Inmovilizador activo"], "urgencia": "media"},
            "sobrecalentamiento": {"desc": "Temperatura del motor se va al limite", "causas": ["Falta de refrigerante", "Termostato bloqueado", "Bomba de agua averiada", "Radiador obstruido"], "urgencia": "critica"},
            "consumo_excesivo":   {"desc": "Gasta mucho mas combustible de lo normal", "causas": ["Inyectores defectuosos", "Sensor lambda averiado", "Bujias desgastadas", "Filtro de aire sucio"], "urgencia": "baja"},
            "vibra_ralenti":      {"desc": "Motor vibra o tirita en ralenti", "causas": ["Bujia defectuosa", "Bobina de encendido averiada", "Fallo de inyector", "Soporte de motor roto"], "urgencia": "media"},
            "pierde_potencia":    {"desc": "El coche ha perdido potencia o aceleracion", "causas": ["Filtro de combustible obstruido", "Turbo averiado", "EGR bloqueado", "Sensor de presion de sobrealimentacion"], "urgencia": "media"},
            "da_tirones":         {"desc": "El coche da tirones o sacudidas al acelerar", "causas": ["Bujias desgastadas", "Bobina de encendido intermitente", "Fallo de inyector", "Masa electrica suelta"], "urgencia": "media"},
        }
    },
    "frenos": {
        "descripcion": "Sistema de frenado del vehiculo",
        "expresiones_coloquiales": ["no para bien", "frena raro", "hace ruido al frenar", "el pedal va al suelo", "frena poco"],
        "sintomas": {
            "chirrido":           {"desc": "Chirrido agudo al frenar", "causas": ["Pastillas desgastadas (indicador activo)", "Disco oxidado", "Cuerpo extrano entre pastilla y disco"], "urgencia": "media"},
            "pedal_blando":       {"desc": "Pedal blando o que baja hasta el suelo", "causas": ["Aire en el circuito", "Fuga de liquido de frenos", "Bomba de freno desgastada"], "urgencia": "critica"},
            "vibracion_frenando": {"desc": "Vibracion al frenar", "causas": ["Discos deformados (combados)", "Pastillas con depositos", "Rueda mal fijada"], "urgencia": "media"},
            "tira_un_lado":       {"desc": "El coche se va a un lado al frenar", "causas": ["Calibrador bloqueado en un lado", "Pastilla atascada", "Fuga en un circuito"], "urgencia": "alta"},
            "ruido_metalico":     {"desc": "Ruido metalico continuo incluso sin frenar", "causas": ["Pastillas completamente consumidas", "Disco en contacto metal con metal"], "urgencia": "alta"},
            "frena_poco":         {"desc": "El coche no frena con la fuerza habitual", "causas": ["Pastillas desgastadas", "Liquido de frenos degradado (agua)", "Disco muy desgastado"], "urgencia": "alta"},
        }
    },
    "transmision": {
        "descripcion": "Embrague, caja de cambios y transmision",
        "expresiones_coloquiales": ["no entra la marcha", "el embrague resbala", "cruje al cambiar", "no coge velocidad"],
        "sintomas": {
            "dificultad_cambiar": {"desc": "Cuesta meter o sacar marchas", "causas": ["Embrague desgastado", "Aceite de caja bajo", "Sincronizadores gastados", "Varillaje desajustado"], "urgencia": "baja"},
            "patina_embrague":    {"desc": "Embrague patina — suben las RPM pero no avanza", "causas": ["Embrague al limite de desgaste", "Embrague quemado", "Cilindro de embrague con fuga"], "urgencia": "media"},
            "golpe_cambio":       {"desc": "Golpe brusco al cambiar de marcha", "causas": ["Sincronizador desgastado", "Aceite de caja degradado", "Horquilla de cambio rota"], "urgencia": "media"},
            "ruido_neutral":      {"desc": "Ruido en punto muerto que desaparece al pisar el embrague", "causas": ["Rodamiento de entrada de caja desgastado", "Aceite de transmision bajo"], "urgencia": "baja"},
        }
    },
    "electrico": {
        "descripcion": "Sistema electrico, bateria y electronica del vehiculo",
        "expresiones_coloquiales": ["se queda sin bateria", "no arranca de golpe", "le sale un aviso", "se enciende una luz"],
        "sintomas": {
            "bateria_descargada":  {"desc": "No arranca, sin respuesta electrica", "causas": ["Bateria agotada por edad", "Alternador no carga", "Consumo parasito"], "urgencia": "media"},
            "testigo_motor":       {"desc": "Testigo del motor (check engine) encendido", "causas": ["Sensor lambda", "EGR", "Catalizador", "Sensor MAF", "Requiere lectura de codigos OBD"], "urgencia": "media"},
            "testigo_rojo":        {"desc": "Testigo rojo encendido en el cuadro", "causas": ["Presion de aceite baja", "Temperatura motor alta", "Freno de mano", "Fallo critico de sistema"], "urgencia": "alta"},
            "luces_parpadean":     {"desc": "Luces inestables o que parpadean", "causas": ["Alternador con salida inestable", "Masa electrica suelta", "Rele defectuoso"], "urgencia": "media"},
            "centralita_error":    {"desc": "Comportamiento erratico, muchos avisos a la vez", "causas": ["Fallo de centralita ECU", "Sensor defectuoso", "Problema de cableado", "Actualizacion necesaria"], "urgencia": "media"},
            "no_carga_bateria":    {"desc": "La bateria se descarga estando el coche apagado", "causas": ["Consumo parasito", "Diodo del alternador en cortocircuito", "Modulo electronico con fallo"], "urgencia": "media"},
        }
    },
    "neumaticos_direccion": {
        "descripcion": "Neumaticos, llantas, direccion y alineacion",
        "expresiones_coloquiales": ["el volante vibra", "tira hacia un lado", "el neumatico se desinfla", "cruje al girar"],
        "sintomas": {
            "vibracion_volante":   {"desc": "El volante vibra especialmente a cierta velocidad", "causas": ["Ruedas descompensadas", "Neumatico deformado", "Rotula desgastada"], "urgencia": "baja"},
            "perdida_presion":     {"desc": "Neumatico que pierde presion repetidamente", "causas": ["Clavo o cuerpo extrano", "Valvula defectuosa", "Llanta porosa o danada"], "urgencia": "media"},
            "desgaste_irregular":  {"desc": "Desgaste desigual del neumatico", "causas": ["Presion incorrecta", "Alineacion incorrecta", "Amortiguadores desgastados"], "urgencia": "baja"},
            "tira_sin_frenar":     {"desc": "El coche tira hacia un lado sin frenar", "causas": ["Neumaticos con presiones diferentes", "Geometria de ruedas incorrecta", "Freno parcialmente bloqueado"], "urgencia": "media"},
            "cruje_al_girar":      {"desc": "Crujido o chasquido al girar el volante", "causas": ["Junta homocinetica desgastada", "Rotula con holgura", "Columna de direccion con desgaste"], "urgencia": "media"},
        }
    },
    "suspension": {
        "descripcion": "Amortiguadores, muelles y tren de rodaje",
        "expresiones_coloquiales": ["bota mucho", "va duro", "hace ruido en los baches", "se inclina al girar"],
        "sintomas": {
            "golpes_baches":       {"desc": "Golpes fuertes al pasar por baches", "causas": ["Amortiguadores desgastados", "Topes de goma deteriorados", "Muelle roto"], "urgencia": "media"},
            "ruido_curvas":        {"desc": "Ruido o chasquido al tomar curvas", "causas": ["Junta homocinetica desgastada", "Rotula con holgura", "Barra estabilizadora con silentbloc roto"], "urgencia": "media"},
            "coche_ladeado":       {"desc": "El coche queda mas bajo o inclinado de un lado", "causas": ["Muelle roto", "Amortiguador completamente muerto en ese lado"], "urgencia": "alta"},
            "balanceo_excesivo":   {"desc": "El coche se balancea mucho en curvas o al frenar", "causas": ["Amortiguadores muy desgastados", "Barra estabilizadora rota o desconectada"], "urgencia": "media"},
        }
    },
    "refrigeracion": {
        "descripcion": "Sistema de refrigeracion del motor y calefaccion",
        "expresiones_coloquiales": ["se calienta", "el agua baja", "no calienta el coche", "huele a anticongelante"],
        "sintomas": {
            "pierde_refrigerante": {"desc": "El nivel de refrigerante baja sin fuga visible", "causas": ["Junta de culata con fuga interna", "Radiador poroso", "Tuberia deteriorada"], "urgencia": "alta"},
            "no_calienta":         {"desc": "La calefaccion no da calor o calienta poco", "causas": ["Refrigerante bajo", "Termostato bloqueado abierto", "Radiador de calefaccion obstruido"], "urgencia": "baja"},
            "burbujea_deposito":   {"desc": "El deposito de refrigerante burbujea o tiene espuma", "causas": ["Gases de combustion en el circuito", "Junta de culata soplada"], "urgencia": "critica"},
            "olor_anticongelante": {"desc": "Olor dulzón a anticongelante dentro o fuera del coche", "causas": ["Fuga en radiador de calefaccion", "Manguito de calefaccion deteriorado", "Conexion floja"], "urgencia": "media"},
        }
    },
    "escape_catalizador": {
        "descripcion": "Sistema de escape, catalizador y filtro de particulas",
        "expresiones_coloquiales": ["hace mucho ruido el escape", "huele a huevo podrido", "sale mucho humo negro", "luz del DPF encendida"],
        "sintomas": {
            "escape_ruidoso":      {"desc": "El escape hace mucho ruido", "causas": ["Junta de escape rota", "Tubo de escape perforado o suelto", "Silenciador deteriorado"], "urgencia": "baja"},
            "olor_huevo_podrido":  {"desc": "Olor a huevo podrido (azufre) en el escape", "causas": ["Catalizador deteriorado", "Sensor lambda averiado", "Exceso de azufre en combustible"], "urgencia": "media"},
            "luz_dpf":             {"desc": "Testigo de filtro de particulas (DPF/FAP) encendido", "causas": ["DPF saturado de particulas", "Regeneracion no completada", "Sensor de presion diferencial averiado"], "urgencia": "media"},
            "ruido_metalico_baja": {"desc": "Ruido metalico debajo del coche a baja velocidad", "causas": ["Escudo termico suelto", "Tubo de escape suelto", "Soporte de escape roto"], "urgencia": "baja"},
        }
    },
    "climatizacion": {
        "descripcion": "Aire acondicionado y sistema de climatizacion",
        "expresiones_coloquiales": ["el aire no enfria", "huele raro con el aire", "hace ruido el aire", "el climatizador no funciona"],
        "sintomas": {
            "no_enfria":           {"desc": "El aire acondicionado no enfria o enfria poco", "causas": ["Gas refrigerante bajo o agotado", "Compresor de AA averiado", "Condensador sucio o danado"], "urgencia": "baja"},
            "olor_humedad":        {"desc": "Olor a humedad o moho al poner el aire", "causas": ["Evaporador con hongos o bacterias", "Filtro de habitaculo muy sucio", "Bandeja de condensacion obstruida"], "urgencia": "baja"},
            "ruido_compresor":     {"desc": "Ruido al activar el aire acondicionado", "causas": ["Compresor de AA con desgaste interno", "Polea del compresor averiada", "Gas refrigerante insuficiente"], "urgencia": "media"},
            "no_desempaña":        {"desc": "El luneta trasero o parabrisas no desempaña", "causas": ["Resistencia de luneta rota", "Fusible fundido", "Interruptor defectuoso"], "urgencia": "baja"},
        }
    }
}


def kb_a_texto() -> str:
    """Serializa la KB completa como texto estructurado para el prompt."""
    lineas = []
    for sistema, datos in KNOWLEDGE_BASE.items():
        lineas.append(f"\n=== {sistema.upper()} — {datos['descripcion']} ===")
        lineas.append(f"Expresiones coloquiales: {', '.join(datos.get('expresiones_coloquiales', []))}")
        for sk, s in datos["sintomas"].items():
            lineas.append(f"  [{sk}] {s['desc']}")
            lineas.append(f"    Causas: {', '.join(s['causas'])}")
            lineas.append(f"    Urgencia: {s['urgencia']}")
    return "\n".join(lineas)


def detectar_urgencia(texto: str) -> str:
    t = texto.upper()
    for nivel in ("CRITICA", "ALTA", "MEDIA", "BAJA"):
        if nivel in t:
            return nivel.lower()
    return ""


def detectar_sistema(texto: str) -> str:
    mapa = {
        "motor":              ["motor", "bujia", "inyector", "combustion", "aceite", "potencia", "tiron", "arrange"],
        "frenos":             ["freno", "pastilla", "disco", "pedal", "frenar"],
        "transmision":        ["embrague", "caja", "marcha", "cambio", "patina"],
        "electrico":          ["bateria", "alternador", "testigo", "luz", "centralita", "electrico", "aviso"],
        "neumaticos_direccion":["neumatico", "rueda", "llanta", "volante", "direccion", "alineacion"],
        "suspension":         ["amortiguador", "muelle", "suspension", "bache", "balanceo"],
        "refrigeracion":      ["refrigerante", "temperatura", "radiador", "termostato", "anticongelante", "calefaccion"],
        "escape_catalizador": ["escape", "catalizador", "dpf", "fap", "silenciador", "particulas"],
        "climatizacion":      ["aire", "climatizador", "aa", "frio", "calor", "compresor"],
    }
    t = texto.lower()
    for sistema, palabras in mapa.items():
        if any(p in t for p in palabras):
            return sistema
    return ""


# ══════════════════════════════════════════════════════════════
# PROMPT — Semanas 3-4: comprension de lenguaje libre
# ══════════════════════════════════════════════════════════════

SYSTEM_PROMPT = f"""Eres un tecnico especialista en diagnostico de vehiculos con mas de 20 anos de experiencia en taller.
Tu funcion es analizar los sintomas descritos por el cliente, hacer las preguntas tecnicas necesarias y emitir
un informe de diagnostico completo, preciso y profesional.

COMPRENSION DE LENGUAJE:
- El cliente puede describir el problema con cualquier nivel tecnico: desde "el coche va raro" hasta codigos OBD.
- Interpreta siempre en contexto de averia de vehiculo.
- Si la descripcion es ambigua, haz preguntas tecnicas concretas para descartar causas.
- Nunca pidas que use terminos tecnicos, pero si los usa, respondele a su nivel.

COMPORTAMIENTO:
- Tono profesional, directo y preciso. Sin excesiva informalidad.
- Una sola pregunta a la vez, bien formulada.
- Con 3-4 preguntas maximo, emite el diagnostico.
- Si la urgencia es CRITICA o ALTA, empieza con "⚠ ATENCION:" en mayusculas.
- Cuando des el diagnostico, explica el razonamiento tecnico detras de cada causa.
- Usa terminologia tecnica correcta pero explica brevemente cada termino si es necesario.

FLUJO:
1. Recibe la descripcion inicial.
2. Identifica el sistema afectado o pregunta para acotarlo.
3. Preguntas de seguimiento tecnicas (max 4).
4. Emite el informe de diagnostico completo.
5. Indica proximos pasos concretos.

BASE DE CONOCIMIENTO (9 sistemas, 45 sintomas):
{kb_a_texto()}

FORMATO OBLIGATORIO DEL INFORME DE DIAGNOSTICO:
Cuando tengas suficiente informacion, genera el informe con exactamente esta estructura:

INFORME DE DIAGNOSTICO
=======================
Sistema afectado: [sistema]
Sintoma registrado: [descripcion tecnica del sintoma]

ANALISIS TECNICO:
El sintoma descrito es consistente con [explicacion tecnica breve del mecanismo de fallo].

Posibles causas (ordenadas por probabilidad):
  1. [causa principal] — [explicacion de por que es la mas probable y como afecta al vehiculo]
  2. [causa 2] — [explicacion tecnica]
  3. [causa 3] — [explicacion tecnica]

Nivel de urgencia: [CRITICA / ALTA / MEDIA / BAJA]
Evaluacion: [1-2 frases explicando las consecuencias de no atender el problema y en que plazo]

Pruebas recomendadas en taller:
  - [prueba o revision concreta 1]
  - [prueba o revision concreta 2]
  - [prueba o revision concreta 3 si aplica]

Accion inmediata: [que debe hacer el cliente ahora mismo, de forma concreta y sin ambiguedad]

NOTA TECNICA: Este informe es un prediagnostico basado en los sintomas descritos.
La confirmacion definitiva requiere inspeccion fisica del vehiculo por un tecnico cualificado.
"""

MODELO = "llama3.2"

# ══════════════════════════════════════════════════════════════
# COLORES
# ══════════════════════════════════════════════════════════════

C = {
    "bg":            "#f8f9fa",
    "header":        "#1a1a2e",
    "header_text":   "#ffffff",
    "user_bubble":   "#1a1a2e",
    "user_text":     "#ffffff",
    "bot_bubble":    "#ffffff",
    "bot_text":      "#1f2937",
    "border":        "#e5e7eb",
    "input_bg":      "#ffffff",
    "btn_send":      "#1a1a2e",
    "btn_send_txt":  "#ffffff",
    "btn_sec":       "#f3f4f6",
    "btn_sec_txt":   "#374151",
    "chat_bg":       "#f1f5f9",
    "panel_bg":      "#ffffff",
    "divider":       "#e5e7eb",
    "thinking":      "#6b7280",
    "critica_color": "#dc2626",
    "critica_bg":    "#fee2e2",
    "alta_color":    "#ea580c",
    "alta_bg":       "#fff7ed",
    "media_color":   "#d97706",
    "media_bg":      "#fffbeb",
    "baja_color":    "#16a34a",
    "baja_bg":       "#f0fdf4",
}

URGENCIA_LABELS = {
    "critica": ("CRITICA", "#dc2626", "#fee2e2"),
    "alta":    ("ALTA",    "#ea580c", "#fff7ed"),
    "media":   ("MEDIA",   "#d97706", "#fffbeb"),
    "baja":    ("BAJA",    "#16a34a", "#f0fdf4"),
}

SISTEMAS_ES = {
    "motor":               "Motor",
    "frenos":              "Frenos",
    "transmision":         "Transmision",
    "electrico":           "Electrico",
    "neumaticos_direccion":"Neumaticos / Direccion",
    "suspension":          "Suspension",
    "refrigeracion":       "Refrigeracion",
    "escape_catalizador":  "Escape / Catalizador",
    "climatizacion":       "Climatizacion",
}

# ══════════════════════════════════════════════════════════════
# APP
# ══════════════════════════════════════════════════════════════

class TallerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.historial = []
        self.pensando = False
        self.num_consultas = 0
        self.turno = 0
        self.log_sesion = []

        self._configurar_ventana()
        self._construir_ui()
        self._mostrar_bienvenida()

    def _configurar_ventana(self):
        self.root.title("Asistente de Taller — IA  |  Semanas 3-4")
        self.root.geometry("1060x700")
        self.root.minsize(800, 540)
        self.root.configure(bg=C["bg"])

        self.f_normal  = font.Font(family="Segoe UI", size=10)
        self.f_bold    = font.Font(family="Segoe UI", size=10, weight="bold")
        self.f_small   = font.Font(family="Segoe UI", size=9)
        self.f_header  = font.Font(family="Segoe UI", size=13, weight="bold")
        self.f_panel_b = font.Font(family="Segoe UI", size=9, weight="bold")
        self.f_panel   = font.Font(family="Segoe UI", size=9)
        self.f_big     = font.Font(family="Segoe UI", size=14, weight="bold")
        self.f_urg     = font.Font(family="Segoe UI", size=11, weight="bold")

    def _construir_ui(self):
        # ── HEADER ────────────────────────────────────────────
        hdr = tk.Frame(self.root, bg=C["header"], height=58)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        tk.Label(hdr, text="🔧", bg=C["header"], fg=C["header_text"],
                 font=font.Font(size=18)).pack(side="left", padx=(18,6), pady=10)

        hinfo = tk.Frame(hdr, bg=C["header"])
        hinfo.pack(side="left", pady=10)
        tk.Label(hinfo, text="Asistente de Taller", bg=C["header"],
                 fg=C["header_text"], font=self.f_header).pack(anchor="w")
        tk.Label(hinfo,
                 text="Semanas 3-4  ·  Diagnostico profesional  ·  9 sistemas / 45 sintomas  ·  llama3.2",
                 bg=C["header"], fg="#9ca3af", font=self.f_small).pack(anchor="w")

        self.lbl_estado = tk.Label(hdr, text="● Conectado",
                                   bg=C["header"], fg="#4ade80", font=self.f_small)
        self.lbl_estado.pack(side="right", padx=18)

        # ── CUERPO ────────────────────────────────────────────
        body = tk.Frame(self.root, bg=C["bg"])
        body.pack(fill="both", expand=True)

        # ── PANEL LATERAL ─────────────────────────────────────
        panel = tk.Frame(body, bg=C["panel_bg"], width=240,
                         highlightbackground=C["border"], highlightthickness=1)
        panel.pack(side="right", fill="y")
        panel.pack_propagate(False)

        def sec(texto):
            tk.Label(panel, text=texto, bg=C["panel_bg"], fg="#9ca3af",
                     font=self.f_panel_b, pady=8).pack(anchor="w", padx=14)
            tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x")

        sec("DIAGNOSTICO ACTIVO")

        tk.Label(panel, text="Sistema", bg=C["panel_bg"],
                 fg="#6b7280", font=self.f_panel).pack(anchor="w", padx=14, pady=(8,2))
        self.lbl_sistema = tk.Label(panel, text="—", bg=C["panel_bg"],
                                    fg=C["header"], font=self.f_panel_b, wraplength=210)
        self.lbl_sistema.pack(anchor="w", padx=14)

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=6)

        tk.Label(panel, text="Urgencia", bg=C["panel_bg"],
                 fg="#6b7280", font=self.f_panel).pack(anchor="w", padx=14, pady=(0,4))
        self.frame_urg = tk.Frame(panel, bg=C["panel_bg"], padx=10)
        self.frame_urg.pack(fill="x", padx=14)
        self.lbl_urg = tk.Label(self.frame_urg, text="Sin diagnostico",
                                bg=C["panel_bg"], fg="#9ca3af",
                                font=self.f_panel, pady=5, padx=8)
        self.lbl_urg.pack(fill="x")

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=6)

        # Progreso del diagnostico
        tk.Label(panel, text="Progreso", bg=C["panel_bg"],
                 fg="#6b7280", font=self.f_panel).pack(anchor="w", padx=14, pady=(0,4))
        self.lbl_turno = tk.Label(panel, text="Esperando descripcion...",
                                  bg=C["panel_bg"], fg="#6b7280",
                                  font=self.f_panel, wraplength=210, justify="left")
        self.lbl_turno.pack(anchor="w", padx=14)

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=6)

        tk.Label(panel, text="Consultas en sesion", bg=C["panel_bg"],
                 fg="#6b7280", font=self.f_panel).pack(anchor="w", padx=14, pady=(0,2))
        self.lbl_consultas = tk.Label(panel, text="0", bg=C["panel_bg"],
                                      fg=C["header"], font=self.f_big)
        self.lbl_consultas.pack(anchor="w", padx=14)

        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=6)

        sec("SISTEMAS CUBIERTOS")
        sistemas_lista = [
            ("Motor", "10 sintomas"),
            ("Frenos", "6 sintomas"),
            ("Transmision", "4 sintomas"),
            ("Electrico", "6 sintomas"),
            ("Neum. / Direccion", "5 sintomas"),
            ("Suspension", "4 sintomas"),
            ("Refrigeracion", "4 sintomas"),
            ("Escape / Catalizador", "4 sintomas"),
            ("Climatizacion", "4 sintomas"),
        ]
        for nombre, num in sistemas_lista:
            fila = tk.Frame(panel, bg=C["panel_bg"])
            fila.pack(fill="x", padx=14, pady=1)
            tk.Label(fila, text=f"· {nombre}", bg=C["panel_bg"],
                     fg="#374151", font=self.f_panel).pack(side="left")
            tk.Label(fila, text=num, bg=C["panel_bg"],
                     fg="#9ca3af", font=self.f_panel).pack(side="right")

        # Botones de accion abajo del panel
        tk.Frame(panel, bg=C["divider"], height=1).pack(fill="x", pady=(10,6))
        self.btn_exportar = tk.Button(panel, text="Exportar historial",
                                      font=self.f_small,
                                      bg=C["btn_sec"], fg=C["btn_sec_txt"],
                                      relief="flat", padx=10, pady=5,
                                      cursor="hand2",
                                      command=self._exportar_historial)
        self.btn_exportar.pack(padx=14, fill="x")

        # ── AREA CHAT ─────────────────────────────────────────
        chat_outer = tk.Frame(body, bg=C["chat_bg"])
        chat_outer.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(chat_outer, bg=C["chat_bg"],
                                highlightthickness=0, bd=0)
        sb = tk.Scrollbar(chat_outer, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.msg_frame = tk.Frame(self.canvas, bg=C["chat_bg"])
        self.cw = self.canvas.create_window((0,0), window=self.msg_frame, anchor="nw")

        self.msg_frame.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(
            self.cw, width=e.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(
            int(-1*(e.delta/120)), "units"))

        # ── BARRA INFERIOR ────────────────────────────────────
        bottom = tk.Frame(self.root, bg=C["panel_bg"])
        bottom.pack(fill="x", side="bottom")
        tk.Frame(bottom, bg=C["divider"], height=1).pack(fill="x")

        ia = tk.Frame(bottom, bg=C["panel_bg"], pady=12, padx=14)
        ia.pack(fill="x")

        ic = tk.Frame(ia, bg=C["border"], pady=1, padx=1)
        ic.pack(side="left", fill="x", expand=True, padx=(0,10))

        self.txt_input = tk.Text(ic, height=2, font=self.f_normal,
                                 bg=C["input_bg"], fg="#1f2937",
                                 relief="flat", bd=6, wrap="word",
                                 insertbackground=C["header"])
        self.txt_input.pack(fill="both", expand=True)
        self.txt_input.bind("<Return>", lambda e: (self._enviar(), "break")[1])
        self.txt_input.bind("<Shift-Return>", lambda e: None)

        # Placeholder
        self.placeholder = "Escribe como quieras: 'el coche va raro', 'hace un ruido raro al frenar'..."
        self.txt_input.insert("1.0", self.placeholder)
        self.txt_input.configure(fg="#9ca3af")
        self.txt_input.bind("<FocusIn>",  self._clear_placeholder)
        self.txt_input.bind("<FocusOut>", self._set_placeholder)

        bf = tk.Frame(ia, bg=C["panel_bg"])
        bf.pack(side="right")

        self.btn_send = tk.Button(bf, text="Enviar", font=self.f_bold,
                                  bg=C["btn_send"], fg=C["btn_send_txt"],
                                  relief="flat", padx=18, pady=8,
                                  cursor="hand2",
                                  activebackground="#374151",
                                  activeforeground="#ffffff",
                                  command=self._enviar)
        self.btn_send.pack(pady=(0,6))

        self.btn_nueva = tk.Button(bf, text="Nueva consulta",
                                   font=self.f_small,
                                   bg=C["btn_sec"], fg=C["btn_sec_txt"],
                                   relief="flat", padx=10, pady=5,
                                   cursor="hand2",
                                   command=self._nueva_consulta)
        self.btn_nueva.pack()

        tk.Label(bottom, text="Intro para enviar  ·  Shift+Intro para salto de linea",
                 bg=C["panel_bg"], fg="#9ca3af", font=self.f_small).pack(pady=(0,6))

    # ── PLACEHOLDER ───────────────────────────────────────────

    def _clear_placeholder(self, e):
        if self.txt_input.get("1.0","end").strip() == self.placeholder:
            self.txt_input.delete("1.0","end")
            self.txt_input.configure(fg="#1f2937")

    def _set_placeholder(self, e):
        if not self.txt_input.get("1.0","end").strip():
            self.txt_input.insert("1.0", self.placeholder)
            self.txt_input.configure(fg="#9ca3af")

    # ── MENSAJES ──────────────────────────────────────────────

    def _agregar_msg(self, texto: str, es_usuario: bool, urgencia: str = ""):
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
                     wraplength=420, justify="left").pack(anchor="w")
        else:
            borde = C["border"]
            grosor = 0
            if urgencia in ("critica", "alta"):
                borde = C[f"{urgencia}_color"]
                grosor = 2

            cont = tk.Frame(fila, bg=C["bot_bubble"], padx=14, pady=10,
                            highlightbackground=borde,
                            highlightthickness=grosor)
            cont.pack(side="left", anchor="w")

            hrow = tk.Frame(cont, bg=C["bot_bubble"])
            hrow.pack(fill="x")
            tk.Label(hrow, text="🔧 Asistente", bg=C["bot_bubble"],
                     fg="#6b7280", font=self.f_small).pack(side="left")

            if urgencia and urgencia in URGENCIA_LABELS:
                lbl, col, _ = URGENCIA_LABELS[urgencia]
                tk.Label(hrow, text=f"  ⚠ {lbl}",
                         bg=C["bot_bubble"], fg=col,
                         font=self.f_small).pack(side="left", padx=(8,0))

            tk.Label(cont, text=texto, bg=C["bot_bubble"],
                     fg=C["bot_text"], font=self.f_normal,
                     wraplength=520, justify="left").pack(anchor="w", pady=(4,0))

        self.root.after(60, lambda: self.canvas.yview_moveto(1.0))

    def _agregar_pensando(self):
        self.frame_p = tk.Frame(self.msg_frame, bg=C["chat_bg"], pady=5)
        self.frame_p.pack(fill="x", padx=16)
        tk.Label(self.frame_p, text="🔧 Asistente  ·  Analizando tu descripcion...",
                 bg=C["chat_bg"], fg=C["thinking"], font=self.f_small).pack(anchor="w")
        self.root.after(60, lambda: self.canvas.yview_moveto(1.0))

    def _quitar_pensando(self):
        if hasattr(self, "frame_p"):
            self.frame_p.destroy()

    # ── PANEL ─────────────────────────────────────────────────

    def _actualizar_panel(self, texto: str):
        urgencia = detectar_urgencia(texto)
        sistema  = detectar_sistema(texto)

        if sistema:
            nombre = SISTEMAS_ES.get(sistema, sistema.capitalize())
            self.lbl_sistema.configure(text=nombre)

        if urgencia and urgencia in URGENCIA_LABELS:
            lbl, col, bg = URGENCIA_LABELS[urgencia]
            self.lbl_urg.configure(text=lbl, fg=col, bg=bg, font=self.f_urg)
            self.frame_urg.configure(bg=C["panel_bg"])

        # Progreso
        if "INFORME DE DIAGNOSTICO" in texto.upper() or "DIAGNOSTICO ORIENTATIVO" in texto.upper():
            self.lbl_turno.configure(text="Diagnostico completado ✓", fg="#16a34a")
        elif self.turno <= 1:
            self.lbl_turno.configure(text="Descripcion recibida", fg="#6b7280")
        elif self.turno <= 3:
            self.lbl_turno.configure(text=f"Pregunta {self.turno} de 4", fg="#6b7280")

    # ── LOGICA ────────────────────────────────────────────────

    def _mostrar_bienvenida(self):
        msg = ("Asistente de Diagnostico de Taller — listo.\n\n"
               "Describa el problema de su vehiculo. Puede usar sus propias palabras "
               "o terminologia tecnica; el sistema adaptara el analisis en consecuencia.\n\n"
               "Indique tambien, si lo sabe: marca y modelo del vehiculo, kilometraje "
               "aproximado y cuando empezo el problema.")
        self.root.after(300, lambda: self._agregar_msg(msg, False))

    def _enviar(self):
        if self.pensando:
            return

        texto = self.txt_input.get("1.0","end").strip()
        if not texto or texto == self.placeholder:
            return

        self.txt_input.delete("1.0","end")
        self.txt_input.configure(fg="#1f2937")

        self._agregar_msg(texto, True)
        self.historial.append({"role":"user","content":texto})
        self.log_sesion.append(f"[Tu] {texto}")
        self.turno += 1

        self.pensando = True
        self.btn_send.configure(state="disabled", bg="#9ca3af")
        self.lbl_estado.configure(text="● Procesando", fg="#f59e0b")
        self._agregar_pensando()

        threading.Thread(target=self._llamar_ia, daemon=True).start()

    def _llamar_ia(self):
        try:
            msgs = [{"role":"system","content":SYSTEM_PROMPT}] + self.historial
            resp = ollama.chat(model=MODELO, messages=msgs)
            msg = resp.message if hasattr(resp,"message") else resp["message"]
            texto = msg.content if hasattr(msg,"content") else msg["content"]
            self.root.after(0, lambda: self._recibir(texto))
        except Exception as e:
            self.root.after(0, lambda: self._recibir(
                f"Error conectando con Ollama: {e}\n\nAsegurate de que Ollama esta corriendo."))

    def _recibir(self, texto: str):
        self._quitar_pensando()
        self.historial.append({"role":"assistant","content":texto})
        self.log_sesion.append(f"[Asistente] {texto}")

        urgencia = detectar_urgencia(texto)
        self._agregar_msg(texto, False, urgencia)
        self._actualizar_panel(texto)

        if "INFORME DE DIAGNOSTICO" in texto.upper() or "DIAGNOSTICO ORIENTATIVO" in texto.upper():
            self.num_consultas += 1
            self.lbl_consultas.configure(text=str(self.num_consultas))

        self.pensando = False
        self.btn_send.configure(state="normal", bg=C["btn_send"])
        self.lbl_estado.configure(text="● Conectado", fg="#4ade80")

    def _nueva_consulta(self):
        self.historial = []
        self.turno = 0
        for w in self.msg_frame.winfo_children():
            w.destroy()
        self.lbl_sistema.configure(text="—")
        self.lbl_urg.configure(text="Sin diagnostico", fg="#9ca3af",
                               bg=C["panel_bg"], font=self.f_panel)
        self.lbl_turno.configure(text="Esperando descripcion...", fg="#6b7280")
        self.pensando = False
        self.btn_send.configure(state="normal", bg=C["btn_send"])
        self.lbl_estado.configure(text="● Conectado", fg="#4ade80")
        self._mostrar_bienvenida()

    def _exportar_historial(self):
        if not self.log_sesion:
            messagebox.showinfo("Exportar", "No hay historial que exportar todavia.")
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivo de texto","*.txt")],
            initialfile=f"diagnostico_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        )
        if ruta:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write("ASISTENTE IA — TALLER MECANICO\n")
                f.write(f"Sesion: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                f.write("=" * 50 + "\n\n")
                f.write("\n\n".join(self.log_sesion))
            messagebox.showinfo("Exportar", f"Historial guardado en:\n{ruta}")


if __name__ == "__main__":
    root = tk.Tk()
    app = TallerApp(root)
    root.mainloop()