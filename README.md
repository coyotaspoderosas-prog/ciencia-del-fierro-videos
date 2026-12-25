# ciencia-del-fierro-videos

Videos del canal de TikTok **Ciencia del Fierro** (calistenia y gym basados en evidencia).

- `loteN/`: videos .mp4 de cada lote semanal, más `captions.md`. Buffer los descarga desde
  `https://raw.githubusercontent.com/coyotaspoderosas-prog/ciencia-del-fierro-videos/main/loteN/<archivo>.mp4`
- `guiones/loteN.py`: guiones de cada lote (formato `VIDEOS = [...]`, ver `guiones/lote1.py`).
- `herramientas/render.py`: genera los videos 1080x1920 a partir de un guion.
  - Vista previa: `python3 herramientas/render.py guiones/loteN.py /tmp/prev preview`
  - Render final: `python3 herramientas/render.py guiones/loteN.py loteN full`
  - Requiere Pillow, ffmpeg y las fuentes Inter en `/usr/share/fonts/opentype/inter/`.
- `perfil_ciencia_del_fierro.png`: foto de perfil.

## Formatos de escena (`type`)

Clásicos: `hook`, `text`, `bars`, `curve`, `list`, `cite`, `cta`.
Nuevos, con animación y efectos de sonido (ver `guiones/formatos_nuevos.py`):
- `hook2`: gancho cinético, las palabras aparecen una por una.
- `myth`: MITO tachado en rojo → REALIDAD con el estudio (`myth`, `reality`).
- `versus`: "¿Cuál gana?", dos tarjetas, cuenta 3-2-1 y revelación (`a`, `b` = [título, subtítulo]; `winner` = "a" | "b" | "tie"; `body`).
- `rank`: número gigante #N con efecto de golpe (`n`, `title`, `body`).
- `stat`: cifra que se cuenta sola (`value`, `dec`, `unit`, `title`, `body`).

- `bars`: cada barra es `[etiqueta, valor, subtítulo]` o `[etiqueta, valor, subtítulo, color]` con color
  `"red"`, `"blue"`, `"muted"` (por defecto lima). Admite valores negativos (p. ej. tamaños del efecto): la barra
  crece con el valor absoluto y el número lleva su signo. `"plus": False` quita el "+" que se antepone cuando hay `unit`.

Tipos de video para alternar cada semana: explicativo de un estudio, mitos (5x `myth`),
¿Cuál gana? (4x `versus`), ranking Top 5 (`rank` + `stat`), rutina (`list`).
- `demo`: demostración animada de un ejercicio con el avatar musculoso de la marca (`herramientas/avatar.py`:
  camiseta con logo Fe, shorts, tenis; el músculo trabajado se resalta en lima y pulsa con la contracción;
  la escena muestra "TRABAJA: …"). Músculos por ejercicio en `MUSCLES` de ejercicios.py. Campos: `ex` (clave de
  `herramientas/ejercicios.py`: sentadilla, dominada, fondos, muscle_up, front_lever, hspu, etc.),
  `title` opcional, `dose`, `tag` ("CAL"/"GYM"), `tip`, `dur`. Si el título contiene "lastrad" se dibuja un disco.
  Para un ejercicio nuevo, agrega sus poses en `EX` de ejercicios.py (con `facing` correcto), corre
  `check_anatomy()` (debe devolver lista vacía) y revisa una tira de 5 fases del movimiento.
  - Lote 3 agregó ejercicios de movilidad, estiramiento y agilidad: `balanceo_brazos`, `balanceo_pierna`,
    `estocada_flexor`, `sentadilla_profunda`, `pike_pie`, `colgado`, `rodillas_altas`, `pogo`, `sentadilla_salto`,
    `zancada_salto`. Campo opcional `label` en `EX` para la etiqueta de la escena (por defecto "TRABAJA";
    "ESTIRA" para estiramientos, "MOVILIZA" para movilidad dinámica).
  - Importante: todos los keyframes de un ejercicio deben llevar las MISMAS claves (`blend` solo interpola las
    claves del primer keyframe de cada tramo); si una clave falta en un keyframe, el movimiento salta.
- `list`: si el nombre de un ejercicio choca con la dosis, el nombre se achica solo.
- `curve`: formas `log`, `plateau`, `dual` y `pausa` (lote 4: línea gris = entrenar sin parar; línea lima = pausa
  sombreada, caída y recuperación rápida). Son esquemas: usa `kicker` "ESQUEMA ILUSTRATIVO" y una `note` que lo diga.
- `stat`: `prefix` opcional antes del número (p. ej. `"prefix": "30-"` con `value` 60 muestra "30-60").
- Voz: `PRONUNCIA` incluye "foam roller", "PNF" y "pike".

Serie "Rutina semanal por nivel": `guiones/niveles.py` → `niveles/` (programada en Buffer, un nivel por domingo).

## El personaje del canal (narrador)

Estilo: ilustración vectorial semirrealista (sombras por planos, luces suaves, contorno café, luz de borde lima).
- `herramientas/personaje.py`: el personaje de frente, armado con piezas pre-dibujadas (cabeza, ojos, bocas,
  cuerpo por pose) que se animan encima: respira, parpadea, mueve la boca al hablar, inclina un poco la cabeza
  y en "wave" mueve la mano. `paste_host(im, t, origen, k, pose, expr, level=nivel_de_voz)`; `backdrop_layer()` es el
  set de gimnasio desenfocado. Para revisar poses: `python3 herramientas/personaje.py /tmp/poses.png`.
- `herramientas/cuerpo.py`: el cuerpo es UNA sola pieza: campos de distancia unidos suavemente (cuello,
  trapecios, torso, deltoides, brazo, antebrazo, mano) y luz calculada con las normales del mapa de alturas.
  Contorno sólo en la silueta y donde un brazo pasa por delante. Proporciones realistas (brazo 400, antebrazo
  350 con cabeza ≈ 370). Cuerpo completo: camiseta hasta la cadera, short con franja lima, piernas y tenis
  (suela lima), de pie con sombra en el piso. Poses en `ARM_POSES`; se dibuja a escala 0.5 en la escena `host`
  para que se vea de la cabeza a los pies (render.py: HOST_K, HOST_TOP). `SC` = resolución del sprite.
- `herramientas/cara.py`: rostro, orejas y cabello con la misma luz por normales (volúmenes de frente, cejas,
  pómulos, nariz, labios, mentón). Ojos, cejas y bocas se pintan encima (personaje.py).
- `herramientas/ilustra.py`: utilidades de dibujo (splines, máscaras, sombreado, contornos).
- `herramientas/avatar.py` (demostraciones de ejercicios) usa el mismo tono de piel y cabeza con copete; cada
  miembro se dibuja de una sola pieza (`Painter.begin()/end()`: sin contornos internos, volumen y un contorno
  exterior que se desvanece en la unión con el cuerpo). No dibujar articulaciones como bolas sueltas.
- `herramientas/retrato.py`: genera `perfil_personaje.png` (foto de perfil con el personaje).
- `herramientas/host.py` es la versión anterior (plana); ya no se usa.

Escena `host`: el narrador de frente; SIN globo de diálogo. Su texto (`title` + `body`, o `say` si se quiere
otro texto hablado) lo lee una voz sintética masculina en español latino y aparece como subtítulos estilo TikTok
(blanco con borde negro, la palabra que se dice en lima). La boca se mueve con la voz y la música baja mientras
habla. `kicker` queda como etiqueta pequeña arriba; las citas entre paréntesis (Autor et al., año) no se leen:
se muestran como "Fuente: …" bajo la etiqueta. La duración de la escena sale de la voz.
- Voz: `herramientas/voz.py` (Kokoro, voz "em_alex", pronunciación "es-419"); modelos en `modelos/voz/`.
  Antes de renderizar: `pip install --break-system-packages kokoro-onnx soundfile`. Palabras en inglés o
  símbolos se leen con `PRONUNCIA` / `hablado()` (2-3 → "2 a 3", 60 s → "60 segundos", gym → "yim").
- La voz oficial de TikTok sólo se puede poner dentro de la app; los videos ya llevan esta voz integrada.
- `pose`: "wave" (saluda; ideal para abrir), "present" (palma abierta), "hips" (manos en la cintura),
  "thumbs" (👍), "flex" (doble bíceps; ideal para el CTA).
- `expr`: "smile" (por defecto), "wow" (sorpresa; para datos impactantes o CTA), "wink" (guiño).
- `say` (opcional): texto que dice la voz si debe ser distinto de `title` + `body`.
Reglas: nunca dibujar gestos de mano que puedan leerse como ofensivos (por ejemplo un solo dedo levantado);
para señalar usa la palma abierta. Úsalo como narrador en algunos planos de cada video (apertura, reglas o
conclusiones, cierre), no en todas las escenas.
