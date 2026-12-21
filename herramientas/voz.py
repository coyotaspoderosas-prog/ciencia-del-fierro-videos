"""Voz del narrador: texto a voz en español latino (Kokoro, modelo local) + tiempos para subtítulos.

- El modelo está en modelos/voz/ (kokoro-v1.0.int8.onnx y voices-v1.0.bin) y necesita `pip install kokoro-onnx`.
- Voz masculina "em_alex", pronunciación latinoamericana (espeak "es-419").
- Cada oración se sintetiza por separado: así se conocen sus tiempos exactos; dentro de la oración, el tiempo de
  cada palabra se reparte según su largo hablado (para resaltar la palabra que se dice).
- Las citas entre paréntesis (Autor et al., año) no se leen: se muestran como fuente pequeña en pantalla.
- Resultado en caché (voz_cache/) por texto, voz y velocidad.
"""
import hashlib
import json
import os
import re
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELOS = os.environ.get("VOZ_MODELOS", os.path.join(ROOT, "modelos", "voz"))
CACHE = os.path.join(ROOT, "voz_cache")
VOICE, SPEED, LANG, SR = "em_alex", 1.1, "es-419", 24000
GAP = 0.14            # silencio entre oraciones (s)

_k = None


def _kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(MODELOS, "kokoro-v1.0.int8.onnx"), os.path.join(MODELOS, "voices-v1.0.bin"))
    return _k


# ------------------------------------------------------------------------------------------ texto
CITA = re.compile(r"\s*\(([^()]*\d{4}[^()]*)\)")
PRONUNCIA = [  # palabras en inglés o símbolos → cómo debe sonar en español
    (r"\bWim Hof\b", "Uim Jof"), (r"\bsprints?\b", "esprints"),
    (r"muscle[- ]ups?", "másel ap"), (r"front lever", "front líver"), (r"\bskills?\b", "skils"),
    (r"\bgym\b", "yim"), (r"\bmeta-análisis\b", "meta análisis"), (r"\bvs\.?\b", "contra"),
    (r"\bet al\.?", "y colaboradores"), (r"\bkg\b", "kilos"), (r"\bmin\b", "minutos"), (r"\b1RM\b", "una repetición máxima"),
    (r"foam roller", "fom róler"), (r"\bPNF\b", "pe ene efe"), (r"\bpike\b", "paik"),
]


def limpiar(texto):
    """Texto para mostrar: sin marcas de acento (*) ni citas; devuelve (texto, [citas])."""
    texto = texto.replace("*", "")
    citas = [c.strip() for c in CITA.findall(texto)]
    texto = CITA.sub("", texto)
    texto = re.sub(r"\s+([.,;:!?])", r"\1", texto)
    return re.sub(r"\s+", " ", texto).strip(), citas


def hablado(texto):
    """Cómo se lee en voz alta una oración ya limpia."""
    t = texto
    for pat, rep in PRONUNCIA:
        t = re.sub(pat, rep, t, flags=re.I)
    t = re.sub(r"(\d+)\s*-\s*(\d+)", r"\1 a \2", t)          # 2-3 → 2 a 3
    t = re.sub(r"(\d+)\s*s\b", r"\1 segundos", t)
    t = re.sub(r"\bx\s*(\d+)", r", \1 veces", t)
    t = re.sub(r"(\d+)\s*%", r"\1 por ciento", t)
    t = t.replace("+", " más ").replace("…", ".")
    t = re.sub(r"(?<=[a-záéíóúñ])-(?=[a-záéíóúñ])", " ", t, flags=re.I)   # empuje-tirón → empuje tirón
    return re.sub(r"\s+", " ", t).strip()


def oraciones(texto):
    partes = re.split(r"(?<=[.!?:;])\s+", texto)
    return [p for p in (x.strip() for x in partes) if p]


# ------------------------------------------------------------------------------------------ síntesis
def _trim(s, thr=0.012):
    idx = np.where(np.abs(s) > thr)[0]
    if len(idx) == 0:
        return s
    a = max(0, idx[0] - int(0.02 * SR)); b = min(len(s), idx[-1] + int(0.06 * SR))
    return s[a:b]


def narracion(texto, voice=VOICE, speed=SPEED):
    """texto (puede llevar * y citas) → dict con audio (float32, SR), duración, palabras con tiempos y citas."""
    disp, citas = limpiar(texto)
    key = hashlib.sha1(json.dumps([disp, voice, speed, LANG, GAP]).encode()).hexdigest()[:16]
    os.makedirs(CACHE, exist_ok=True)
    wav_p, meta_p = os.path.join(CACHE, key + ".wav"), os.path.join(CACHE, key + ".json")
    if os.path.exists(wav_p) and os.path.exists(meta_p):
        with wave.open(wav_p) as w:
            audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
        meta = json.load(open(meta_p))
        meta["audio"] = audio
        return meta
    k = _kokoro()
    chunks, words, t0 = [], [], 0.0
    for o in oraciones(disp):
        s, sr = k.create(hablado(o), voice=voice, speed=speed, lang=LANG)
        s = _trim(np.asarray(s, np.float32))
        dur = len(s) / SR
        toks = o.split()
        weights = [len(hablado(w)) + 1.5 for w in toks]
        tot = sum(weights)
        acc = 0.0
        for w, wt in zip(toks, weights):
            words.append({"w": w, "t0": round(t0 + dur * acc / tot, 3), "t1": round(t0 + dur * (acc + wt) / tot, 3),
                          "fin": w[-1] in ".!?:;,"})
            acc += wt
        chunks += [s, np.zeros(int(GAP * SR), np.float32)]
        t0 += dur + GAP
    audio = np.concatenate(chunks[:-1]) if chunks else np.zeros(1, np.float32)
    audio = audio / max(1e-6, float(np.abs(audio).max())) * 0.9
    with wave.open(wav_p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    meta = {"texto": disp, "citas": citas, "dur": round(len(audio) / SR, 3), "palabras": words}
    json.dump(meta, open(meta_p, "w"), ensure_ascii=False)
    meta["audio"] = audio
    return meta


def envolvente(audio, fps=30):
    """Nivel de voz por cuadro (0..1) para mover la boca."""
    n = int(len(audio) / SR * fps) + 1
    hop = SR / fps
    lv = np.array([np.sqrt(np.mean(audio[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n)])
    ref = np.percentile(lv[lv > 1e-4], 90) if np.any(lv > 1e-4) else 1.0
    return np.clip(lv / ref, 0, 1)


def bloques(palabras, max_chars=24):
    """Agrupa palabras en bloques de subtítulo: corta en fin de frase o coma y reparte parejo
    (sin dejar una palabra sola al final)."""
    frases, cur = [], []
    for i, p in enumerate(palabras):
        cur.append(i)
        if p["fin"]:
            frases.append(cur); cur = []
    if cur:
        frases.append(cur)
    out = []
    for fr in frases:
        txt = " ".join(palabras[j]["w"] for j in fr)
        n = max(1, -(-len(txt) // max_chars))
        if n == 1:
            out.append(fr); continue
        objetivo = len(txt) / n
        blk, acc = [], 0
        for j in fr:
            wl = len(palabras[j]["w"]) + 1
            if blk and acc + wl / 2 > objetivo and len(out) < 10 ** 6 and (len(fr) - fr.index(j)) >= 1:
                out.append(blk); blk, acc = [], 0
            blk.append(j); acc += wl
        if blk:
            out.append(blk)
    return out
