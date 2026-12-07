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

Tipos de video para alternar cada semana: explicativo de un estudio, mitos (5x `myth`),
¿Cuál gana? (4x `versus`), ranking Top 5 (`rank` + `stat`), rutina (`list`).
- `demo`: demostración animada de un ejercicio con el avatar musculoso de la marca (`herramientas/avatar.py`:
  camiseta con logo Fe, shorts, tenis; el músculo trabajado se resalta en lima y pulsa con la contracción;
  la escena muestra "TRABAJA: …"). Músculos por ejercicio en `MUSCLES` de ejercicios.py. Campos: `ex` (clave de
  `herramientas/ejercicios.py`: sentadilla, dominada, fondos, muscle_up, front_lever, hspu, etc.),
  `title` opcional, `dose`, `tag` ("CAL"/"GYM"), `tip`, `dur`. Si el título contiene "lastrad" se dibuja un disco.
  Para un ejercicio nuevo, agrega sus poses en `EX` de ejercicios.py (con `facing` correcto), corre
  `check_anatomy()` (debe devolver lista vacía) y revisa una tira de 5 fases del movimiento.

Serie "Rutina semanal por nivel": `guiones/niveles.py` → `niveles/` (programada en Buffer, un nivel por domingo).

## El personaje del canal (narrador)

`herramientas/host.py`: el personaje de Ciencia del Fierro de frente (medio cuerpo, camiseta con el logo Fe,
mismos colores que el avatar de las demostraciones). Escena `host`: globo de diálogo con `kicker`, `title`, `body`
y el personaje que habla (mueve la boca), parpadea y hace un gesto:
- `pose`: "wave" (saluda; ideal para abrir), "present" (palma abierta hacia el texto), "hips" (manos en la cintura),
  "thumbs" (pulgar arriba), "flex" (doble bíceps; ideal para el CTA).
- `expr`: "smile" (por defecto), "wow" (sorpresa; para datos impactantes o CTA), "wink" (guiño).
- `talk`: segundos que habla (por defecto se calcula con el texto).
Úsalo como narrador en algunos planos de cada video (apertura, explicación de reglas o conclusiones, cierre),
no en todas las escenas. `perfil_personaje.png` es la foto de perfil alternativa con el personaje.
