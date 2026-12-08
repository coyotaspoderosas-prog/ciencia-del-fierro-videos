# Serie "Rutina semanal por nivel" (1 video por nivel). Narra el personaje del canal (escenas host).
# Rutinas diseñadas a partir de la evidencia (frecuencia, volumen, cercanía al fallo, descanso);
# no son el protocolo exacto de un estudio.

REFS = [
    "Schoenfeld BJ, Ogborn D, Krieger JW. Sports Med. 2016;46(11):1689-1697. doi:10.1007/s40279-016-0543-8",
    "Pelland JC, et al. Sports Med. 2026;56(2):481-505. doi:10.1007/s40279-025-02344-w",
    "Robinson ZP, et al. Sports Med. 2024;54(9).",
    "Singer A, et al. Front Sports Act Living. 2024;6:1429789. doi:10.3389/fspor.2024.1429789",
]

def E(ex, dose, tag, tip, title=None):
    return dict(ex=ex, dose=dose, tag=tag, tip=tip, title=title)

def demos(days):
    """days = [(kicker_dia, [E,...]), ...] -> escenas demo (cada ejercicio una vez)."""
    out, seen = [], set()
    for day, exs in days:
        for i, e in enumerate(exs):
            key = (e["ex"], e["title"])
            if key in seen:
                continue
            seen.add(key)
            out.append({"type": "demo", "kicker": f"{day} · {i + 1}/{len(exs)}", "ex": e["ex"], "title": e["title"],
                        "dose": e["dose"], "tag": e["tag"], "tip": e["tip"], "dur": 3.4})
    return out

def video(slug, nivel_n, nivel, perfil, reglas, days, resumen, progreso, cta):
    return {"slug": slug + "_v6", "scenes": [
        {"type": "host", "pose": "wave", "kicker": f"NIVEL {nivel_n} DE 4",
         "title": f"Rutina semanal: *nivel {nivel}*", "body": "Calistenia + gym, armada con meta-análisis."},
        {"type": "host", "pose": "present", "kicker": "¿ES TU NIVEL?", "title": perfil[0], "body": perfil[1]},
        {"type": "host", "pose": "hips", "kicker": "LAS REGLAS DE ESTE NIVEL", "title": reglas[0], "body": reglas[1]},
        *demos(days),
        {"type": "host", "pose": "thumbs", "expr": "wink", "kicker": "TU SEMANA", "title": "Guárdalo para *no perderte*", "body": resumen},
        {"type": "host", "pose": "present", "kicker": "SUBE DE NIVEL CUANDO…", "title": progreso[0], "body": progreso[1]},
        {"type": "cite", "refs": REFS},
        {"type": "host", "pose": "flex", "expr": "wow", "title": cta[0], "body": cta[1], "talk": 2.6},
    ]}


# ------------------------------------------------------------ NIVEL 1
P1 = [("LUN · MIÉ · VIE", [
    E("sentadilla_goblet", "2 × 10-12", "GYM", "Pecho arriba; baja hasta donde controles la técnica."),
    E("lagartija", "2 × 6-15", "CAL", "¿No salen 6? Apoya las manos en una banca."),
    E("jalon", "2 × 10-12", "GYM", "Lleva la barra al pecho sin balancearte."),
    E("remo_invertido", "2 × 8-12", "CAL", "Cuerpo recto. Más vertical = más fácil."),
    E("puente", "2 × 12-15", "CAL", "Aprieta glúteos arriba 1 segundo."),
    E("plancha", "2 × 20-40 s", "CAL", "Línea recta de hombros a talones."),
])]

# ------------------------------------------------------------ NIVEL 2
P2 = [
    ("LUNES · TORSO A", [
        E("dominada", "3 × 6-10", "CAL", "Baja hasta estirar los brazos por completo."),
        E("press_banca", "3 × 6-10", "GYM", "Escápulas juntas; la barra toca el pecho."),
        E("remo_barra", "3 × 8-12", "GYM", "Espalda neutra; jala la barra al ombligo."),
        E("fondos", "3 × 8-12", "CAL", "Baja hasta que el hombro pase el codo."),
        E("curl", "2 × 10-15", "GYM", "Codos quietos pegados al cuerpo."),
        E("ext_triceps", "2 × 10-15", "GYM", "Baja detrás de la cabeza: más estiramiento."),
    ]),
    ("MARTES · PIERNA A", [
        E("sentadilla", "3 × 6-10", "GYM", "Rodillas siguen la línea de los pies."),
        E("pmr", "3 × 8-10", "GYM", "Cadera atrás; siente el estiramiento femoral."),
        E("bulgara", "3 × 8-12", "CAL", "Baja profundo con el pie delantero lejos."),
        E("curl_femoral", "3 × 10-15", "GYM", "Controla la bajada, sin rebotar."),
        E("pantorrilla", "3 × 10-15", "CAL", "Baja el talón por debajo del escalón."),
    ]),
    ("JUEVES · TORSO B", [
        E("press_militar", "3 × 6-10", "GYM", "Glúteos apretados; no arquees la espalda."),
        E("dominada", "3 × 6-10", "CAL", "Palmas hacia ti: más trabajo de bíceps.", "Dominada supina"),
        E("lagartija_deficit", "3 × 8-15", "CAL", "Manos elevadas: el pecho baja más."),
        E("remo_invertido", "3 × 8-12", "CAL", "Pies elevados si ya es fácil."),
        E("elev_laterales", "3 × 12-20", "GYM", "Sube hasta la altura de los hombros."),
        E("curl", "2 × 10-15", "GYM", "Agarre neutro, como un martillo.", "Curl martillo"),
    ]),
    ("VIERNES · PIERNA B", [
        E("prensa", "3 × 8-12", "GYM", "Baja hasta que la cadera casi se despegue."),
        E("hip_thrust", "3 × 8-12", "GYM", "Mentón abajo; sube la cadera en línea."),
        E("pistol", "3 × 6-10", "CAL", "Apóyate en un poste hasta dominarla.", "Pistol asistida"),
        E("nordico", "3 × 4-8", "CAL", "Baja lento; usa las manos para volver."),
        E("ext_cuadriceps", "2 × 12-15", "GYM", "Sube completo y aguanta 1 segundo."),
    ]),
]

# ------------------------------------------------------------ NIVEL 3
P3 = [
    ("LUNES · EMPUJE", [
        E("press_banca", "4 × 6-8", "GYM", "Busca subir peso cada 1-2 semanas."),
        E("fondos", "3 × 6-10", "CAL", "Cuelga discos de un cinturón.", "Fondos lastrados"),
        E("press_militar", "3 × 6-10", "GYM", "Termina con la barra sobre la nuca."),
        E("elev_laterales", "4 × 12-20", "GYM", "Lento; sin impulso del torso."),
        E("ext_triceps", "3 × 10-15", "GYM", "Estira por completo atrás de la cabeza."),
    ]),
    ("MARTES · TIRÓN", [
        E("dominada", "4 × 5-8", "CAL", "Añade peso cuando hagas 8 limpias.", "Dominada lastrada"),
        E("remo_barra", "4 × 8-10", "GYM", "Pausa de 1 s con la barra en el ombligo."),
        E("remo_invertido", "3 × 10-15", "CAL", "Pies elevados y pausa arriba."),
        E("curl", "3 × 10-12", "GYM", "Baja en 2-3 segundos."),
    ]),
    ("MIÉRCOLES · PIERNA A", [
        E("sentadilla", "4 × 5-8", "GYM", "Profundidad constante en cada repetición."),
        E("pmr", "3 × 8-10", "GYM", "Barra pegada a las piernas todo el recorrido."),
        E("bulgara", "3 × 8-12", "CAL", "Añade mancuernas cuando pases de 12."),
        E("nordico", "3 × 5-8", "CAL", "Intenta controlar más rango cada semana."),
        E("pantorrilla", "4 × 10-15", "CAL", "Pausa de 2 s abajo, estirado."),
    ]),
    ("VIERNES · TORSO", [
        E("hspu", "3 × 5-8", "CAL", "Contra la pared; cabeza a un cojín.", "Flexión en pino"),
        E("dominada", "3 × 8-10", "CAL", "Palmas hacia ti, rango completo.", "Dominada supina"),
        E("lagartija_deficit", "3 × 10-15", "CAL", "Con chaleco o disco en la espalda."),
        E("jalon", "3 × 10-12", "GYM", "Estira arriba, junta escápulas abajo."),
    ]),
    ("SÁBADO · PIERNA B", [
        E("prensa", "3 × 8-12", "GYM", "Pies a la altura de la cadera."),
        E("hip_thrust", "4 × 8-12", "GYM", "Pausa de 1 s arriba."),
        E("pistol", "3 × 5-8", "CAL", "Sin apoyo; baja controlando."),
        E("curl_femoral", "3 × 10-15", "GYM", "Rango completo, sin despegar la cadera."),
        E("ext_cuadriceps", "3 × 12-15", "GYM", "Última serie cerca del fallo."),
    ]),
]

# ------------------------------------------------------------ NIVEL 4
P4 = [
    ("LUN Y JUE · EMPUJE", [
        E("press_banca", "4 × 4-6", "GYM", "Pesado; deja 1-2 repeticiones en reserva."),
        E("hspu", "4 × 4-8", "CAL", "Avanza hacia sin pared o en paralelas.", "Flexión en pino"),
        E("fondos", "4 × 6-8", "CAL", "Cinturón con disco; rango completo.", "Fondos lastrados"),
        E("elev_laterales", "4 × 12-20", "GYM", "Hasta el fallo en la última serie."),
        E("ext_triceps", "3 × 10-15", "GYM", "Estiramiento completo atrás."),
    ]),
    ("MAR Y VIE · TIRÓN", [
        E("muscle_up", "4 × 3-6", "CAL", "Jalón explosivo hacia la cadera."),
        E("dominada", "4 × 4-6", "CAL", "Carga alta, técnica estricta.", "Dominada lastrada"),
        E("front_lever", "4 × 8-15 s", "CAL", "Progresión: tuck, una pierna, completo.", "Front lever"),
        E("remo_barra", "4 × 6-10", "GYM", "Torso firme, sin tirón de espalda baja."),
        E("curl", "3 × 8-12", "GYM", "Bajada lenta de 3 segundos."),
    ]),
    ("MIÉ Y SÁB · PIERNA", [
        E("sentadilla", "5 × 4-6", "GYM", "Calienta en rampa antes de las series efectivas."),
        E("peso_muerto", "3 × 3-5", "GYM", "Barra desde el piso, espalda neutra."),
        E("bulgara", "3 × 8-10", "CAL", "Con mancuernas pesadas."),
        E("nordico", "3 × 4-8", "CAL", "Rango completo y controlado."),
        E("pantorrilla", "4 × 10-15", "CAL", "Con peso en una mano."),
    ]),
]

VIDEOS = [
    video("11_rutina_nivel1_principiante", 1, "principiante",
          ("Menos de *6 meses* entrenando", "Guía orientativa: si apenas empiezas o vuelves después de mucho tiempo, este es tu punto de partida."),
          ("Cuerpo completo *3 días*", "Cada músculo 3 veces por semana (Schoenfeld et al., 2016). 2 series, deja 2-3 repeticiones en reserva y descansa más de 60 s."),
          P1,
          "Lunes, miércoles y viernes: la misma rutina de cuerpo completo. Martes, jueves y fin de semana: descanso o caminar.",
          ("Llevas *3-6 meses* progresando", "Y la rutina ya no te cuesta: haces 5 dominadas o más y más de 20 lagartijas seguidas."),
          ("Nivel 2 *el próximo domingo*", "Sígueme para no perderte la serie completa: 4 niveles, una semana cada uno.")),
    video("12_rutina_nivel2_intermedio", 2, "intermedio",
          ("De *6 meses a 2 años*", "Guía orientativa: haces 5 dominadas o más y más de 20 lagartijas, y ya dominas la técnica básica."),
          ("Torso y pierna, *4 días*", "Cada músculo 2 veces por semana (Schoenfeld et al., 2016). 3 series, a 1-2 repeticiones del fallo (Robinson et al., 2024)."),
          P2,
          "Lunes torso A, martes pierna A, jueves torso B, viernes pierna B. Miércoles y fin de semana: descanso.",
          ("Haces *dominadas con peso*", "Y llevas 2 años o más progresando con constancia. Si te estancas aquí, primero sube 1 serie por músculo."),
          ("Nivel 3 *el próximo domingo*", "Sígueme para no perderte la serie completa: 4 niveles, una semana cada uno.")),
    video("13_rutina_nivel3_avanzado", 3, "avanzado",
          ("De *2 a 4 años*", "Guía orientativa: haces dominadas y fondos con peso extra y ya dominas la técnica de los básicos."),
          ("*5 días* con más volumen", "Más series semanales dan más músculo, pero cada serie extra aporta menos (Pelland et al., 2026). 3-4 series, a 0-2 repeticiones del fallo."),
          P3,
          "Lunes empuje, martes tirón, miércoles pierna A, viernes torso, sábado pierna B. Jueves y domingo: descanso.",
          ("Dominas los *skills*", "Muscle-up y progresiones de front lever, con 4 años o más entrenando y progresando."),
          ("Nivel 4 *el próximo domingo*", "El último nivel de la serie. Sígueme para no perdértelo.")),
    video("14_rutina_nivel4_experto", 4, "experto",
          ("*4 años o más*", "Guía orientativa: haces muscle-ups, progresiones de front lever y cargas altas con técnica sólida."),
          ("*6 días*, empuje-tirón-pierna x2", "Cada músculo 2 veces por semana con volumen alto. Más series solo si te recuperas y sigues progresando: el beneficio de cada serie extra es menor (Pelland et al., 2026)."),
          P4,
          "Lunes y jueves empuje, martes y viernes tirón, miércoles y sábado pierna. Domingo: descanso total.",
          ("Escucha a tu *progreso*", "Si te estancas o no te recuperas, reduce series antes de sumar más. Cambia variantes cada 6-8 semanas."),
          ("Serie *completa*", "Los 4 niveles están en mi perfil. Comenta en qué nivel estás.")),
]
