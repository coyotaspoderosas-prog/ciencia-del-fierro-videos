# Lote 3 (semana del 19 al 25 de diciembre de 2026). Enfoque pedido: FLEXIBILIDAD Y AGILIDAD. *texto* = resaltado en lima.
# Tipos de video: mitos · cifra impactante · ¿cuál gana? · rutina con demos · explicativo · top 5 · rutina con demos
# Datos de la semana pasada: el mejor video (proteína 100 g, 347 vistas) abrió con el narrador y una pregunta con
# un número concreto; la retención media fue ~3.5 s, así que todos abren con una pregunta-reto en la primera frase.
# Cada video: 1-3 escenas host. Cifras verificadas contra abstract/artículo.

def HOST(pose, title, body="", kicker=None, expr="smile", say=None):
    d = {"type": "host", "pose": pose, "expr": expr, "title": title, "body": body}
    if kicker: d["kicker"] = kicker
    if say: d["say"] = say
    return d

CTA_SIGUE = HOST("flex", "Sígueme para más *ciencia del fierro*",
                 "Y comenta qué mito quieres que pongamos a prueba.", expr="wow")

R_WARNEKE_AGUDO = "Warneke K, Lohmann LH. Revisiting the stretch-induced force deficit: a systematic review with multilevel meta-analysis of acute effects. J Sport Health Sci. 2024;13(6):805-819. doi:10.1016/j.jshs.2024.05.002"
R_KONRAD = "Konrad A, Alizadeh S, Daneshjoo A, et al. Chronic effects of stretching on range of motion with consideration of potential moderating variables: a systematic review with meta-analysis. J Sport Health Sci. 2024;13(2):186-194. doi:10.1016/j.jshs.2023.06.002"
R_BEHM16 = "Behm DG, Blazevich AJ, Kay AD, McHugh M. Acute effects of muscle stretching on physical performance, range of motion, and injury incidence in healthy active individuals: a systematic review. Appl Physiol Nutr Metab. 2016;41(1):1-11. doi:10.1139/apnm-2015-0235"
R_KONS = "Kons RL, Orssatto LBR, Ache-Dias J, et al. Effects of plyometric training on physical performance: an umbrella review. Sports Med Open. 2023;9:4. doi:10.1186/s40798-022-00550-8"
R_ZHAO = "Zhao Z, Liu Y, Xu K. Optimizing agility training in team sport players: the role of perception-action coupling. A systematic review with multi-level meta-analysis. J Sports Sci Med. 2026;25:84-111. doi:10.52082/jssm.2026.84"

VIDEOS = [
 # ------------------------------------------------------------------ SÁB 19 · MITOS VS REALIDAD
 {
  "slug": "22_mitos_estirar",
  "scenes": [
   HOST("wave", "¿Estirar antes de entrenar te hace *más débil*?",
        "Ese y otros cuatro mitos de flexibilidad, contra los estudios.", kicker="MITOS DE FLEXIBILIDAD"),
   {"type": "myth", "myth": "Estirar antes de entrenar arruina tu rendimiento",
    "reality": "En 83 estudios, el rendimiento deportivo en general no empeoró. La fuerza cayó claramente solo con 60 s o más por estiramiento (Warneke & Lohmann, 2024)."},
   {"type": "myth", "myth": "Estirar después de entrenar evita las agujetas",
    "reality": "El dolor bajó unos 4 puntos en una escala de 100: nada clínicamente importante (Herbert et al., 2011)."},
   {"type": "myth", "myth": "Estirar previene las lesiones",
    "reality": "No mostró un efecto claro en lesiones en general ni por sobreuso (Behm et al., 2016), y sigue poco estudiado (Afonso et al., 2024)."},
   {"type": "myth", "myth": "Para ganar flexibilidad hay que estirar horas",
    "reality": "En 77 estudios, el tiempo total y los días por semana no se relacionaron con la mejora. Estirar seguido 2 semanas o más ya aumentó el rango (Konrad et al., 2024)."},
   {"type": "myth", "myth": "El foam roller sirve sobre todo para recuperarte",
    "reality": "Sus efectos fueron pequeños, y la evidencia lo apoya más como parte del calentamiento que como recuperación (Wiewelhove et al., 2019)."},
   HOST("present", "Estira, pero *bien dosificado*",
        "Antes de entrenar, menos de 60 segundos por músculo. Para ganar rango, constancia.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Warneke K, Lohmann LH. J Sport Health Sci. 2024;13(6):805-819. doi:10.1016/j.jshs.2024.05.002",
     "Herbert RD, de Noronha M, Kamper SJ. Cochrane Database Syst Rev. 2011;(7):CD004577. doi:10.1002/14651858.CD004577.pub3",
     "Behm DG, Blazevich AJ, Kay AD, McHugh M. Appl Physiol Nutr Metab. 2016;41(1):1-11. doi:10.1139/apnm-2015-0235",
     "Afonso J, Andrade R, Rocha-Rodrigues S, et al. Sports Med. 2024;54(6):1517-1551. doi:10.1007/s40279-024-02002-7",
     "Konrad A, Alizadeh S, Daneshjoo A, et al. J Sport Health Sci. 2024;13(2):186-194. doi:10.1016/j.jshs.2023.06.002",
     "Wiewelhove T, Döweling A, Schneider C, et al. Front Physiol. 2019;10:376. doi:10.3389/fphys.2019.00376"]},
   HOST("thumbs", "¿Cuántos *creías*?", "Comenta tu número y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ DOM 20 · CIFRA IMPACTANTE
 {
  "slug": "23_calentar_79_por_ciento",
  "scenes": [
   HOST("wave", "¿Te saltas el *calentamiento*?", "Mira lo que encontraron al juntar 32 estudios.", kicker="CALENTAMIENTO"),
   {"type": "stat", "kicker": "META-ANÁLISIS · 32 ESTUDIOS", "title": "De los resultados medidos, mejoraron al calentar",
    "value": 79, "dec": 0, "unit": "%",
    "body": "El calentamiento mejoró el rendimiento en el 79% de los criterios analizados (Fradkin et al., 2010)."},
   {"type": "text", "kicker": "QUÉ CUENTA COMO CALENTAR", "title": "Pulso arriba y *movimientos de tu deporte*",
    "body": "La recomendación: actividad aeróbica ligera y después movimientos dinámicos parecidos a lo que vas a hacer (Behm et al., 2016)."},
   {"type": "stat", "kicker": "EN FUTBOLISTAS", "title": "Menos lesiones con el calentamiento FIFA 11+",
    "value": 39, "dec": 0, "unit": "%",
    "body": "Meta-análisis de ensayos aleatorizados por equipos (Thorborg et al., 2017). Incluye carrera, fuerza, saltos y equilibrio."},
   {"type": "text", "kicker": "OJO", "title": "El FIFA 11 *original* no funcionó",
    "body": "La primera versión no redujo las lesiones; la 11+ sí. No cualquier calentamiento protege igual (Thorborg et al., 2017)."},
   {"type": "bars", "kicker": "¿Y SI ESTIRAS AL CALENTAR?", "title": "Cambio del rendimiento justo después de estirar",
    "unit": "%", "dec": 1, "bars": [["Estático < 60 s", -1.1, "por músculo", "muted"], ["Estático ≥ 60 s", -4.6, "por músculo", "red"], ["Dinámico", 1.3, "en promedio"]],
    "note": "Promedios de la revisión de Behm et al., 2016. Mantén los estiramientos estáticos cortos."},
   HOST("present", "Calienta *siempre*", "Pulso arriba, movilidad dinámica y unas series ligeras antes de las pesadas.", kicker="QUÉ HACER"),
   {"type": "cite", "refs": [
     "Fradkin AJ, Zazryn TR, Smoliga JM. Effects of warming-up on physical performance: a systematic review with meta-analysis. J Strength Cond Res. 2010;24(1):140-148. doi:10.1519/JSC.0b013e3181c643a0",
     "Thorborg K, Krommes KK, Esteve E, Clausen MB, Bartels EM, Rathleff MS. Effect of specific exercise-based football injury prevention programmes on the overall injury rate in football: a systematic review and meta-analysis of the FIFA 11 and 11+ programmes. Br J Sports Med. 2017;51(7):562-571. doi:10.1136/bjsports-2016-097066",
     R_BEHM16]},
   HOST("flex", "Guárdalo para tu *próximo entrenamiento*", "Y sígueme para más ciencia del fierro.", expr="wow"),
  ]},

 # ------------------------------------------------------------------ LUN 21 · ¿CUÁL GANA?
 {
  "slug": "24_cual_gana_flexibilidad",
  "scenes": [
   {"type": "hook2", "title": "*¿Cuál gana?* 4 duelos de flexibilidad",
    "body": "Responde antes de que acabe la cuenta"},
   HOST("wave", "Pon a prueba tu *ciencia*", "Elige antes del tres, dos, uno.", kicker="RETO"),
   {"type": "versus", "title": "Para ganar rango AL MOMENTO",
    "a": ["Foam roller", "Rodillo de espuma"], "b": ["Estirar", "Estiramiento estático"],
    "winner": "tie", "body": "Sin diferencia entre los dos en el rango de movimiento inmediato (Wilke et al., 2020)."},
   {"type": "versus", "title": "Para ganar flexibilidad en SEMANAS",
    "a": ["Estático", "Mantener la posición"], "b": ["Dinámico", "Con rebote o balanceo"],
    "winner": "a", "body": "El estático (y el PNF) dieron más rango que el dinámico o balístico (Konrad et al., 2024)."},
   {"type": "versus", "title": "Rango justo después de UNA sesión",
    "a": ["PNF", "Contraer y relajar"], "b": ["Estático", "Mantener la posición"],
    "winner": "tie", "body": "En 47 estudios, todas las técnicas aumentaron el rango de forma similar (Behm et al., 2023)."},
   {"type": "versus", "title": "¿Quién ganó más flexibilidad estirando?",
    "a": ["Mujeres", "Semanas de estiramiento"], "b": ["Hombres", "Semanas de estiramiento"],
    "winner": "a", "body": "Las mujeres mejoraron más su rango de movimiento con el estiramiento crónico (Konrad et al., 2024)."},
   {"type": "text", "kicker": "¿CUÁNTAS ACERTASTE?", "title": "Déjalo en *comentarios*",
    "body": "0-1: te faltaba ciencia. 2-3: vas bien. 4/4: ya eres del Fierro."},
   HOST("present", "Para ganar flexibilidad: *estático o PNF*",
        "Y antes de entrenar, el rodillo o un estiramiento corto te dan rango por igual.", kicker="CONCLUSIÓN",
        say="Para ganar flexibilidad: estático o pe ene efe. Y antes de entrenar, el rodillo o un estiramiento corto te dan rango por igual."),
   {"type": "cite", "refs": [
     "Wilke J, Müller AL, Giesche F, et al. Acute effects of foam rolling on range of motion in healthy adults: a systematic review with multilevel meta-analysis. Sports Med. 2020;50(2):387-402. doi:10.1007/s40279-019-01205-7",
     R_KONRAD,
     "Behm DG, Alizadeh S, Daneshjoo A, et al. Acute effects of various stretching techniques on range of motion: a systematic review with meta-analysis. Sports Med Open. 2023;9:107. doi:10.1186/s40798-023-00652-x"]},
   CTA_SIGUE,
  ]},

 # ------------------------------------------------------------------ MAR 22 · RUTINA CON DEMOS
 {
  "slug": "25_rutina_movilidad_calistenia",
  "scenes": [
   HOST("wave", "¿Te sientes *rígido* en las dominadas y sentadillas?",
        "Rutina de movilidad para calistenia, antes de entrenar.", kicker="MOVILIDAD"),
   {"type": "text", "kicker": "CÓMO DOSIFICAR", "title": "Dinámico primero, estático *corto*",
    "body": "Antes de entrenar, menos de 60 s por estiramiento: con 60 s o más la fuerza sí cayó claramente (Warneke & Lohmann, 2024)."},
   {"type": "demo", "kicker": "1/6 · DINÁMICO", "ex": "balanceo_brazos", "dose": "2 × 10", "tag": "CAL",
    "tip": "Sube los brazos controlados, sin arquear la espalda baja.", "dur": 3.6},
   {"type": "demo", "kicker": "2/6 · DINÁMICO", "ex": "balanceo_pierna", "dose": "2 × 10 por pierna", "tag": "CAL",
    "tip": "Apóyate en una pared y aumenta la amplitud poco a poco.", "dur": 3.6},
   {"type": "demo", "kicker": "3/6 · ESTÁTICO", "ex": "estocada_flexor", "dose": "2 × 30 s por lado", "tag": "CAL",
    "tip": "Aprieta el glúteo de la pierna de atrás y sube los brazos.", "dur": 3.6},
   {"type": "demo", "kicker": "4/6 · ESTÁTICO", "ex": "sentadilla_profunda", "dose": "2 × 30 s", "tag": "CAL",
    "tip": "Talones en el piso; con los codos empuja las rodillas hacia afuera.", "dur": 3.6},
   {"type": "demo", "kicker": "5/6 · ESTÁTICO", "ex": "pike_pie", "title": "Pike de pie", "dose": "2 × 30 s", "tag": "CAL",
    "tip": "Rodillas suaves; lleva el pecho hacia los muslos sin rebotar.", "dur": 3.6},
   {"type": "demo", "kicker": "6/6 · ESTÁTICO", "ex": "colgado", "dose": "2 × 20-30 s", "tag": "CAL",
    "tip": "Hombros relajados, respira lento. Después, a tus dominadas.", "dur": 3.6},
   {"type": "list", "kicker": "GUÁRDALA", "title": "Movilidad para calistenia",
    "items": [["Balanceo de brazos", "2 × 10", "CAL"], ["Balanceo de pierna", "2 × 10/lado", "CAL"],
              ["Estocada baja", "2 × 30 s/lado", "CAL"], ["Sentadilla profunda", "2 × 30 s", "CAL"],
              ["Pike de pie", "2 × 30 s", "CAL"], ["Colgado de la barra", "2 × 20-30 s", "CAL"]],
    "note": "Hazla antes de entrenar. Cada estiramiento estático, menos de 60 s."},
   {"type": "text", "kicker": "PARA GANAR RANGO", "title": "Repítela *seguido*",
    "body": "Estirar con frecuencia durante 2 semanas o más aumentó el rango de movimiento; el estático y el PNF dieron más que el dinámico (Konrad et al., 2024)."},
   {"type": "cite", "refs": [R_WARNEKE_AGUDO, R_KONRAD, R_BEHM16]},
   HOST("flex", "Guárdala y hazla en tu *próxima sesión*", "Comenta qué zona sientes más rígida.", expr="wow"),
  ]},

 # ------------------------------------------------------------------ MIÉ 23 · EXPLICATIVO
 {
  "slug": "26_pesas_y_flexibilidad",
  "scenes": [
   HOST("wave", "¿Las pesas te hacen *menos flexible*?", "Un meta-análisis de 55 estudios dice lo contrario.", kicker="PESAS Y FLEXIBILIDAD"),
   {"type": "text", "kicker": "EL ESTUDIO", "title": "Alizadeh et al., Sports Medicine 2023",
    "body": "Reunieron 55 estudios que midieron el rango de movimiento después de semanas de entrenamiento de fuerza."},
   {"type": "bars", "kicker": "RESULTADO", "title": "Mejora del rango de movimiento (tamaño del efecto)",
    "unit": "", "dec": 2, "bars": [["Pesas vs no entrenar", 0.73, "p < 0.001"], ["Pesas vs estirar", 0.08, "sin diferencia", "muted"]],
    "note": "Las pesas mejoraron la flexibilidad y no se distinguieron de estirar."},
   {"type": "bars", "kicker": "¿QUIÉN MEJORA MÁS?", "title": "Mejora del rango según tu punto de partida",
    "unit": "", "dec": 2, "bars": [["Sedentarios", 1.04, "sin entrenar"], ["Entrenados", 0.43, "ya activos", "blue"]],
    "note": "Quienes partían sin entrenar ganaron más rango."},
   {"type": "text", "kicker": "OJO, CALISTENIA", "title": "Solo peso corporal: *sin mejora significativa*",
    "body": "Los programas solo con peso corporal no mostraron una mejora significativa del rango. Trabaja en rango completo y progresa la dificultad."},
   {"type": "text", "kicker": "¿Y AL REVÉS?", "title": "Estirar da *un poco* de fuerza",
    "body": "Estirar durante semanas dio efectos pequeños en fuerza (d = 0.30) y en músculo (d = 0.20), sobre todo con dosis altas (Warneke et al., 2024)."},
   {"type": "text", "kicker": "LIMITACIONES", "title": "Son *promedios*",
    "body": "Hubo mucha variación entre estudios. Si tu deporte exige rangos extremos, estirar de forma específica sigue siendo útil."},
   HOST("present", "No tienes que *elegir*",
        "Entrena con rango completo y, si buscas más flexibilidad, suma estiramientos.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Alizadeh S, Daneshjoo A, Zahiri A, et al. Resistance training induces improvements in range of motion: a systematic review and meta-analysis. Sports Med. 2023;53(3):707-722. doi:10.1007/s40279-022-01804-x",
     "Warneke K, Lohmann LH, Behm DG, et al. Effects of chronic static stretching on maximal strength and muscle hypertrophy: a systematic review and meta-analysis with meta-regression. Sports Med Open. 2024;10:45. doi:10.1186/s40798-024-00706-8"]},
   CTA_SIGUE,
  ]},

 # ------------------------------------------------------------------ JUE 24 · TOP 5
 {
  "slug": "27_top5_agilidad",
  "scenes": [
   {"type": "hook2", "title": "Top 5 claves para ser más *ágil*",
    "body": "Ordenadas con meta-análisis"},
   HOST("wave", "Cambiar de dirección *rápido* se entrena", "Estas son las cinco claves, del cinco al uno.", kicker="TOP 5"),
   {"type": "rank", "n": 5, "title": "*Calienta* con movimiento",
    "body": "El estiramiento dinámico antes de la actividad mejoró el rendimiento ~1.3% en promedio (Behm et al., 2016)."},
   {"type": "rank", "n": 4, "title": "*Salta*: pliometría",
    "body": "Los meta-análisis muestran mejoras de moderadas a grandes en el salto con contramovimiento (Kons et al., 2023)."},
   {"type": "rank", "n": 3, "title": "Pliometría para *cambiar de dirección*",
    "body": "También mejoró el cambio de dirección, aunque muchos estudios no tenían grupo control (Kons et al., 2023)."},
   {"type": "rank", "n": 2, "title": "Practica el *cambio de dirección*",
    "body": "Es una habilidad específica y ninguna otra forma de entrenar fue claramente superior (Falch et al., 2019)."},
   {"type": "rank", "n": 1, "title": "Entrena *reaccionando*",
    "body": "Entrenar agilidad tuvo un efecto grande en la agilidad reactiva, y más con ejercicios de percibir y reaccionar (Zhao et al., 2026)."},
   {"type": "stat", "kicker": "BONUS", "title": "Duración de los programas que mejor funcionaron",
    "value": 8, "dec": 0, "unit": " semanas",
    "body": "Unas 7 a 8 semanas, más de 3 veces por semana (Zhao et al., 2026)."},
   {"type": "cite", "refs": [
     R_BEHM16, R_KONS,
     "Falch HN, Rædergård HG, van den Tillaar R. Effect of different physical training forms on change of direction ability: a systematic review and meta-analysis. Sports Med Open. 2019;5:53. doi:10.1186/s40798-019-0223-y",
     R_ZHAO]},
   HOST("thumbs", "¿Cuál vas a *agregar*?", "Comenta y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ VIE 25 · RUTINA CON DEMOS
 {
  "slug": "28_rutina_agilidad_en_casa",
  "scenes": [
   HOST("wave", "¿Quieres saltar más y ser más *explosivo*?", "Rutina de agilidad y salto en casa, sin equipo.", kicker="AGILIDAD"),
   {"type": "text", "kicker": "POR QUÉ FUNCIONA", "title": "Saltos + *cambios de dirección*",
    "body": "La pliometría mejoró el salto y el cambio de dirección en varios meta-análisis (Kons et al., 2023)."},
   {"type": "demo", "kicker": "1/5 · ACTIVACIÓN", "ex": "rodillas_altas", "dose": "2 × 20 s", "tag": "CAL",
    "tip": "Rápido y ligero, sobre la punta de los pies.", "dur": 3.6},
   {"type": "demo", "kicker": "2/5 · TOBILLOS", "ex": "pogo", "title": "Saltos de tobillo", "dose": "3 × 15", "tag": "CAL",
    "tip": "Rodillas casi rectas. Rebota rápido, como resorte.", "dur": 3.6},
   {"type": "demo", "kicker": "3/5 · SALTO", "ex": "sentadilla_salto", "dose": "3 × 6", "tag": "CAL",
    "tip": "Aterriza suave y estabilízate antes del siguiente salto.", "dur": 3.6},
   {"type": "demo", "kicker": "4/5 · SALTO", "ex": "zancada_salto", "dose": "3 × 6 por lado", "tag": "CAL",
    "tip": "Cambia de pierna en el aire. Si es mucho, hazla sin salto.", "dur": 3.6},
   {"type": "text", "kicker": "5/5 · REACCIÓN", "title": "Cambios de dirección *a una señal*",
    "body": "Pon dos objetos a 5 pasos, uno a cada lado. Alguien grita \"izquierda\" o \"derecha\" y corres a tocar ese lado. 4 series de 20 s."},
   {"type": "list", "kicker": "GUÁRDALA", "title": "Agilidad y salto en casa",
    "items": [["Rodillas altas", "2 × 20 s", "CAL"], ["Saltos de tobillo", "3 × 15", "CAL"],
              ["Sentadilla con salto", "3 × 6", "CAL"], ["Zancada con salto", "3 × 6/lado", "CAL"],
              ["Reacción a una señal", "4 × 20 s", "CAL"]],
    "note": "Descansa 1-2 min entre series: aquí importa la calidad, no el cansancio."},
   {"type": "text", "kicker": "CUÁNTO TIEMPO", "title": "Dale *7 a 8 semanas*",
    "body": "Los programas de agilidad que mejor funcionaron duraron unas 7-8 semanas, más de 3 veces por semana (Zhao et al., 2026)."},
   {"type": "cite", "refs": [R_KONS, R_ZHAO]},
   HOST("flex", "Guárdala y *pruébala* esta semana", "Comenta cuánto mejoró tu salto en un mes.", expr="wow"),
  ]},
]
