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
