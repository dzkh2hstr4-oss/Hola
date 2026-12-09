# -*- coding: utf-8 -*-
"""NEXORA GROWTH KIT — contenido en español.
Todos los ejemplos son FICTICIOS (Café Aurora, Estudio Lumen, Clínica Arce, Taller Nodo)."""

LANG = "es"

SHEETS = {
    "start": "Inicio",
    "calendar": "01 Calendario",
    "ideas": "01 Ideas",
    "scripts": "01 Guiones",
    "posts": "01 Plantillas",
    "campaigns": "02 Campañas",
    "results": "02 Resultados",
    "leads": "03 Leads",
    "messages": "04 Mensajes",
    "icp": "05 Cliente ideal",
    "offer": "05 Oferta",
    "metrics": "06 Métricas",
    "dashboard": "06 Dashboard",
    "prompts": "Prompts",
    "lists": "Listas",
}

UI = {
    "title": "NEXORA GROWTH KIT",
    "slogan": "Work smarter. Grow faster.",
    "version": "Versión 1.0 · Español",
    "example_note": "Las filas en cursiva con fondo lila son EJEMPLOS FICTICIOS. Léelas para entender cómo rellenar la plantilla y bórralas cuando empieces.",
    "example_tag": "EJEMPLO",
    "demo_banner": "VERSIÓN DEMO GRATUITA · El Growth Kit completo incluye 14 hojas, 20 prompts y el manual.",
    "start_date": "Fecha de inicio del mes:",
    "open_sheet": "Abrir",
    "your_answer": "Tu respuesta",
    "example_col": "Ejemplo ficticio (Café Aurora)",
    "question": "Pregunta",
    "field": "Campo",
}

LISTS = {
    "lead_status": ["Nuevo", "Contactado", "Reunión", "Propuesta", "Ganado", "Perdido", "En pausa"],
    "won": "Ganado",
    "lost": "Perdido",
    "sources": ["Instagram", "TikTok", "Facebook", "LinkedIn", "Google Business", "Web", "Email", "WhatsApp", "Recomendación", "Evento", "Otro"],
    "channels": ["Instagram", "TikTok", "Facebook", "LinkedIn", "YouTube", "Google Business", "Blog/Web", "Newsletter", "WhatsApp", "En tienda"],
    "formats": ["Post imagen", "Carrusel", "Reel/Vídeo corto", "Historia", "Directo", "Artículo", "Email", "Post texto"],
    "pillars": ["Educar", "Detrás de cámaras", "Prueba social", "Oferta", "Comunidad"],
    "content_status": ["Idea", "Borrador", "Programado", "Publicado"],
    "priority": ["Alta", "Media", "Baja"],
    "campaign_status": ["Planificada", "Activa", "Pausada", "Terminada"],
    "list_titles": ["Estado del lead", "Fuente", "Canal", "Formato", "Pilar", "Estado contenido", "Prioridad", "Estado campaña"],
}

START = {
    "intro": "Tu sistema para planificar contenido, lanzar campañas, seguir oportunidades y medir resultados. Funciona en Excel, Google Sheets, LibreOffice y Numbers.",
    "how_title": "Cómo empezar (primer día, unos 60–90 minutos)",
    "how": [
        "1. Lee el manual (PDF incluido) o, como mínimo, esta hoja.",
        "2. Rellena «05 Cliente ideal» y «05 Oferta». Todo lo demás se apoya en ellas.",
        "3. Usa los prompts 01 y 02 para generar ideas y apúntalas en «01 Ideas».",
        "4. Planifica las próximas 4 semanas en «01 Calendario».",
        "5. Registra todos tus contactos actuales en «03 Leads» con una próxima acción y una fecha.",
        "6. Cada lunes, anota los números de la semana anterior en «06 Métricas» y revisa «06 Dashboard».",
    ],
    "index_title": "Índice de hojas",
    "index": [
        ("calendar", "Calendario de publicaciones de 30 días con canal, formato, pilar, gancho y CTA."),
        ("ideas", "Banco de ideas priorizadas para no empezar nunca desde cero."),
        ("scripts", "Guiones para vídeos cortos: gancho, desarrollo, cierre y recursos."),
        ("posts", "8 plantillas de publicaciones listas para adaptar."),
        ("campaigns", "Planificador de campañas: objetivo, público, oferta, canales, CTA y KPI."),
        ("results", "Registro de resultados por campaña y canal, con coste por consulta."),
        ("leads", "Registro de oportunidades: fuente, estado, próxima acción y seguimiento."),
        ("messages", "16 plantillas de respuestas, seguimientos, correos comerciales y FAQ."),
        ("icp", "Perfil del cliente ideal en 14 preguntas."),
        ("offer", "Propuesta de valor, diferenciación, diseño de oferta y mensajes comerciales."),
        ("metrics", "Registro semanal: publicaciones, visitas, consultas, oportunidades y clientes."),
        ("dashboard", "Indicadores calculados automáticamente y gráficos."),
        ("prompts", "20 prompts originales organizados por módulo, con ejemplo de uso."),
    ],
    "routine_title": "Rutina semanal de 30 minutos",
    "routine": [
        "Lunes (10 min): actualiza «06 Métricas» y revisa el Dashboard. Anota una decisión para la semana.",
        "Lunes (10 min): revisa «03 Leads» filtrando por fecha de seguimiento. Haz hoy los seguimientos vencidos.",
        "Miércoles (10 min): prepara o programa el contenido del resto de la semana desde «01 Calendario».",
    ],
    "legend_title": "Leyenda",
    "legend": [
        "Celdas blancas: para rellenar.",
        "Filas lila en cursiva: ejemplos ficticios (bórralas).",
        "Celdas grises: fórmulas automáticas, no las sobrescribas.",
        "Celdas con flecha desplegable: elige una opción de la lista.",
    ],
    "license": "Licencia: uso en tu propio negocio. No está permitido revender ni redistribuir este archivo. © NEXORA AI.",
    "ai_note": "Los prompts son ayudas: revisa siempre lo que genera la IA antes de publicarlo y no inventes datos, reseñas ni resultados.",
}

CALENDAR = {
    "headers": ["Fecha", "Canal", "Formato", "Pilar", "Tema / idea", "Gancho (1.ª frase)", "CTA", "Prompt usado", "Estado", "Enlace", "Notas"],
    "widths": [12, 16, 16, 16, 38, 38, 26, 12, 13, 22, 24],
    "examples": [
        ["Instagram", "Carrusel", "Educar", "3 errores al elegir café de especialidad", "¿Tu café sabe amargo? Puede que no sea culpa del café.", "Guarda este post", "P02", "Publicado", "", ""],
        ["TikTok", "Reel/Vídeo corto", "Detrás de cámaras", "Cómo preparamos el cold brew (12 horas en 30 s)", "Esto tarda 12 horas. Te lo enseño en 30 segundos.", "Síguenos para la parte 2", "P03", "Programado", "", ""],
        ["Google Business", "Post imagen", "Comunidad", "Nuevo horario de sábados", "Desde este sábado abrimos a las 8:00.", "Ver cómo llegar", "", "Borrador", "", ""],
        ["Instagram", "Historia", "Prueba social", "Compartir una mención real de un cliente (con permiso)", "Esto nos ha alegrado el día.", "Responde con tu café favorito", "", "Idea", "", "Pedir permiso antes"],
        ["Newsletter", "Email", "Oferta", "Bono de 5 cafés para teletrabajadores", "Tu oficina de mañana tiene enchufes y buen café.", "Reserva tu mesa", "P13", "Idea", "", ""],
    ],
}

IDEAS = {
    "headers": ["Idea", "Pilar", "Formato", "Canal", "Prioridad", "Estado", "Notas"],
    "widths": [48, 18, 18, 18, 12, 13, 30],
    "examples": [
        ["Qué significa «tueste claro» en 20 segundos", "Educar", "Reel/Vídeo corto", "TikTok", "Alta", "Idea", ""],
        ["Un día en la barra: de 7:30 a 10:00", "Detrás de cámaras", "Historia", "Instagram", "Media", "Idea", ""],
        ["Mito o realidad: ¿el espresso tiene más cafeína?", "Educar", "Carrusel", "Instagram", "Alta", "Borrador", "Verificar dato antes de publicar"],
        ["Presentamos a nuestra proveedora de leche local", "Comunidad", "Post imagen", "Instagram", "Media", "Idea", ""],
        ["Guía: cómo trabajar 3 horas en una cafetería sin incomodar", "Educar", "Artículo", "Blog/Web", "Baja", "Idea", ""],
        ["Encuesta: ¿qué tostada de temporada probamos?", "Comunidad", "Historia", "Instagram", "Media", "Idea", ""],
    ],
}

SCRIPTS = {
    "headers": ["Título", "Duración", "Gancho (0–3 s)", "Desarrollo (3–25 s)", "Cierre y CTA", "Texto en pantalla", "Planos / recursos", "Estado"],
    "widths": [28, 10, 34, 50, 30, 28, 30, 13],
    "examples": [
        ["Cold brew en 30 s", "30 s", "Esto tarda 12 horas. Te lo enseño en 30 segundos.", "Plano de molienda gruesa → agua fría → reloj acelerado → filtrado → vaso con hielo. Voz: por qué el frío extrae menos amargor.", "¿Lo probarías? Te esperamos este sábado.", "12 h · agua fría · menos amargor", "Plano cenital, timelapse con el móvil, sonido ambiente", "Programado"],
        ["3 errores con el café en casa", "45 s", "Si haces esto, tu café en casa nunca sabrá como el de la cafetería.", "Error 1: moler con demasiada antelación. Error 2: agua hirviendo. Error 3: medir a ojo. Mostrar la solución de cada uno en 10 s.", "Guarda el vídeo y cuéntame cuál cometías.", "Error 1 / 2 / 3", "Primer plano de manos, báscula, termómetro", "Idea"],
        ["Estructura base (plantilla)", "15–60 s", "Problema o pregunta que tu cliente ideal reconoce.", "Explica 1 idea, muestra 1 proceso o resuelve 1 duda. Un plano nuevo cada 2–3 s.", "Una sola acción clara: guardar, comentar, reservar, escribir.", "Frase clave de 3–6 palabras", "Qué necesitas grabar", "Idea"],
    ],
}

POSTS = {
    "headers": ["Plantilla", "Para qué sirve", "Estructura", "Texto base (rellena los [corchetes])", "Mejor canal"],
    "widths": [24, 30, 34, 70, 18],
    "rows": [
        ["Error común", "Educar y demostrar experiencia", "Gancho → error → por qué pasa → solución → CTA", "La mayoría de [tipo de cliente] comete este error con [tema]: [error].\nPasa porque [causa].\nLo que funciona mejor: [solución en 1–3 pasos].\n¿Te ha pasado? Cuéntamelo en comentarios.", "Instagram / LinkedIn"],
        ["Mini guía en 3 pasos", "Aportar valor práctico", "Promesa → paso 1 → paso 2 → paso 3 → CTA", "Cómo [resultado concreto] en 3 pasos:\n1. [paso]\n2. [paso]\n3. [paso]\nGuárdalo para cuando lo necesites.", "Carrusel Instagram"],
        ["Pregunta frecuente", "Resolver objeciones antes de que aparezcan", "Pregunta real → respuesta clara → matiz → CTA", "Nos preguntáis mucho: «[pregunta real]».\nLa respuesta corta: [respuesta].\nDepende de [matiz].\nSi tienes otra duda, escríbenos por [canal].", "Instagram / Google Business"],
        ["Detrás de cámaras", "Generar confianza mostrando el proceso", "Contexto → proceso → detalle humano → CTA", "Así preparamos [producto/servicio] antes de que llegue a ti: [proceso].\nLo que casi nadie ve: [detalle].\n¿Quieres ver más de esto?", "Historias / TikTok"],
        ["Mito vs. realidad", "Corregir creencias que frenan la compra", "Mito → realidad → prueba o explicación → CTA", "Mito: [creencia común].\nRealidad: [explicación].\nPor eso nosotros [cómo trabajas].\n¿Lo sabías?", "Carrusel / Reel"],
        ["Presentación de oferta", "Vender sin presión", "Para quién → qué incluye → precio → cómo conseguirlo", "Si eres [cliente ideal] y quieres [resultado], hemos creado [oferta].\nIncluye: [elementos].\nPrecio: [precio].\nDisponible hasta [fecha real, si existe]. Reserva en [enlace/canal].", "Instagram / Email"],
        ["Historia de cliente (con permiso)", "Prueba social real", "Situación → qué hicimos → resultado real → CTA", "[Nombre, con su permiso] llegó porque [situación].\nHicimos [solución].\nResultado: [resultado real, sin exagerar].\n¿Te identificas? Escríbenos.", "Instagram / LinkedIn"],
        ["Pregunta a la comunidad", "Conversación e investigación", "Pregunta → opciones → por qué preguntas", "Estamos pensando en [novedad]. ¿Qué preferís?\nA) [opción]\nB) [opción]\nOs leemos: la decisión es vuestra.", "Historias / Facebook"],
    ],
}

CAMPAIGNS = {
    "headers": ["Campaña", "Objetivo (medible)", "Público objetivo", "Oferta", "Mensaje clave", "Canales", "Llamada a la acción", "Inicio", "Fin", "Presupuesto (€)", "Responsable", "Estado", "KPI principal", "Meta KPI"],
    "widths": [24, 34, 30, 30, 34, 26, 24, 12, 12, 13, 14, 13, 20, 10],
    "examples": [
        ["Desayunos de otoño", "Conseguir 40 reservas de desayuno entre semana en 4 semanas", "Teletrabajadores del barrio, 25–45 años", "Café + tostada de temporada a precio cerrado", "Tu oficina de mañana: buen café, enchufes y silencio", "Instagram, Google Business, cartel en tienda", "Reserva tu mesa por WhatsApp", "2026-10-01", "2026-10-28", 30, "Ana", "Terminada", "Reservas", 40],
        ["Bono 5 cafés", "Vender 25 bonos en un mes", "Clientes habituales", "5 cafés por el precio de 4", "Ahorra en tu café de cada día", "En tienda, newsletter", "Pide tu bono en barra", "2026-11-01", "2026-11-30", 0, "Ana", "Activa", "Bonos vendidos", 25],
    ],
}

RESULTS = {
    "headers": ["Campaña", "Fecha / semana", "Canal", "Alcance / impresiones", "Clics / visitas", "Consultas", "Ventas", "Ingresos (€)", "Coste (€)", "Coste por consulta (€)", "Aprendizaje"],
    "widths": [24, 14, 18, 14, 14, 12, 10, 13, 11, 14, 44],
    "examples": [
        ["Desayunos de otoño", "2026-10-07", "Instagram", 1450, 96, 9, 6, 51, 0, "", "Los carruseles con precio claro generan más mensajes."],
        ["Desayunos de otoño", "2026-10-07", "Google Business", 620, 41, 5, 4, 34, 0, "", "Las fotos de la tostada funcionan mejor que las del local."],
        ["Desayunos de otoño", "2026-10-14", "Cartel en tienda", "", "", 7, 7, 60, 30, "", "Coste = impresión de carteles."],
    ],
}

LEADS = {
    "headers": ["ID", "Fecha alta", "Nombre", "Empresa", "Email / teléfono", "Fuente", "Interés / servicio", "Valor estimado (€)", "Estado", "Próxima acción", "Fecha seguimiento", "Días hasta seguimiento", "Notas"],
    "widths": [7, 12, 18, 20, 24, 16, 26, 12, 13, 30, 13, 12, 34],
    "examples": [
        ["L001", "2026-01-08", "Marta G.", "", "marta@ejemplo.com", "Instagram", "Menú para evento de 20 personas", 380, "Nuevo", "Enviar menú de eventos", "2026-01-12", "", "Preguntó por opciones veganas"],
        ["L002", "2026-01-05", "Luis P.", "Coworking Norte", "+34 600 000 000", "Web", "Café para reuniones semanales", 220, "Propuesta", "Llamar para confirmar", "2026-01-14", "", "Decide su socia"],
        ["L003", "2026-01-09", "Javier R.", "", "javier@ejemplo.com", "Recomendación", "Catering desayuno de empresa", 540, "Contactado", "Enviar presupuesto", "2026-01-15", "", "Viene recomendado por L002"],
        ["L004", "2025-12-15", "Elena M.", "Estudio Pixel", "elena@ejemplo.com", "Google Business", "Bonos para su equipo", 160, "Ganado", "Pedir valoración en Google", "2026-01-20", "", ""],
        ["L005", "2025-12-20", "Raúl T.", "", "raul@ejemplo.com", "TikTok", "Curso de barista", 90, "En pausa", "Escribir cuando haya fechas", "2026-02-01", "", "Interesado para primavera"],
    ],
}

MESSAGES = {
    "headers": ["Categoría", "Situación", "Canal", "Asunto (si es email)", "Mensaje (personaliza los [corchetes])"],
    "widths": [20, 34, 14, 34, 90],
    "rows": [
        ["Respuesta a cliente", "Primera consulta por precio", "WhatsApp / DM", "", "¡Hola, [nombre]! Gracias por escribirnos. [Servicio] cuesta [precio] e incluye [qué incluye]. Para recomendarte la mejor opción, ¿me cuentas [pregunta clave]?"],
        ["Respuesta a cliente", "Cliente pide algo que no ofreces", "Email / DM", "", "Hola, [nombre]. Gracias por pensar en nosotros. Ahora mismo no ofrecemos [petición], pero sí [alternativa cercana]. Si no encaja, te recomiendo [recurso o profesional]. ¡Gracias de nuevo!"],
        ["Respuesta a cliente", "Reseña o comentario negativo", "Google / redes", "", "Hola, [nombre]. Gracias por contarnos tu experiencia y sentimos que [problema concreto]. No es lo que queremos ofrecer. ¿Podrías escribirnos a [email] para entender qué pasó y buscar una solución?"],
        ["Respuesta a cliente", "Agradecer una compra", "Email / WhatsApp", "Gracias por confiar en [negocio]", "Hola, [nombre]: gracias por tu compra de [producto/servicio]. Si tienes cualquier duda sobre [uso/siguiente paso], responde a este mensaje. Nos encantará saber qué tal te va."],
        ["Seguimiento", "Sin respuesta tras enviar presupuesto (3 días)", "Email", "Tu presupuesto para [proyecto]", "Hola, [nombre]: te escribo para saber si pudiste revisar el presupuesto que te envié el [día]. Si quieres, podemos ajustar [variable]. ¿Te viene bien comentarlo en una llamada breve esta semana?"],
        ["Seguimiento", "Segundo seguimiento (7 días)", "Email", "¿Seguimos con [proyecto]?", "Hola, [nombre]: no quiero llenarte la bandeja, así que este es mi último mensaje sobre [proyecto]. Si ahora no es buen momento, no pasa nada: dime y lo retomamos cuando te encaje."],
        ["Seguimiento", "Tras una reunión", "Email", "Resumen de nuestra conversación", "Hola, [nombre]: gracias por tu tiempo hoy. Resumen: 1) [necesidad], 2) [propuesta], 3) [siguiente paso] antes del [fecha]. ¿Me confirmas que lo he entendido bien?"],
        ["Seguimiento", "Cliente que hace tiempo que no compra", "Email / WhatsApp", "Hace tiempo que no nos vemos", "Hola, [nombre]: hace un tiempo que no sabemos de ti y queríamos contarte que [novedad real]. Si te apetece, [invitación concreta]. ¡Un saludo!"],
        ["Correo comercial", "Presentación a un posible cliente (en frío, B2B)", "Email", "[Beneficio concreto] para [empresa]", "Hola, [nombre]: vi que [observación real sobre su empresa]. En [negocio] ayudamos a [tipo de cliente] a [resultado] mediante [cómo]. ¿Te interesaría una conversación de 15 minutos para ver si encaja? Si no es el momento, no hay problema."],
        ["Correo comercial", "Lanzamiento de una oferta a tu lista", "Email", "Novedad: [oferta]", "Hola, [nombre]: hemos preparado [oferta] para [tipo de cliente] que quiere [resultado]. Incluye [elementos] por [precio]. Puedes reservar en [enlace]. Si tienes dudas, responde a este correo."],
        ["Correo comercial", "Pedir una reseña a un cliente satisfecho", "Email / WhatsApp", "¿Nos ayudas con 1 minuto?", "Hola, [nombre]: nos alegra que [resultado o experiencia]. Si te parece bien, ¿podrías dejarnos tu opinión sincera en [enlace]? Nos ayuda mucho a que otras personas nos encuentren. ¡Gracias!"],
        ["Correo comercial", "Pedir una recomendación", "Email / WhatsApp", "¿Conoces a alguien?", "Hola, [nombre]: gracias por confiar en nosotros. Si conoces a alguien que necesite [servicio], estaremos encantados de ayudarle igual que a ti. Puede escribirnos a [contacto]."],
        ["Respuesta FAQ", "¿Cuánto tarda?", "Cualquiera", "", "Normalmente [plazo] desde [momento]. Si lo necesitas antes, dínoslo y te confirmamos si es posible."],
        ["Respuesta FAQ", "¿Hacéis descuentos?", "Cualquiera", "", "Nuestros precios son los mismos para todos para ser justos con cada cliente. Lo que sí tenemos es [opción: bono, pack, temporada] que puede encajarte."],
        ["Respuesta FAQ", "¿Cómo puedo pagar?", "Cualquiera", "", "Puedes pagar con [métodos]. Te enviamos factura o recibo por [canal]."],
        ["Respuesta FAQ", "¿Y si no me convence?", "Cualquiera", "", "Nuestra política es [política real de cambios/devoluciones]. Queremos que compres con tranquilidad: cuéntanos qué te preocupa y lo vemos."],
    ],
}

ICP = [
    ("¿Quién es? (profesión, edad aproximada, situación)", "Profesional de 25–45 años que teletrabaja cerca del local"),
    ("¿Dónde está? (zona, online/offline)", "Barrio centro, a menos de 10 minutos a pie"),
    ("¿Qué quiere conseguir?", "Un sitio agradable para trabajar unas horas por la mañana"),
    ("¿Qué problema o frustración tiene hoy?", "En casa se distrae; las cafeterías grandes son ruidosas"),
    ("¿Qué ha probado ya y por qué no le ha funcionado?", "Coworking: caro para usarlo solo 2 mañanas a la semana"),
    ("¿Qué le frena para comprarte?", "No sabe si está bien quedarse varias horas"),
    ("¿Qué criterios usa para decidir?", "Wifi estable, enchufes, buen café, ambiente tranquilo"),
    ("¿Dónde busca información? (redes, Google, recomendaciones)", "Google Maps e Instagram"),
    ("¿Qué palabras usa para describir su problema?", "«Necesito un sitio para concentrarme»"),
    ("¿Cuánto puede o suele gastar?", "5–9 € por mañana"),
    ("¿Cada cuánto compra?", "2–3 veces por semana"),
    ("¿Quién más influye en la decisión?", "Nadie: decide solo/a"),
    ("¿Qué le haría recomendarte?", "Sentirse bienvenido/a y tener siempre sitio"),
    ("Resumen en una frase", "Teletrabajador/a del barrio que busca una «oficina de mañana» tranquila y con buen café"),
]

OFFER = [
    ("PROPUESTA DE VALOR", None),
    ("Ayudamos a… (cliente ideal)", "teletrabajadores del barrio"),
    ("…a conseguir… (resultado)", "mañanas productivas fuera de casa"),
    ("…sin… (problema que evitas)", "pagar un coworking ni pelear por un enchufe"),
    ("…gracias a… (cómo lo haces)", "zona de trabajo señalizada, wifi estable y café de especialidad"),
    ("Frase final de propuesta de valor", "Tu oficina de mañana: café de especialidad, enchufes y silencio, a 10 minutos de casa."),
    ("DIFERENCIACIÓN", None),
    ("Alternativas que tiene tu cliente", "Trabajar en casa, coworking, cafeterías de cadena"),
    ("Qué haces tú mejor o distinto", "Zona tranquila reservada y personal que te conoce por tu nombre"),
    ("Pruebas reales que lo respaldan", "Zona de 12 puestos con enchufe (dato verificable)"),
    ("Lo que NO eres (para quién no es)", "No somos un sitio para reuniones con llamadas en voz alta"),
    ("DISEÑO DE OFERTA", None),
    ("Nombre de la oferta", "Bono Mañanas Productivas"),
    ("Qué incluye", "5 cafés + puesto en zona tranquila"),
    ("Precio", "18 €"),
    ("Extra o bonus (opcional y real)", "Agua y recarga de café filtro sin coste"),
    ("Garantía o política (real)", "Si no te convence tras el primer uso, te devolvemos la parte no usada"),
    ("Límite real (si existe)", "12 puestos: se recomienda reservar"),
    ("Llamada a la acción", "Reserva tu puesto por WhatsApp"),
    ("MENSAJES COMERCIALES", None),
    ("Frase corta (bio / cabecera)", "Café de especialidad y tu oficina de mañana en el centro."),
    ("Presentación en 30 segundos", "Somos Café Aurora, una cafetería de especialidad con una zona tranquila para teletrabajar. Si trabajas desde casa y necesitas concentrarte, aquí tienes enchufe, wifi y buen café por menos de lo que cuesta un coworking."),
    ("Mensaje para redes", "¿Teletrabajas y en casa no te concentras? Ven a nuestra zona tranquila: 12 puestos con enchufe y café de especialidad. Reserva por WhatsApp."),
    ("Mensaje para email", "Asunto: Tu oficina de mañana, a 10 minutos. Hola, [nombre]: hemos creado el Bono Mañanas Productivas…"),
]

METRICS = {
    "headers": ["Semana (lunes)", "Publicaciones", "Alcance", "Visitas (perfil/web)", "Consultas", "Oportunidades nuevas", "Clientes nuevos", "Ingresos (€)", "Tasa consulta→cliente", "Decisión de la semana"],
    "widths": [14, 13, 12, 14, 12, 14, 13, 13, 14, 44],
    "examples": [
        ["2026-01-05", 3, 1900, 180, 3, 2, 1, 120, "", "Repetir carrusel de errores comunes"],
        ["2026-01-12", 3, 2300, 210, 5, 3, 1, 95, "", "Probar un vídeo detrás de cámaras"],
        ["2026-01-19", 2, 1750, 190, 4, 2, 0, 0, "", "Responder consultas en menos de 2 h"],
        ["2026-01-26", 4, 2600, 260, 6, 4, 2, 310, "", "Mantener frecuencia de 3–4 posts"],
    ],
}

DASHBOARD = {
    "title": "Growth Dashboard",
    "subtitle": "Se calcula automáticamente con «06 Métricas», «03 Leads», «02 Campañas» y «02 Resultados».",
    "kpis": [
        ("Publicaciones", "posts"),
        ("Alcance", "reach"),
        ("Visitas", "visits"),
        ("Consultas", "enquiries"),
        ("Oportunidades (leads)", "leads"),
        ("Clientes nuevos", "clients"),
        ("Ingresos (€)", "revenue"),
        ("Tasa consulta → cliente", "conv"),
        ("Seguimientos vencidos", "overdue"),
        ("Valor en propuestas (€)", "pipeline"),
        ("Campañas activas", "active"),
        ("Coste por consulta (€)", "cpe"),
    ],
    "by_status": "Leads por estado",
    "by_source": "Leads por fuente",
    "chart_enquiries": "Consultas y clientes nuevos por semana",
    "status": "Estado",
    "source": "Fuente",
    "count": "N.º",
    "how_title": "Cómo leer el dashboard",
    "how": [
        "Mira la tendencia de 4 semanas, no un día aislado.",
        "Si hay muchas visitas y pocas consultas: revisa tu oferta y tu llamada a la acción.",
        "Si hay consultas pero pocos clientes: revisa tus seguimientos (módulo 04).",
        "Si hay seguimientos vencidos: resuélvelos antes de crear más contenido.",
    ],
}

# 20 prompts originales. Las variables van entre [corchetes].
PROMPTS = [
    # 01 AI CONTENT STUDIO
    {"id": "P01", "module": "01 AI Content Studio", "title": "Pilares de contenido",
     "when": "Al empezar, para decidir de qué hablar.",
     "prompt": "Actúa como estratega de contenido para pequeñas empresas. Mi negocio: [tipo de negocio] en [ciudad/mercado]. Mi cliente ideal: [resumen de la hoja Cliente ideal]. Mi oferta principal: [oferta]. Propón 5 pilares de contenido. Para cada uno: nombre, objetivo (educar, generar confianza, vender, comunidad), 3 temas concretos y el formato más adecuado. No inventes datos, cifras ni testimonios.",
     "example": "[tipo de negocio] = cafetería de especialidad · [ciudad] = Valencia · [oferta] = Bono Mañanas Productivas"},
    {"id": "P02", "module": "01 AI Content Studio", "title": "30 ideas de publicaciones",
     "when": "Cada mes, para llenar el banco de ideas.",
     "prompt": "Con estos pilares de contenido: [pilares], genera 30 ideas de publicaciones para [canal principal] dirigidas a [cliente ideal]. Reparte: 12 educativas, 8 de detrás de cámaras, 5 de comunidad, 3 de prueba social (solo basadas en hechos reales que yo te daré) y 2 de oferta. Devuélvelas en una tabla con: idea, pilar, formato, gancho de la primera frase y llamada a la acción.",
     "example": "[canal principal] = Instagram · [cliente ideal] = teletrabajadores del barrio"},
    {"id": "P03", "module": "01 AI Content Studio", "title": "Guion de vídeo corto",
     "when": "Antes de grabar un Reel, TikTok o Short.",
     "prompt": "Escribe un guion de vídeo vertical de [duración] segundos sobre [tema] para [cliente ideal]. Estructura: gancho en los 3 primeros segundos, desarrollo con una sola idea, cierre con esta llamada a la acción: [CTA]. Incluye, por segundos: lo que se dice, lo que se ve (plano) y el texto en pantalla. Tono: [tono]. Lenguaje sencillo, sin exageraciones.",
     "example": "[duración] = 30 · [tema] = cómo preparamos el cold brew · [tono] = cercano y curioso"},
    {"id": "P04", "module": "01 AI Content Studio", "title": "Reutilizar un contenido en 5 formatos",
     "when": "Cuando un contenido ha funcionado bien.",
     "prompt": "Este es un contenido que ha funcionado: [pega el texto o describe el vídeo]. Adáptalo a 5 formatos: 1) carrusel de 6 diapositivas, 2) guion de vídeo de 30 s, 3) historia con encuesta, 4) post para [segundo canal], 5) párrafo para newsletter. Mantén la idea central y adapta el tono a cada formato.",
     "example": "[segundo canal] = Google Business"},
    {"id": "P05", "module": "01 AI Content Studio", "title": "Texto de publicación con plantilla",
     "when": "Para escribir el texto final de un post.",
     "prompt": "Escribe el texto de una publicación para [canal] usando la plantilla «[nombre de la plantilla de la hoja 01 Plantillas]». Tema: [tema]. Cliente ideal: [cliente ideal]. Datos reales que puedes usar: [datos]. Máximo [n] palabras. Dame 3 versiones del gancho para elegir. No uses urgencia artificial ni promesas de resultados.",
     "example": "[plantilla] = Mito vs. realidad · [n] = 120"},
    # 02 CAMPAIGN BUILDER
    {"id": "P06", "module": "02 Campaign Builder", "title": "Plan de campaña completo",
     "when": "Antes de lanzar una promoción o un producto.",
     "prompt": "Actúa como responsable de marketing de una pequeña empresa con presupuesto limitado ([presupuesto] €). Diseña una campaña de [duración] para conseguir este objetivo: [objetivo medible]. Cliente ideal: [cliente ideal]. Oferta: [oferta]. Incluye: mensaje clave, 3 canales priorizados (justifica por qué), calendario semanal de acciones, llamada a la acción, KPI principal y cómo medirlo con una hoja de cálculo.",
     "example": "[presupuesto] = 30 · [duración] = 4 semanas · [objetivo] = 40 reservas de desayuno"},
    {"id": "P07", "module": "02 Campaign Builder", "title": "Convertir una meta en objetivo medible",
     "when": "Cuando tu objetivo es vago («vender más»).",
     "prompt": "Mi meta es: [meta vaga]. Mi situación actual: [datos actuales reales]. Conviértela en 3 opciones de objetivo SMART (específico, medible, alcanzable, relevante y con fecha) para los próximos [plazo]. Para cada opción, indica qué tendría que registrar cada semana para saber si voy bien.",
     "example": "[meta vaga] = tener más clientes entre semana · [datos actuales] = unas 15 consultas al mes"},
    {"id": "P08", "module": "02 Campaign Builder", "title": "Análisis de resultados de campaña",
     "when": "Al terminar una campaña.",
     "prompt": "Estos son los resultados de mi campaña «[nombre]» (copiados de la hoja 02 Resultados): [pega la tabla]. Objetivo inicial: [objetivo]. Analiza: qué canal ha funcionado mejor y por qué podría ser, qué no ha funcionado, 3 aprendizajes y 3 cambios concretos para la próxima campaña. Si los datos son insuficientes para concluir algo, dilo.",
     "example": "[nombre] = Desayunos de otoño"},
    # 03 LEAD TRACKER
    {"id": "P09", "module": "03 Lead Tracker", "title": "Priorizar oportunidades",
     "when": "Cada lunes, al revisar los leads.",
     "prompt": "Estos son mis leads abiertos (columnas: nombre, fuente, interés, valor estimado, estado, días desde el último contacto, notas): [pega la tabla, sin datos sensibles]. Ordénalos por prioridad para esta semana y explica el criterio. Para los 5 primeros, sugiere la próxima acción concreta y un mensaje breve para enviarles.",
     "example": "Antes de pegar, sustituye emails y teléfonos por iniciales."},
    {"id": "P10", "module": "03 Lead Tracker", "title": "Preguntas de cualificación",
     "when": "Antes de una llamada con un posible cliente.",
     "prompt": "Voy a hablar con un posible cliente interesado en [servicio]. Lo que sé: [contexto]. Prepara 8 preguntas abiertas para entender su necesidad, su plazo, su presupuesto y quién decide, en un tono natural y respetuoso. Añade 2 señales de que no es un buen cliente para mí.",
     "example": "[servicio] = catering de desayuno para empresa · [contexto] = equipo de 25 personas"},
    {"id": "P11", "module": "03 Lead Tracker", "title": "Recuperar oportunidades frías",
     "when": "Con leads sin respuesta desde hace más de 30 días.",
     "prompt": "Tengo [n] contactos que mostraron interés en [servicio] pero no respondieron hace más de 30 días. Escribe 3 mensajes distintos para retomar el contacto sin presionar: uno que aporte algo útil, uno con una novedad real ([novedad]) y uno que pregunte directamente si sigue siendo relevante. Máximo 60 palabras cada uno.",
     "example": "[novedad] = nuevo menú de temporada"},
    # 04 CLIENT COMMUNICATION
    {"id": "P12", "module": "04 Client Communication", "title": "Respuesta a un mensaje difícil",
     "when": "Quejas, reseñas negativas o malentendidos.",
     "prompt": "He recibido este mensaje de un cliente: «[mensaje]». Contexto real: [qué pasó]. Redacta una respuesta profesional, empática y breve que reconozca el problema sin culpar a nadie, ofrezca una solución concreta ([solución posible]) y proponga seguir por un canal privado. Dame una versión para respuesta pública y otra privada.",
     "example": "[mensaje] = reseña de 2 estrellas por espera larga un sábado"},
    {"id": "P13", "module": "04 Client Communication", "title": "Correo de presentación de oferta",
     "when": "Para anunciar una oferta a tus clientes o a tu lista.",
     "prompt": "Escribe un correo para [tipo de destinatario] presentando [oferta]. Incluye: asunto (3 opciones), saludo personalizado con [nombre], el problema que resuelve, qué incluye, precio, cómo conseguirla y una posdata útil. Sin urgencia falsa ni promesas exageradas. Máximo 180 palabras.",
     "example": "[tipo de destinatario] = clientes habituales · [oferta] = Bono Mañanas Productivas, 18 €"},
    {"id": "P14", "module": "04 Client Communication", "title": "Respuestas para preguntas frecuentes",
     "when": "Para crear tu banco de respuestas rápidas.",
     "prompt": "Estas son las 10 preguntas que más me hacen mis clientes: [lista]. Información real de mi negocio: [precios, plazos, políticas]. Redacta una respuesta breve (máx. 50 palabras) y amable para cada una, lista para copiar en WhatsApp o email. Si falta información para responder alguna, indícalo en lugar de inventarla.",
     "example": "[lista] = horario, reservas, opciones sin gluten, wifi, aparcamiento…"},
    {"id": "P15", "module": "04 Client Communication", "title": "Secuencia de seguimiento tras presupuesto",
     "when": "Después de enviar un presupuesto.",
     "prompt": "Envié un presupuesto de [importe] € para [servicio] a [tipo de cliente] el [fecha]. Escribe una secuencia de 3 seguimientos (día 3, día 7 y día 14) por [canal]. Cada uno debe aportar algo distinto (una duda resuelta, un ejemplo, una opción alternativa) y el último debe cerrar con amabilidad. Máximo 80 palabras cada uno.",
     "example": "[importe] = 540 · [servicio] = catering de desayuno · [canal] = email"},
    # 05 CUSTOMER & OFFER BUILDER
    {"id": "P16", "module": "05 Customer & Offer Builder", "title": "Perfil del cliente ideal",
     "when": "Al empezar, o si sientes que hablas «para todo el mundo».",
     "prompt": "Ayúdame a definir mi cliente ideal. Mi negocio: [descripción]. Mis 3 mejores clientes actuales tienen en común: [rasgos reales]. Hazme una por una las 14 preguntas de este perfil y espera mi respuesta antes de pasar a la siguiente: quién es, dónde está, qué quiere, qué problema tiene, qué ha probado, qué le frena, cómo decide, dónde se informa, qué palabras usa, cuánto gasta, frecuencia, quién influye, qué le haría recomendarme y resumen en una frase.",
     "example": "Prompt conversacional: responde a cada pregunta y al final pide el resumen."},
    {"id": "P17", "module": "05 Customer & Offer Builder", "title": "Propuesta de valor y diferenciación",
     "when": "Tras completar el perfil de cliente ideal.",
     "prompt": "Con este perfil de cliente ideal: [pega el perfil] y estas alternativas que tiene hoy: [competencia o alternativas], escribe 5 propuestas de valor de una frase con la fórmula «Ayudamos a [cliente] a [resultado] sin [problema] gracias a [cómo]». Después, enumera 3 diferencias reales y verificables que debería comunicar. No atribuyas cualidades que yo no haya confirmado.",
     "example": "[alternativas] = trabajar en casa, coworking, cafeterías de cadena"},
    {"id": "P18", "module": "05 Customer & Offer Builder", "title": "Diseño de una oferta",
     "when": "Para crear un pack, bono o servicio nuevo.",
     "prompt": "Quiero crear una oferta para [cliente ideal] que quiere [resultado]. Mis recursos: [qué puedo ofrecer], mi precio orientativo: [rango] €. Propón 3 ofertas distintas (básica, recomendada y completa) con: nombre, qué incluye, precio sugerido y por qué, extra opcional, política de garantía razonable y llamada a la acción. Señala los riesgos de cada una para mi negocio.",
     "example": "[rango] = 15–25 · [recursos] = café, zona tranquila, wifi"},
    # 06 GROWTH DASHBOARD
    {"id": "P19", "module": "06 Growth Dashboard", "title": "Revisión semanal de métricas",
     "when": "Cada lunes, con la hoja 06 Métricas actualizada.",
     "prompt": "Estas son mis métricas de las últimas 4 semanas: [pega la tabla de 06 Métricas]. Analízalas como un consultor prudente: 1) qué ha mejorado o empeorado, 2) dónde se pierden más oportunidades del recorrido publicación→visita→consulta→cliente, 3) una sola prioridad para esta semana y 4) qué dato me falta para decidir mejor. No saques conclusiones fuertes con pocos datos.",
     "example": "Pega las 4 últimas filas con sus encabezados."},
    {"id": "P20", "module": "06 Growth Dashboard", "title": "Informe mensual en lenguaje sencillo",
     "when": "A final de mes, para ti o tu socio/a.",
     "prompt": "Con estos datos del mes de [mes]: métricas [tabla], leads por estado [tabla] y campañas [resumen], redacta un informe de una página en lenguaje sencillo con: resumen en 3 frases, lo que ha funcionado, lo que no, 3 decisiones para el mes siguiente y una tabla con los objetivos del próximo mes. Usa solo los datos proporcionados.",
     "example": "[mes] = enero"},
]

DEMO_PROMPT_IDS = ["P02", "P03", "P09"]
