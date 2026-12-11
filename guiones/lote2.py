# Lote 2 (semana del 12 al 18 de diciembre de 2026). *texto* = resaltado en lima.
# Tipos de video: mitos · cifra impactante · ¿cuál gana? · rutina con demos · explicativo · top 5 · explicativo
# Cada video: 1-3 escenas host (apertura, conclusión, CTA). Cifras verificadas contra abstract/artículo.

def HOST(pose, title, body="", kicker=None, expr="smile", say=None):
    d = {"type": "host", "pose": pose, "expr": expr, "title": title, "body": body}
    if kicker: d["kicker"] = kicker
    if say: d["say"] = say
    return d

CTA_SIGUE = HOST("flex", "Sígueme para más *ciencia del fierro*",
                 "Y comenta qué mito quieres que pongamos a prueba.", expr="wow")

VIDEOS = [
 # ------------------------------------------------------------------ SÁB 12 · MITOS VS REALIDAD
 {
  "slug": "15_mitos_que_frenan",
  "scenes": [
   {"type": "hook2", "title": "5 *mitos* que te están frenando en el gym",
    "body": "Todos tienen un estudio que los desmiente"},
   HOST("wave", "¿Cuántos de estos *creías*?", "Cuenta los que te sabías y dímelo al final.",
        kicker="MITOS VS CIENCIA"),
   {"type": "myth", "myth": "La creatina hace que se te caiga el pelo",
    "reality": "En 12 semanas con 5 g al día no cambiaron la DHT ni las medidas de cabello frente a placebo (Lak et al., 2025)."},
   {"type": "myth", "myth": "Con máquinas no ganas tanto músculo como con peso libre",
    "reality": "Un meta-análisis no encontró diferencia en hipertrofia entre peso libre y máquinas (Haugen et al., 2023)."},
   {"type": "myth", "myth": "Con ligas en casa no se gana fuerza de verdad",
    "reality": "Las bandas elásticas dieron ganancias de fuerza similares a pesas y máquinas (Lopes et al., 2019)."},
   {"type": "myth", "myth": "Las mujeres ganan menos músculo con el entrenamiento",
    "reality": "En cambio relativo, hombres y mujeres crecieron de forma similar (Refalo et al., 2025)."},
   {"type": "myth", "myth": "Hay que cambiar ejercicios cada sesión para \"confundir\" al músculo",
    "reality": "Variar al azar y en exceso puede frenar tus ganancias; la variación útil es planeada (Kassiano et al., 2022)."},
   HOST("present", "La idea clave: *lo básico* manda",
        "Constancia, esfuerzo y progresión importan más que estos detalles.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Lak M, Forbes SC, Ashtary-Larky D, et al. Does creatine cause hair loss? A 12-week randomized controlled trial. J Int Soc Sports Nutr. 2025;22(sup1):2495229. doi:10.1080/15502783.2025.2495229",
     "Haugen ME, Vårvik FT, Larsen S, et al. BMC Sports Sci Med Rehabil. 2023;15:103. doi:10.1186/s13102-023-00713-4",
     "Lopes JSS, et al. SAGE Open Med. 2019;7:2050312119831116. doi:10.1177/2050312119831116",
     "Refalo MC, Nuckols G, Galpin AJ, et al. PeerJ. 2025;13:e19042. doi:10.7717/peerj.19042",
     "Kassiano W, et al. J Strength Cond Res. 2022;36(6):1753-1762. doi:10.1519/JSC.0000000000004258"]},
   HOST("thumbs", "¿Cuántos *creías*?", "Déjalo en comentarios y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ DOM 13 · CIFRA IMPACTANTE
 {
  "slug": "16_dormir_poco_rendimiento",
  "scenes": [
   HOST("wave", "¿Dormiste mal y vas a *entrenar*?", "Este número te va a interesar.", kicker="SUEÑO Y RENDIMIENTO"),
   {"type": "stat", "kicker": "META-ANÁLISIS · 69 PUBLICACIONES", "title": "Caída promedio del rendimiento físico tras perder sueño",
    "value": 7.56, "dec": 2, "unit": "%",
    "body": "Promedio de 227 mediciones en 959 participantes (Craven et al., 2022)."},
   {"type": "text", "kicker": "QUÉ SE MIDIÓ", "title": "Fuerza, resistencia, potencia y *habilidad*",
    "body": "Noches sin dormir o con menos horas de sueño, comparadas con dormir normal. El efecto fue significativo en todas las categorías."},
   {"type": "text", "kicker": "HALLAZGO CLAVE", "title": "Despertar *antes* de lo normal sí afectó",
    "body": "Los efectos fueron consistentes al no dormir o al despertar antes de lo normal. Acostarse más tarde no mostró un efecto consistente."},
   {"type": "stat", "kicker": "CADA HORA DESPIERTO", "title": "Rendimiento perdido por hora despierto antes de entrenar",
    "value": 0.4, "dec": 1, "unit": "% por hora",
    "body": "Aproximado, en los protocolos de privación y de despertar temprano (Craven et al., 2022)."},
   {"type": "text", "kicker": "HORA DEL DÍA", "title": "Por la *tarde* se notó más",
    "body": "Las pruebas por la tarde salieron afectadas de forma consistente; las de la mañana, en gran parte no."},
   {"type": "text", "kicker": "LIMITACIONES", "title": "Pérdida de sueño *aguda*",
    "body": "Hablamos de una o pocas noches, no de meses. Y el 89% de los participantes fueron hombres."},
   HOST("present", "Duerme bien antes de tus días *pesados*",
        "Y si dormiste mal, no te frustres si el entrenamiento no sale igual.", kicker="QUÉ HACER"),
   {"type": "cite", "refs": [
     "Craven J, McCartney D, Desbrow B, Sabapathy S, Bellinger P, Roberts L, Irwin C. Effects of acute sleep loss on physical performance: a systematic and meta-analytical review. Sports Med. 2022;52(11):2669-2690. doi:10.1007/s40279-022-01706-y"]},
   HOST("flex", "Guárdalo para tu *próxima desvelada*", "Y sígueme para más ciencia del fierro.", expr="wow"),
  ]},

 # ------------------------------------------------------------------ LUN 14 · ¿CUÁL GANA?
 {
  "slug": "17_cual_gana_carga_y_descarga",
  "scenes": [
   {"type": "hook2", "title": "*¿Cuál gana?* Responde antes de que acabe la cuenta",
    "body": "4 duelos: peso pesado vs ligero y semana de descarga"},
   HOST("wave", "Pon a prueba tu *ciencia*", "Elige antes del tres, dos, uno.", kicker="RETO"),
   {"type": "versus", "title": "Para ganar MÚSCULO",
    "a": ["Cargas altas", "Más del 80% de tu 1RM"], "b": ["Cargas más ligeras", "Más repeticiones"],
    "winner": "tie", "body": "Todas las formas de entrenar promovieron hipertrofia de forma comparable (Currier et al., 2023)."},
   {"type": "versus", "title": "Para ganar FUERZA máxima",
    "a": ["Cargas altas", "Más del 80% de tu 1RM"], "b": ["Cargas más ligeras", "Más repeticiones"],
    "winner": "a", "body": "Las cargas altas maximizaron las ganancias de fuerza (Currier et al., 2023)."},
   {"type": "versus", "title": "Para el tamaño muscular en 9 semanas",
    "a": ["1 semana de descarga", "Sin entrenar a la mitad"], "b": ["Entrenar sin parar", "9 semanas seguidas"],
    "winner": "tie", "body": "Sin diferencia apreciable en el grosor de cuádriceps y pantorrilla (Coleman et al., 2024)."},
   {"type": "versus", "title": "Para la fuerza de pierna en 9 semanas",
    "a": ["1 semana de descarga", "Sin entrenar a la mitad"], "b": ["Entrenar sin parar", "9 semanas seguidas"],
    "winner": "b", "body": "El grupo que no paró mejoró más la fuerza de pierna (Coleman et al., 2024)."},
   {"type": "text", "kicker": "¿CUÁNTAS ACERTASTE?", "title": "Déjalo en *comentarios*",
    "body": "0-1: te faltaba ciencia. 2-3: vas bien. 4/4: ya eres del Fierro."},
   HOST("present", "Pesado si buscas *fuerza*",
        "Para músculo, la carga importó poco. Y una semana de descarga no cambió el tamaño muscular.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Currier BS, Mcleod JC, Banfield L, et al. Resistance training prescription for muscle strength and hypertrophy in healthy adults: a systematic review and Bayesian network meta-analysis. Br J Sports Med. 2023;57(18):1211-1220. doi:10.1136/bjsports-2023-106807",
     "Coleman M, et al. Gaining more from doing less? The effects of a one-week deload period during supervised resistance training on muscular adaptations. PeerJ. 2024;12:e16777. doi:10.7717/peerj.16777"]},
   CTA_SIGUE,
  ]},

 # ------------------------------------------------------------------ MAR 15 · RUTINA CON DEMOS
 {
  "slug": "18_rutina_express_superseries",
  "scenes": [
   HOST("wave", "¿Poco tiempo? Rutina *exprés* con superseries",
        "Cuerpo completo, sobre todo con tu peso corporal.", kicker="RUTINA EXPRÉS"),
   {"type": "text", "kicker": "QUÉ ES UNA SUPERSERIE", "title": "Dos ejercicios *seguidos*, sin descanso entre ellos",
    "body": "Descansas al terminar los dos. Mejor si son músculos distintos: empuje + jalón, pierna + espalda."},
   {"type": "text", "kicker": "LA EVIDENCIA", "title": "Menos tiempo, *mismas ganancias*",
    "body": "Las superseries acortaron la sesión con un volumen similar y dieron fuerza e hipertrofia similares (Zhang et al., 2025)."},
   HOST("hips", "Las reglas: 3 superseries de *6 a 15* repeticiones",
        "Ejercicios multiarticulares, cerca del fallo, dos o tres veces por semana.",
        kicker="LAS REGLAS", say="Las reglas: tres superseries de seis a quince repeticiones. Ejercicios multiarticulares, cerca del fallo, dos o tres veces por semana."),
   {"type": "demo", "kicker": "SUPERSERIE A · 1/2", "ex": "lagartija", "dose": "3 × 6-15", "tag": "CAL",
    "tip": "Cuerpo en línea recta. ¿Ya te salen 15? Eleva los pies.", "dur": 3.6},
   {"type": "demo", "kicker": "SUPERSERIE A · 2/2", "ex": "remo_invertido", "dose": "3 × 6-15", "tag": "CAL",
    "tip": "En una mesa firme o barra baja. Más horizontal = más difícil.", "dur": 3.6},
   {"type": "demo", "kicker": "SUPERSERIE B · 1/2", "ex": "bulgara", "dose": "3 × 6-15 por pierna", "tag": "CAL",
    "tip": "Baja profundo y controlado. Agrega mancuernas cuando sea fácil.", "dur": 3.6},
   {"type": "demo", "kicker": "SUPERSERIE B · 2/2", "ex": "dominada", "dose": "3 × 6-15", "tag": "CAL",
    "tip": "¿No te sale? Haz solo la bajada lenta o usa una liga.", "dur": 3.6},
   {"type": "demo", "kicker": "SUPERSERIE C · 1/2", "ex": "fondos", "dose": "3 × 6-15", "tag": "CAL",
    "tip": "En dos sillas firmes o paralelas. Hombros abajo.", "dur": 3.6},
   {"type": "demo", "kicker": "SUPERSERIE C · 2/2", "ex": "puente", "dose": "3 × 10-15", "tag": "CAL",
    "tip": "Aprieta glúteos arriba 1 segundo. A una pierna si es fácil.", "dur": 3.6},
   {"type": "list", "kicker": "GUÁRDALA", "title": "Rutina exprés",
    "items": [["A1 Lagartija", "3 × 6-15", "CAL"], ["A2 Remo invertido", "3 × 6-15", "CAL"],
              ["B1 Búlgara", "3 × 6-15", "CAL"], ["B2 Dominada", "3 × 6-15", "CAL"],
              ["C1 Fondos", "3 × 6-15", "CAL"], ["C2 Puente", "3 × 10-15", "CAL"]],
    "note": "Descansa 1-2 min después de cada superserie. Al menos 4 series por músculo a la semana (Iversen et al., 2021)."},
   {"type": "text", "kicker": "OJO", "title": "Se sienten *más pesadas*",
    "body": "Las superseries dieron más esfuerzo percibido y más lactato. Quizá necesites más recuperación entre sesiones (Zhang et al., 2025)."},
   {"type": "cite", "refs": [
     "Zhang X, Weakley J, Li H, Li Z, García-Ramos A. Superset versus traditional resistance training prescriptions: a systematic review and meta-analysis exploring acute and chronic effects on mechanical, metabolic, and perceptual variables. Sports Med. 2025;55:953-975. doi:10.1007/s40279-025-02176-8",
     "Iversen VM, Norum M, Schoenfeld BJ, Fimland MS. No time to lift? Designing time-efficient training programs for strength and hypertrophy: a narrative review. Sports Med. 2021;51(10):2079-2095. doi:10.1007/s40279-021-01490-1"]},
   HOST("flex", "Guárdala y *pruébala* esta semana", "Comenta tu nivel y te digo cómo ajustarla.", expr="wow"),
  ]},

 # ------------------------------------------------------------------ MIÉ 16 · EXPLICATIVO
 {
  "slug": "19_proteina_100g_por_comida",
  "scenes": [
   HOST("wave", "¿Solo aprovechas *25 a 30 gramos* de proteína por comida?",
        "Un estudio de 2023 lo puso a prueba con 100.", kicker="MITO POPULAR",
        say="¿Solo aprovechas veinticinco a treinta gramos de proteína por comida? Un estudio de dos mil veintitrés lo puso a prueba con cien."),
   {"type": "text", "kicker": "EL ESTUDIO", "title": "Trommelen et al., Cell Reports Medicine 2023",
    "body": "36 hombres jóvenes entrenaron todo el cuerpo y luego tomaron 0, 25 o 100 g de proteína de leche. Midieron su metabolismo durante 12 horas."},
   {"type": "bars", "kicker": "RESULTADO 1", "title": "Aminoácidos de la proteína que llegaron a la sangre en 12 h",
    "unit": " g", "plus": False, "dec": 0, "bars": [["Dosis de 25 g", 16, "≈16 g"], ["Dosis de 100 g", 53, "≈53 g"]],
    "note": "Con 100 g los aminoácidos se mantuvieron elevados las 12 horas; con 25 g, solo unas 5 horas."},
   {"type": "text", "kicker": "RESULTADO 2", "title": "Más síntesis de proteína muscular, *por más tiempo*",
    "body": "Con 100 g fue ~20% mayor que con 25 g en las primeras 4 horas, y ~40% mayor entre las horas 4 y 12."},
   {"type": "text", "kicker": "QUÉ SIGNIFICA", "title": "Sin *tope* de 30 gramos",
    "body": "La respuesta anabólica no estuvo limitada: una comida grande simplemente se aprovecha durante más horas."},
   {"type": "text", "kicker": "LIMITACIONES", "title": "12 horas *no son* meses",
    "body": "Midió una sola comida en hombres jóvenes después de entrenar. No mide ganancia muscular a largo plazo."},
   HOST("present", "Llega a tu *meta diaria* como te acomode",
        "En pocas comidas grandes o en varias pequeñas: tu cuerpo usa esa proteína.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Trommelen J, van Lieshout GAA, Nyakayiru J, et al. The anabolic response to protein ingestion during recovery from exercise has no upper limit in magnitude and duration in vivo in humans. Cell Rep Med. 2023;4(12):101324. doi:10.1016/j.xcrm.2023.101324"]},
   CTA_SIGUE,
  ]},

 # ------------------------------------------------------------------ JUE 17 · TOP 5
 {
  "slug": "20_top5_suplementos",
  "scenes": [
   {"type": "hook2", "title": "Top 5 *suplementos* con evidencia sólida",
    "body": "Según el consenso del Comité Olímpico Internacional"},
   HOST("wave", "De cientos de suplementos, *pocos* funcionan",
        "Estos cinco, ordenados de menos a más útil para el gym.", kicker="TOP 5"),
   {"type": "rank", "n": 5, "title": "*Bicarbonato* de sodio",
    "body": "~2% en esfuerzos máximos de unos 60 s. Causa malestar estomacal con frecuencia (Maughan et al., 2018)."},
   {"type": "rank", "n": 4, "title": "*Nitratos* (jugo de betabel)",
    "body": "Mejoras de ~1-3% en pruebas contrarreloj de menos de 40 min (Maughan et al., 2018)."},
   {"type": "rank", "n": 3, "title": "*Beta-alanina*",
    "body": "Mejoras pequeñas (~0.2-3%) en esfuerzos de 30 s a 10 min. Puede dar hormigueo (Maughan et al., 2018)."},
   {"type": "rank", "n": 2, "title": "*Cafeína*",
    "body": "3-6 mg por kg, unos 60 min antes. Dosis de 9 mg/kg o más no dieron beneficio extra (Maughan et al., 2018)."},
   {"type": "rank", "n": 1, "title": "*Creatina*",
    "body": "Con entrenamiento: más masa magra, fuerza y potencia (Maughan et al., 2018). Mantenimiento: 3-5 g al día."},
   {"type": "stat", "kicker": "SIENDO HONESTOS", "title": "Grosor muscular extra con creatina + pesas",
    "value": 0.11, "dec": 2, "unit": "cm",
    "body": "Efecto muy pequeño en promedio (Burke et al., 2023). Ningún suplemento sustituye entrenar bien."},
   HOST("present", "Ojo con la *contaminación*",
        "Algunos suplementos traen sustancias prohibidas. Busca productos verificados por terceros.", kicker="ANTES DE COMPRAR"),
   {"type": "cite", "refs": [
     "Maughan RJ, Burke LM, Dvorak J, et al. IOC consensus statement: dietary supplements and the high-performance athlete. Br J Sports Med. 2018;52(7):439-455. doi:10.1136/bjsports-2018-099027",
     "Burke R, Piñero A, Coleman M, et al. The effects of creatine supplementation combined with resistance training on regional measures of muscle hypertrophy: a systematic review with meta-analysis. Nutrients. 2023;15(9):2116. doi:10.3390/nu15092116"]},
   HOST("thumbs", "¿Cuál tomas tú?", "Comenta y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ VIE 18 · EXPLICATIVO
 {
  "slug": "21_cardio_mata_ganancias",
  "scenes": [
   HOST("wave", "¿El cardio te *quita* músculo?", "Lo revisó un meta-análisis de 43 estudios.", kicker="CARDIO + PESAS"),
   {"type": "text", "kicker": "EL ESTUDIO", "title": "Schumann et al., Sports Medicine 2022",
    "body": "Compararon pesas solas contra pesas + cardio (entrenamiento concurrente) en hipertrofia, fuerza máxima y fuerza explosiva."},
   {"type": "bars", "kicker": "RESULTADO", "title": "Diferencia al sumar cardio (SMD)",
    "unit": "", "dec": 2, "bars": [["Hipertrofia", -0.01, "p = 0.919", "muted"], ["Fuerza máxima", -0.06, "p = 0.446", "muted"], ["Fuerza explosiva", -0.28, "p = 0.007", "red"]],
    "note": "Negativo = menos ganancia que con pesas solas. Solo la fuerza explosiva bajó de forma significativa."},
   {"type": "text", "kicker": "EL DETALLE", "title": "Separa las sesiones al menos *3 horas*",
    "body": "La fuerza explosiva se afectó más al hacer cardio y pesas en la misma sesión que con 3 horas o más de separación."},
   {"type": "text", "kicker": "MATIZ", "title": "Correr vs bici",
    "body": "Otro meta-análisis vio menos crecimiento de fibras tipo I cuando el cardio era correr (Lundberg et al., 2022)."},
   HOST("present", "El cardio *no* mató tus ganancias",
        "Si buscas saltar o ser explosivo, sepáralo de tus pesas.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Schumann M, Feuerbacher JF, Sünkeler M, Freitag N, Rønnestad BR, Doma K, Lundberg TR. Compatibility of concurrent aerobic and strength training for skeletal muscle size and function: an updated systematic review and meta-analysis. Sports Med. 2022;52:601-612. doi:10.1007/s40279-021-01587-7",
     "Lundberg TR, Feuerbacher JF, Sünkeler M, Schumann M. Sports Med. 2022;52(10):2391-2403. doi:10.1007/s40279-022-01688-x"]},
   CTA_SIGUE,
  ]},
]
