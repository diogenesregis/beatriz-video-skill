# monta a fala (cortes do roteiro, velocidade VEL) e acha a hora de cada palavra na voz pronta.
# uso: python src/voz.py   -> imprime fala, índice e tempo de cada palavra; avisa se alguma fala saiu diferente do texto do roteiro
import sys, re, difflib, unicodedata
from comum import *
from roteiro import FALAS, VEL, RESPIRO
R = pasta_render(); SR = 48000; a = np.fromfile(R / 'bruto.f32', np.float32); P = []
for k, (x, y, _) in enumerate(FALAS):
    s = a[int(x * SR):int(y * SR)].copy(); n = int(.012 * SR); r = np.linspace(0, 1, n); s[:n] *= r; s[-n:] *= r[::-1]
    P += [s, np.zeros(int(RESPIRO.get(k, 0) * VEL * SR), np.float32)]
np.concatenate(P).tofile(R / 'tmp' / 'v.f32'); f32 = ['-f', 'f32le', '-ar', SR, '-ac', 1, '-i', R / 'tmp' / 'v.f32']
roda(['ffmpeg', '-y', '-v', 'error', *f32, '-af', f'atempo={VEL}', R / 'voz_bruta.wav'])
roda(['ffmpeg', '-y', '-v', 'error', '-i', R / 'voz_bruta.wav', '-af', 'highpass=f=80,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=4200:t=q:w=1:g=1.5,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=7', '-ar', SR, R / 'voz.wav'])
v = le_audio(R / 'voz_bruta.wav', 16000); lim = lambda w: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode())
out, ini, t0, ruim, trava = [], [], 0.0, [], []
for k, (x, y, txt) in enumerate(FALAS):
    d = (y - x) / VEL; seg = v[int(t0 * 16000):int((t0 + d) * 16000)]; z = np.zeros(8000, np.float32); H_, ouviu = transcreve(np.concatenate([z, seg, z])); ws = txt.split(); T = [None] * len(ws)
    m = difflib.SequenceMatcher(None, [lim(w) for w in ws], [lim(h[2]) for h in H_])
    if m.ratio() < .9: ruim.append((k, txt, ouviu))
    for b in m.get_matching_blocks():
        for i in range(b.size): T[b.a + i] = (H_[b.b + i][0] - .5, H_[b.b + i][1] - .5)
    for i in range(len(ws)):
        if T[i] is None:
            p = T[i - 1][1] if i else 0; j = next((j for j in range(i + 1, len(ws)) if T[j]), None); q = T[j][0] if j else d; T[i] = (p, max(p + .05, p + (q - p) / ((j or len(ws)) - i)))
    e = 20 * np.log10(np.array([np.sqrt((seg[j:j + 160] ** 2).mean() + 1e-12) for j in range(0, len(seg) - 160, 160)])); on = np.where(e > max(-46, np.percentile(e, 95) - 24))[0]
    if len(on): T[0] = (on[0] / 100, max(T[0][1], on[0] / 100 + .08)); T[-1] = (T[-1][0], (on[-1] + 1) / 100)
    # som curto isolado antes da fala (estalo de boca, respiro) ou pausa longa no meio: no vídeo parece que travou
    g = np.split(on, np.where(np.diff(on) > 20)[0] + 1) if len(on) else []
    if len(g) > 1 and len(g[0]) < 25: trava.append(f'fala {k}: começa com um som de {len(g[0]) / 100:.2f} s e depois {(g[1][0] - g[0][-1]) / 100:.2f} s de silêncio. Se for estalo ou respiro, comece a fala em {x + (g[1][0] / 100 - .06) * VEL:.2f}')
    for u, w in zip(g[1:], g[2:]):
        if w[0] - u[-1] > 32: trava.append(f'fala {k}: {(w[0] - u[-1]) / 100:.2f} s de silêncio no meio, em {t0 + u[-1] / 100:.2f} s do vídeo. Divida em duas falas ou cubra com imagem de banco')
    for i in range(1, len(T)): T[i] = (max(T[i][0], T[i - 1][0] + .04), T[i][1])
    for w, (p, q) in zip(ws, T): out.append(dict(f=k, w=w, a=round(t0 + p, 3), b=round(t0 + min(max(q, p + .05), d), 3)))
    print(f'fala {k:2d}  {t0:6.2f}s  ' + ' '.join(f'{i}:{w}[{t0 + p:.2f}]' for i, (w, (p, q)) in enumerate(zip(ws, T)))); ini.append(round(t0, 4)); t0 += d + RESPIRO.get(k, 0)
grava_json(R / 'palavras.json', dict(dur=t0, ini=ini, pal=out)); print(f'fala pronta: {t0:.2f} s')
for k, a_, b_ in ruim: print(f'CONFIRA a fala {k}: roteiro "{a_}" | ouvido "{b_}" (texto trocado, corte no meio da palavra ou repetição)')
for m in trava: print('PODE PARECER TRAVADO -', m)
