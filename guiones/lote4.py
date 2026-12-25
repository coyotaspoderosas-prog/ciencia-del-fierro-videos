# Lote 4 (semana del sábado 26 de diciembre de 2026 al viernes 1 de enero de 2027). *texto* = resaltado en lima.
# Vuelve la mezcla habitual de temas (gym + calistenia), con guiños a vacaciones y año nuevo.
# Tipos de video: explicativo · mitos · cifra impactante · rutina con demos · top 5 · explicativo · ¿cuál gana?
# Datos de la semana pasada (Windsor, TikTok): lo mejor fueron los explicativos que abren con el narrador y una
# pregunta con número concreto (proteína 100 g: 503 vistas, 22 likes, 4 seguidores; pesas y flexibilidad: 171;
# cardio: 159) y los mitos (estirar: 163). ¿Cuál gana? de flexibilidad (89) y Top 5 suplementos (97) fueron los
# más bajos: este lote lleva 2 explicativos, un solo ¿cuál gana? más corto (3 duelos) y ganchos-pregunta.
# Cada video: 1-3 escenas host. Cifras verificadas contra abstract/artículo (PubMed, PMC o la revista).

def HOST(pose, title, body="", kicker=None, expr="smile", say=None):
    d = {"type": "host", "pose": pose, "expr": expr, "title": title, "body": body}
    if kicker: d["kicker"] = kicker
    if say: d["say"] = say
    return d

CTA_SIGUE = HOST("flex", "Sígueme para más *ciencia del fierro*",
                 "Y comenta qué mito quieres que pongamos a prueba.", expr="wow")

R_HALONEN = "Halonen EJ, Gabriel I, Kelahaara MM, Ahtiainen JP, Hulmi JJ. Does taking a break matter: adaptations in muscle strength and size between continuous and periodic resistance training. Scand J Med Sci Sports. 2024;34(10):e14739. doi:10.1111/sms.14739"
R_OGASAWARA = "Ogasawara R, Yasuda T, Ishii N, et al. Comparison of muscle hypertrophy following 6-month of continuous and periodic strength training. Eur J Appl Physiol. 2013;113:975-985. doi:10.1007/s00421-012-2511-9"
R_ENCARNACAO = "Encarnação IGA, Viana RB, Soares SRS, Freitas EDS, de Lira CAB, Ferreira-Junior JB. Effects of detraining on muscle strength and hypertrophy induced by resistance training: a systematic review. Muscles. 2022;1(1):1-15. doi:10.3390/muscles1010001"
R_MOMMA = "Momma H, Kawakami R, Honda T, Sawada SS. Muscle-strengthening activities are associated with lower risk and mortality in major non-communicable diseases: a systematic review and meta-analysis of cohort studies. Br J Sports Med. 2022;56(13):755-763. doi:10.1136/bjsports-2021-105061"
R_IVERSEN = "Iversen VM, Norum M, Schoenfeld BJ, Fimland MS. No time to lift? Designing time-efficient training programs for strength and hypertrophy: a narrative review. Sports Med. 2021;51(10):2079-2095. doi:10.1007/s40279-021-01490-1"
R_PLOTKIN = "Plotkin D, Coleman M, Van Every D, et al. Progressive overload without progressing load? The effects of load or repetition progression on muscular adaptations. PeerJ. 2022;10:e14142. doi:10.7717/peerj.14142"
R_ROBINSON = "Robinson ZP, Pelland JC, Remmert JF, et al. Exploring the dose-response relationship between estimated resistance training proximity to failure, strength gain, and muscle hypertrophy: a series of meta-regressions. Sports Med. 2024;54(9):2209-2231. doi:10.1007/s40279-024-02069-2"

VIDEOS = [
 # ------------------------------------------------------------------ SÁB 26 · EXPLICATIVO
 {
  "slug": "30_vacaciones_pierdes_musculo",
  "scenes": [
   HOST("wave", "¿Dejaste el gym en vacaciones? ¿Cuánto *músculo* pierdes?",
        "Un ensayo hizo que la gente parara 10 semanas. Mira qué pasó.", kicker="PAUSAS"),
   {"type": "text", "kicker": "EL ESTUDIO", "title": "Halonen et al., 2024",
    "body": "55 adultos sin experiencia: un grupo entrenó 20 semanas seguidas; el otro entrenó 10, paró 10 y volvió a entrenar 10."},
   {"type": "text", "kicker": "DURANTE LA PAUSA", "title": "Sí bajaron *fuerza y músculo*",
    "body": "En las 10 semanas sin entrenar disminuyeron la fuerza, el tamaño del cuádriceps y del bíceps, y el salto."},
   {"type": "curve", "kicker": "ESQUEMA ILUSTRATIVO", "title": "Lo perdido regresa *rápido*",
    "xlabel": "Semanas  →", "ylabel": "Fuerza y músculo", "shape": "pausa",
    "note": "Gris: sin pausa. Verde: con pausa. Forma de la relación, no valores exactos."},
   {"type": "text", "kicker": "AL VOLVER", "title": "En *5 semanas* lo recuperaron",
    "body": "Al regresar, ganaron fuerza y músculo más rápido que el otro grupo, y al final los dos terminaron igual (Halonen et al., 2024)."},
   {"type": "text", "kicker": "OTRO ENSAYO", "title": "Pausas de *3 semanas*",
    "body": "Entrenar 6 semanas y parar 3, dos veces en 6 meses, dio un crecimiento del pecho y tríceps similar a no parar (Ogasawara et al., 2013)."},
   {"type": "text", "kicker": "LIMITACIONES", "title": "Eran *principiantes*",
    "body": "Ambos ensayos fueron con personas sin experiencia y pocos participantes. En personas muy entrenadas no hay tantos datos."},
   HOST("present", "Unas semanas de descanso *no borran* tu progreso",
        "Disfruta las fiestas y regresa con constancia: tu músculo vuelve rápido.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [R_HALONEN, R_OGASAWARA, R_ENCARNACAO]},
   HOST("thumbs", "¿Cuántas semanas llevas *sin entrenar*?", "Comenta y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ DOM 27 · MITOS VS REALIDAD
 {
  "slug": "31_mitos_quemar_grasa",
  "scenes": [
   HOST("wave", "¿El cardio en ayunas quema *más grasa*?",
        "Ese y otros tres mitos para bajar grasa, contra los estudios.", kicker="MITOS DE GRASA"),
   {"type": "myth", "myth": "El cardio en ayunas quema más grasa",
    "reality": "En una revisión de 5 estudios, entrenar en ayunas o comido dio cambios similares en peso y grasa (Hackett & Hagstrom, 2017)."},
   {"type": "myth", "myth": "El HIIT quema mucha más grasa que el cardio continuo",
    "reality": "En 54 estudios, la diferencia en grasa entre intervalos y cardio continuo fue prácticamente cero (Steele et al., 2021)."},
   {"type": "myth", "myth": "Las pesas no sirven para perder grasa",
    "reality": "En 114 ensayos con personas con sobrepeso, entrenar fuerza bajó 2.2% el porcentaje de grasa y 1.6 kg de grasa (Lopez et al., 2022)."},
   {"type": "myth", "myth": "Para bajar de peso tienes que quitar los carbohidratos",
    "reality": "En 609 adultos durante un año, la dieta baja en grasa y la baja en carbohidratos bajaron peso parecido: 5.3 vs 6.0 kg (Gardner et al., 2018)."},
   HOST("present", "Elige el método que *puedas sostener*",
        "Ayunas o no, HIIT o continuo: lo que más pesa es la constancia. Y suma pesas.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Hackett D, Hagstrom AD. Effect of overnight fasted exercise on weight loss and body composition: a systematic review and meta-analysis. J Funct Morphol Kinesiol. 2017;2(4):43. doi:10.3390/jfmk2040043",
     "Steele J, Plotkin D, Van Every D, et al. Slow and steady, or hard and fast? A systematic review and meta-analysis of studies comparing body composition changes between interval training and moderate intensity continuous training. Sports (Basel). 2021;9(11):155. doi:10.3390/sports9110155",
     "Lopez P, Taaffe DR, Galvão DA, et al. Resistance training effectiveness on body composition and body weight outcomes in individuals with overweight and obesity across the lifespan: a systematic review and meta-analysis. Obes Rev. 2022;23(5):e13428. doi:10.1111/obr.13428",
     "Gardner CD, Trepanowski JF, Del Gobbo LC, et al. Effect of low-fat vs low-carbohydrate diet on 12-month weight loss in overweight adults: the DIETFITS randomized clinical trial. JAMA. 2018;319(7):667-679. doi:10.1001/jama.2018.0245"]},
   HOST("thumbs", "¿Cuántos *creías*?", "Comenta tu número y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ LUN 28 · CIFRA IMPACTANTE
 {
  "slug": "32_fuerza_y_longevidad",
  "scenes": [
   HOST("wave", "¿Cuánto entrenamiento de fuerza necesitas para *vivir más*?",
        "Menos de lo que crees. Lo dice un meta-análisis de 16 estudios.", kicker="FUERZA Y SALUD"),
   {"type": "stat", "kicker": "META-ANÁLISIS · 16 ESTUDIOS", "title": "Menor riesgo de morir por cualquier causa",
    "value": 15, "dec": 0, "unit": "%",
    "body": "En quienes hacían ejercicios de fuerza, comparados con quienes no hacían (Momma et al., 2022)."},
   {"type": "bars", "kicker": "NO SOLO ESO", "title": "Menor riesgo con ejercicios de fuerza",
    "unit": "%", "dec": 0, "plus": False,
    "bars": [["Cardiovascular", 17, "enfermedad"], ["Diabetes", 17, "casos nuevos"], ["Cáncer", 12, "total", "blue"]],
    "note": "Riesgo relativo de estudios de cohorte (Momma et al., 2022)."},
   {"type": "stat", "kicker": "LA DOSIS", "title": "A la semana, donde se vio el mayor beneficio",
    "value": 60, "dec": 0, "unit": " min", "prefix": "30-",
    "body": "La mayor reducción, de 10 a 20%, apareció con unos 30 a 60 minutos por semana. Más allá, no se vio un beneficio extra claro."},
   {"type": "stat", "kicker": "COMBINADO", "title": "Menor riesgo de morir con fuerza + cardio",
    "value": 40, "dec": 0, "unit": "%",
    "body": "Hacer las dos cosas se asoció con el menor riesgo, frente a no hacer ninguna (Momma et al., 2022)."},
   {"type": "text", "kicker": "OJO", "title": "Son *asociaciones*",
    "body": "Son estudios observacionales: muestran relación, no prueban que la fuerza sea la causa."},
   HOST("present", "Empieza con *2 sesiones de 30 minutos*",
        "Con pesas o con tu peso corporal. Y súmale cardio.", kicker="QUÉ HACER"),
   {"type": "cite", "refs": [R_MOMMA]},
   HOST("flex", "Mañana te dejo la *rutina mínima*", "Sígueme para no perdértela.", expr="wow"),
  ]},

 # ------------------------------------------------------------------ MAR 29 · RUTINA CON DEMOS
 {
  "slug": "33_rutina_minima_2027",
  "scenes": [
   HOST("wave", "¿Poco tiempo en 2027? Esta es la rutina *mínima*",
        "Cuerpo completo, 2 días por semana, unos 30 minutos.", kicker="RUTINA MÍNIMA"),
   {"type": "text", "kicker": "LAS REGLAS", "title": "Empuja, jala y *pierna*",
    "body": "Una revisión sobre rutinas que ahorran tiempo pide al menos 4 series por músculo a la semana, con ejercicios de varias articulaciones (Iversen et al., 2021)."},
   {"type": "demo", "kicker": "1/5 · PIERNA", "ex": "sentadilla_goblet", "dose": "2 × 8-15", "tag": "GYM",
    "tip": "Baja hasta donde controles la espalda. Sin mancuerna: tu peso.", "dur": 3.6},
   {"type": "demo", "kicker": "2/5 · EMPUJE", "ex": "lagartija", "dose": "2 × casi al fallo", "tag": "CAL",
    "tip": "Cuerpo recto; si no llegas a 8, apoya las manos en una mesa.", "dur": 3.6},
   {"type": "demo", "kicker": "3/5 · JALÓN", "ex": "remo_invertido", "dose": "2 × 8-15", "tag": "CAL",
    "tip": "Con una mesa firme o una barra baja. Pecho a la barra.", "dur": 3.6},
   {"type": "demo", "kicker": "4/5 · CADERA", "ex": "hip_thrust", "dose": "2 × 8-15", "tag": "GYM",
    "tip": "Aprieta glúteo arriba 1 segundo. En casa: puente en el piso.", "dur": 3.6},
   {"type": "demo", "kicker": "5/5 · CORE", "ex": "plancha", "dose": "2 × 30-45 s", "tag": "CAL",
    "tip": "Glúteos apretados y costillas abajo.", "dur": 3.6},
   {"type": "list", "kicker": "GUÁRDALA · 2 DÍAS POR SEMANA", "title": "Rutina mínima de fuerza",
    "items": [["Sentadilla goblet", "2 × 8-15", "GYM"], ["Lagartijas", "2 × casi al fallo", "CAL"],
              ["Remo invertido", "2 × 8-15", "CAL"], ["Hip thrust o puente", "2 × 8-15", "GYM"],
              ["Plancha", "2 × 30-45 s", "CAL"]],
    "note": "2 series × 2 días = 4 series por músculo a la semana. Descansa 1-2 min."},
   {"type": "text", "kicker": "PARA PROGRESAR", "title": "Sube reps, después *carga*",
    "body": "Termina cada serie a 1-3 repeticiones del fallo. Cuando pases de 15, usa más peso o una versión más difícil."},
   {"type": "text", "kicker": "AHORRA TIEMPO", "title": "Hazla en *superseries*",
    "body": "Alternar dos ejercicios sin descanso reduce el tiempo casi a la mitad manteniendo el volumen (Iversen et al., 2021)."},
   {"type": "cite", "refs": [R_IVERSEN, R_MOMMA]},
   HOST("flex", "Guárdala y empieza *esta semana*", "Comenta qué día la vas a hacer.", expr="wow"),
  ]},

 # ------------------------------------------------------------------ MIÉ 30 · TOP 5
 {
  "slug": "34_top5_progresar_sin_pesas",
  "scenes": [
   {"type": "hook2", "title": "Top 5 formas de progresar *sin pesas*",
    "body": "Del cinco al uno, con estudios"},
   HOST("wave", "¿Ya te estancaste en *calistenia*?", "Estas cinco formas de progresar tienen estudios.", kicker="TOP 5"),
   {"type": "rank", "n": 5, "title": "Agrega *ligas*",
    "body": "En 8 ensayos, entrenar con bandas elásticas dio ganancias de fuerza similares a pesas y máquinas (Lopes et al., 2019)."},
   {"type": "rank", "n": 4, "title": "Pasa a *una pierna*",
    "body": "La sentadilla búlgara dio ganancias de fuerza, velocidad y cambio de dirección parecidas a la sentadilla con barra (Speirs et al., 2016)."},
   {"type": "rank", "n": 3, "title": "Sube *repeticiones*",
    "body": "Sumar reps con la misma carga hizo crecer el músculo de forma similar a subir el peso (Plotkin et al., 2022)."},
   {"type": "rank", "n": 2, "title": "Suma *series*, con límite",
    "body": "Más series semanales dieron más músculo, pero cada serie extra aporta un poco menos (Pelland et al., 2026)."},
   {"type": "rank", "n": 1, "title": "Acércate al *fallo*",
    "body": "Para el músculo, terminar las series más cerca del fallo dio más crecimiento (Robinson et al., 2024)."},
   HOST("present", "Lo que importa es el *esfuerzo*",
        "Con ligas, a una pierna o con más reps: llega cerca del fallo.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Lopes JSS, Machado AF, Micheletti JK, et al. SAGE Open Med. 2019;7:2050312119831116. doi:10.1177/2050312119831116",
     "Speirs DE, Bennett MA, Finn CV, Turner AP. J Strength Cond Res. 2016;30(2):386-392. doi:10.1519/JSC.0000000000001096",
     "Plotkin D, Coleman M, Van Every D, et al. PeerJ. 2022;10:e14142. doi:10.7717/peerj.14142",
     "Pelland JC, Remmert JF, Robinson ZP, et al. Sports Med. 2026;56(2):481-505. doi:10.1007/s40279-025-02344-w",
     "Robinson ZP, Pelland JC, Remmert JF, et al. Sports Med. 2024;54(9):2209-2231. doi:10.1007/s40279-024-02069-2"]},
   HOST("thumbs", "¿Cuál vas a *probar*?", "Comenta y sígueme para más ciencia del fierro.", expr="wink"),
  ]},

 # ------------------------------------------------------------------ JUE 31 · EXPLICATIVO
 {
  "slug": "35_alcohol_y_ganancias",
  "scenes": [
   HOST("wave", "¿Brindar en Año Nuevo arruina tus *ganancias*?",
        "Un estudio midió qué le pasa a tu músculo si tomas después de entrenar.", kicker="ALCOHOL"),
   {"type": "text", "kicker": "EL ESTUDIO", "title": "Parr et al., 2014",
    "body": "8 hombres activos entrenaron pesas y cardio, y después tomaron 1.5 g de alcohol por kilo: unos 12 tragos en 3 horas."},
   {"type": "bars", "kicker": "RESULTADO", "title": "Construcción de músculo vs tomar solo proteína",
    "unit": "%", "dec": 0,
    "bars": [["Alcohol + proteína", -24, "25 g de proteína × 2", "muted"], ["Alcohol sin proteína", -37, "solo carbohidratos", "red"]],
    "note": "Síntesis de proteína muscular en las horas después de entrenar."},
   {"type": "text", "kicker": "LO BUENO", "title": "La proteína *amortiguó* el golpe",
    "body": "Tomar con proteína bajó menos la síntesis muscular, aunque no la dejó como sin alcohol."},
   {"type": "text", "kicker": "OTRA REVISIÓN", "title": "La fuerza, *casi igual*",
    "body": "En 12 estudios, el alcohol después de entrenar casi no cambió la fuerza ni la potencia, pero bajó la testosterona y la síntesis de proteína (Lakićević, 2019)."},
   {"type": "text", "kicker": "LIMITACIONES", "title": "Fue una dosis *enorme*",
    "body": "Solo 8 participantes y una sola sesión. No sabemos el efecto de una o dos copas, ni de tomar de vez en cuando."},
   HOST("present", "Si brindas, *come proteína*",
        "Y que la fiesta no sea justo después de tu entrenamiento más fuerte.", kicker="QUÉ HACER"),
   {"type": "cite", "refs": [
     "Parr EB, Camera DM, Areta JL, et al. Alcohol ingestion impairs maximal post-exercise rates of myofibrillar protein synthesis following a single bout of concurrent training. PLoS One. 2014;9(2):e88384. doi:10.1371/journal.pone.0088384",
     "Lakićević N. The effects of alcohol consumption on recovery following resistance exercise: a systematic review. J Funct Morphol Kinesiol. 2019;4(3):41. doi:10.3390/jfmk4030041"]},
   CTA_SIGUE,
  ]},

 # ------------------------------------------------------------------ VIE 1 · ¿CUÁL GANA?
 {
  "slug": "36_cual_gana_dudas_gym",
  "scenes": [
   {"type": "hook2", "title": "*¿Cuál gana?* 3 dudas del gym para empezar 2027",
    "body": "Responde antes de que acabe la cuenta"},
   HOST("wave", "Pon a prueba tu *ciencia*", "Elige antes del tres, dos, uno.", kicker="RETO"),
   {"type": "versus", "title": "Para ganar FUERZA",
    "a": ["Mañana", "Entrenar temprano"], "b": ["Tarde", "Entrenar en la tarde"],
    "winner": "tie", "body": "Sin diferencia clara entre mañana y tarde. Ayuda que te evalúes a la misma hora a la que entrenas (Bruggisser et al., 2023)."},
   {"type": "versus", "title": "Para crecer el GLÚTEO",
    "a": ["Sentadilla profunda", "Rango completo"], "b": ["Media sentadilla", "Rango parcial"],
    "winner": "a", "body": "La profunda hizo crecer más el glúteo: 6.7% vs 2.2% en 10 semanas. El cuádriceps creció igual (Kubo et al., 2019)."},
   {"type": "versus", "title": "Para ganar MÚSCULO",
    "a": ["Bajada lenta", "3 a 6 segundos"], "b": ["Bajada normal", "1 a 2 segundos"],
    "winner": "tie", "body": "Sin diferencia práctica en el crecimiento, aunque con pocos estudios y certeza baja (Amdi & King, 2025)."},
   {"type": "text", "kicker": "¿CUÁNTAS ACERTASTE?", "title": "Déjalo en *comentarios*",
    "body": "0-1: te faltaba ciencia. 2: vas bien. 3/3: ya eres del Fierro."},
   HOST("present", "Entrena a la hora que *puedas cumplir*",
        "Baja profundo y a un ritmo controlado, sin obsesionarte con los segundos.", kicker="CONCLUSIÓN"),
   {"type": "cite", "refs": [
     "Bruggisser F, Knaier R, Roth R, Wang W, Qian J, Scheer FAJL. Best time of day for strength and endurance training to improve health and performance? A systematic review with meta-analysis. Sports Med Open. 2023;9:34. doi:10.1186/s40798-023-00577-5",
     "Kubo K, Ikebukuro T, Yata H. Effects of squat training with different depths on lower limb muscle volumes. Eur J Appl Physiol. 2019;119:1933-1942. doi:10.1007/s00421-019-04181-y",
     "Amdi CH, King A. The effect of eccentric phase duration on maximal strength, muscle hypertrophy and countermovement jump height: a systematic review and meta-analysis. J Sports Sci. 2025;43(20):2447-2464. doi:10.1080/02640414.2025.2535198"]},
   CTA_SIGUE,
  ]},
]
