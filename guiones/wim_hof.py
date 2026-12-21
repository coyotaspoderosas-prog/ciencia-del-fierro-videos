# Wim Hof y su método: qué encontraron los estudios (cifras verificadas en las fuentes, dic. 2026)
#
# Kox 2014 (PNAS): 12 entrenados 10 días vs 12 controles, endotoxina 2 ng/kg; IL-10 +194 %, TNF-α −53 %,
#   IL-6 −57 %, IL-8 −51 %, síntomas −56 % (hombres jóvenes sanos).
# Zwaag 2022 (Psychosom Med): 48 hombres en 4 grupos de 12; el frío solo no modificó la respuesta inflamatoria;
#   la respiración sí; la combinación fue la más potente (IL-10 +44 %, TNF −32 %, IL-6 −35 %, IL-8 −30 %).
# Citherlet 2021 (Front Sports Act Living): 15 corredores; una sesión no mejoró sprints repetidos.
# Ketelhut 2023 (Sci Rep): 42 hombres jóvenes, 15 días; sin efecto en presión, VFC ni estrés vs control.
# Fincham 2024 (Sci Rep): 200 adultos, cegado, 3 semanas de respiración rápida con retenciones vs placebo: sin diferencias.
# King 2025 (Sci Rep): 404 adultos, 29 días, vs meditación; más energía y claridad justo después de practicar;
#   autorreporte, los participantes sabían su grupo.
# Almahayni & Hammond 2024 (PLoS One): 8 ensayos, todos con alto riesgo de sesgo; posible efecto antiinflamatorio,
#   rendimiento con resultados mixtos.
# Seguridad (wimhofmethod.com): no practicar la respiración en el agua, en la regadera ni manejando.

REFS = [
    "Kox M, et al. Proc Natl Acad Sci USA. 2014;111(20):7379-7384. doi:10.1073/pnas.1322174111",
    "Zwaag J, et al. Psychosom Med. 2022;84(4):457-467. doi:10.1097/PSY.0000000000001065",
    "Citherlet T, et al. Front Sports Act Living. 2021;3:700757. doi:10.3389/fspor.2021.700757",
    "Ketelhut S, et al. Sci Rep. 2023;13:17517. doi:10.1038/s41598-023-44902-0",
    "Fincham GW, et al. Sci Rep. 2024;14:16893. doi:10.1038/s41598-024-64254-7",
    "King J, et al. Sci Rep. 2025;15:43879. doi:10.1038/s41598-025-29187-9",
    "Almahayni O, Hammond L. PLoS One. 2024;19(3):e0286933. doi:10.1371/journal.pone.0286933",
]

VIDEOS = [
 {
  "slug": "29_wim_hof_ciencia",
  "scenes": [
   {"type": "host", "pose": "wave", "expr": "wow", "kicker": "EL HOMBRE DE HIELO",
    "say": "¿Puedes controlar tu sistema inmune respirando? Wim Hof dice que sí. Esto encontró la ciencia."},
   {"type": "text", "kicker": "EL MÉTODO WIM HOF", "title": "3 *pilares*",
    "body": "Respiración: unas 30 respiraciones profundas y luego retener el aire. Frío: duchas o baños helados. Compromiso: práctica diaria y meditación."},
   {"type": "host", "pose": "present", "kicker": "EL ESTUDIO MÁS FAMOSO",
    "say": "En 2014, 12 hombres entrenaron su método durante 10 días. Luego, a ellos y a 12 sin entrenar, les inyectaron una toxina bacteriana que provoca síntomas de gripe (Kox et al., 2014)."},
   {"type": "stat", "kicker": "RESULTADO", "title": "Más señal *antiinflamatoria*",
    "value": 194, "dec": 0, "prefix": "+", "unit": "% IL-10",
    "body": "Los entrenados liberaron más adrenalina y su interleucina 10 fue 194% mayor que la del grupo sin entrenar (Kox et al., 2014)."},
   {"type": "bars", "kicker": "Y MENOS INFLAMACIÓN", "title": "Reducción frente al grupo sin entrenar",
    "unit": "%", "dec": 0,
    "bars": [["TNF-α", -53, "proinflamatoria"], ["IL-6", -57, "proinflamatoria"], ["IL-8", -51, "proinflamatoria"],
             ["Síntomas de gripe", -56, "escala 0-25"]],
    "note": "12 hombres jóvenes y sanos por grupo (Kox et al., 2014)."},
   {"type": "versus", "title": "¿Qué hizo el efecto?",
    "a": ["Solo frío", "Entrenamiento en frío"], "b": ["Solo respiración", "Hiperventilación cíclica"],
    "winner": "b",
    "body": "En 48 hombres, el frío solo no cambió la inflamación; la respiración sí, y con frío fue lo más potente (Zwaag et al., 2022)."},
   {"type": "myth", "myth": "Te hace rendir más en sprints",
    "reality": "Una sesión antes de sprints repetidos no mejoró el rendimiento de 15 corredores (Citherlet et al., 2021)."},
   {"type": "myth", "myth": "En 2 semanas baja tu presión y tu estrés",
    "reality": "En 42 hombres jóvenes, 15 días de práctica no cambiaron presión, variabilidad cardiaca ni estrés frente al control (Ketelhut et al., 2023)."},
   {"type": "myth", "myth": "Respirar así quita la ansiedad",
    "reality": "En un ensayo cegado con 200 adultos, 3 semanas de respiración rápida con retenciones no superaron al placebo (Fincham et al., 2024)."},
   {"type": "host", "pose": "hips", "kicker": "EL ESTUDIO MÁS GRANDE",
    "say": "En 2025, con 404 adultos durante 29 días, el método dio más energía y claridad justo después de practicar que la meditación. Pero fue autorreportado y cada quien sabía qué practicaba (King et al., 2025)."},
   {"type": "text", "kicker": "LA REVISIÓN SISTEMÁTICA", "title": "Prometedor, pero con *poca evidencia*",
    "body": "8 ensayos, muestras pequeñas y alto riesgo de sesgo. Posible efecto antiinflamatorio; en rendimiento, resultados mixtos (Almahayni & Hammond, 2024)."},
   {"type": "host", "pose": "present", "kicker": "OJO: SEGURIDAD",
    "say": "Si lo pruebas, nunca hagas la respiración en el agua, en la regadera ni manejando. Puedes desmayarte sin aviso."},
   {"type": "host", "pose": "thumbs", "expr": "wink", "kicker": "MI CONCLUSIÓN",
    "say": "La respiración sí mueve tu adrenalina y tu inflamación en el laboratorio. Para salud y rendimiento, todavía faltan mejores estudios."},
   {"type": "cite", "refs": REFS},
   {"type": "host", "pose": "flex", "expr": "wow", "kicker": "SÍGUEME",
    "say": "Sígueme para más ciencia del fierro. ¿Ya probaste los baños de hielo? Te leo en comentarios."},
  ]},
]
