# Padilla_Pablo_ProyectoFinal_IA
Act FINAL Bloque 4 - Parte 2 - Prototipado de Automatización Inteligente
¿Qué es este proyecto?
Un asistente de diagnóstico para talleres mecánicos basado en inteligencia artificial
conversacional. El usuario describe el problema de su vehículo en lenguaje natural — sin
necesidad de términos técnicos — y el sistema realiza preguntas de seguimiento para afinar
el diagnóstico, generando finalmente un informe técnico estructurado con causas
probables, nivel de urgencia y pruebas recomendadas.
Todo el procesamiento de IA ocurre en local mediante Ollama, sin conexión a internet, sin
cuenta y sin coste. La interfaz es una aplicación de escritorio desarrollada con Tkinter,
incluido en Python sin instalación adicional.

Instalación y puesta en marcha
1 Instalar Python 3.9+ desde python.org si no lo tienes ya.
2 Instalar Ollama desde ollama.com/download (Windows, Mac o Linux)
3 Descargar el modelo de IA ejecutando en la terminal: ollama pull llama3.2 (~2 GB, solo la primera vez).
4 Instalar la librería de Python: pip install ollama
5 Ejecutar la aplicación final: python semana34_app.py

# 1. Descargar el modelo (solo la primera vez)
ollama pull llama3.2
# 2. Instalar dependencia
pip install ollama
# 3. Lanzar la app
python CodigoFinal.py

Base de conocimiento
El sistema cubre 9 sistemas del vehículo con 45 síntomas documentados. Cada síntoma
incluye descripción, causas ordenadas por probabilidad y nivel de urgencia.
- Motor 10
Humo, golpeteo, tirones, no arranca, sobrecalentamiento...
- Frenos 6
Chirrido, pedal blando, vibración, derrapa al frenar...
- Transmisión 4
Embrague patina, dificultad al cambiar, golpe al meter marcha...
- Eléctrico 6
Batería, testigos, centralita, alternador, consumo parasito...
- Neumáticos / Dirección 5
Vibración volante, pérdida de presión, alineación, crujido...
- Suspensión 4
Golpes en baches, ruido en curvas, coche ladeado, balanceo...
- Refrigeración 4
Fuga refrigerante, calefacción fría, burbujas en depósito...
- Escape / Catalizador 4
Escape ruidoso, olor azufre, luz DPF, ruido metálico...
- Climatización 4
AA no enfría, olor humedad, ruido compresor, luneta...


Ejemplo de informe generado
Entrada del usuario: "el pedal del freno se hunde hasta el suelo"

INFORME DE DIAGNÓSTICO ======================= Sistema afectado: Frenos Síntoma
registrado: Pedal de freno con recorrido excesivo hasta el suelo ANÁLISIS
TÉCNICO: El síntoma descrito es consistente con una pérdida de presión
hidráulica en el circuito de frenos. El sistema de frenado opera mediante fluido
incompresible; cuando el pedal cede sin resistencia, indica que la presión no se
está manteniendo correctamente en algún punto del circuito. Posibles causas: 1.
Fuga de líquido de frenos — la más probable si el pedal mejora tras bombear 2.
Aire en el circuito de frenos — pedal esponjoso y recuperable 3. Bomba de freno
desgastada — fallo interno sin fuga visible Nivel de urgencia: CRÍTICA

Evaluación: Un fallo completo de frenos puede producirse en cualquier momento.
No conducir el vehículo bajo ninguna circunstancia. Pruebas recomendadas en
taller: - Inspección visual de manguitos, latiguillos y bomba de freno -
Medición de nivel y estado del líquido de frenos - Prueba de presión en cada
circuito (delantero / trasero) Acción inmediata: No arrancar el vehículo. Llamar
a grúa o asistencia en carretera. NOTA TÉCNICA: Prediagnóstico basado en
síntomas descritos. Confirmación definitiva requiere inspección física por
técnico cualificado.

Niveles de urgencia
- CRÍTICA No conducir el vehículo. Llamar grúa o asistencia inmediatamente.
- ALTA Llevar al taller hoy o mañana. Evitar viajes largos hasta la revisión.
- MEDIA Revisión en los próximos días. Vigilar si los síntomas empeoran.
- BAJA Incluir en el próximo mantenimiento programado del vehículo

Plan del proyecto — 5 semanas

Semana 1 Análisis, diseño y configuración
· Base de conocimiento inicial: 5 sistemas, 18 síntomas
· Diseño del flujo conversacional en 5 estados
· Prompts base del asistente y formato de diagnóstico
· Configuración de Ollama + llama3.2 como motor de IA local
· Primera interfaz gráfica con Tkinter

Semana 2 Núcleo IA y base ampliada
· Ampliación a 7 sistemas y 31 síntomas (+13 nuevos)
· Nuevos sistemas: suspensión y refrigeración
· Detección automática de urgencia y sistema en tiempo real
· Panel lateral con resumen del diagnóstico activo

Semana 3 Interfaz completa y lenguaje natural
· Comprensión de lenguaje natural libre sin palabras clave
· Expresiones coloquiales en cada sistema de la KB
· Nuevos sistemas: escape/catalizador y climatización
· KB ampliada a 9 sistemas y 45 síntomas
· Exportación de historial de sesión a archivo .txt

Semana 4 Pruebas y ajuste
· 12 escenarios de prueba con frases reales de clientes
· Informes técnicos mejorados con análisis, causas razonadas y pruebas recomendadas
· Refinamiento de prompts basado en resultados de prueba
· Tono profesional del asistente ajustado

Semana 5 Documentación y entrega
· Documentación técnica de todas las semanas (PDFs)
· README del proyecto completo
· Demo final del prototipo funcional
· Presentación de resultados

QUÉ HACE Y QUÉ NO HACE
✓ QUÉ HACE
· Diagnóstico orientativo por síntomas en lenguaje natural
· Preguntas de seguimiento para afinar el diagnóstico
· Informe técnico con causas razonadas y pruebas recomendadas
· Detección del nivel de urgencia con aviso visual
· Exportación del historial de la sesión
· Funciona 100% en local, sin internet ni coste

✗ QUÉ NO HACE
· Leer datos reales de un puerto OBD-II físico
· Calcular presupuestos de reparación ni precios de piezas
· Gestión del taller: citas, stock, facturación o CRM
· Funcionar como app móvil nativa (iOS / Android)
· Reemplazar el diagnóstico de un mecánico cualificado
