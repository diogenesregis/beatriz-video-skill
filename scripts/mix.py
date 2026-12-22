# som: voz em -16 LUFS, trilha ~17 LU abaixo, sobe na pausa da TELA e na cartela; final em -14 LUFS. uso: python src/mix.py
import re
from comum import *
from roteiro import *
R = pasta_render(); SR = 48000; J = le_json(R / 'palavras.json'); D = J['dur']; T = D + FIM; n = int(T * SR); INI = J['ini']
def cabe(a): b = np.zeros((n, 2), np.float32); m = min(n, len(a)); b[:m] = a[:m]; return b
def mede(a):
    r = subprocess.run(['ffmpeg', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=a.astype(np.float32).tobytes(), capture_output=True).stderr.decode('utf-8', 'replace'); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
mus = R / 'banco' / f'{MUSICA}.mp3'
if not mus.exists(): raise SystemExit(f'falta a trilha: python src/banco.py baixa-musica {MUSICA}')
v = cabe(le_audio(R / 'voz.wav', SR, 2)); m = le_audio(mus, SR, 2, 'equalizer=f=2500:t=q:w=1:g=-3')
while len(m) < n: m = np.concatenate([m, m])   # trilha curta: repete
m = cabe(m).copy(); a, b = int(D * .1 * SR), int(D * SR); vl = mede(v[:b]); m *= 10 ** ((vl - 17 - mede(m[a:b])) / 20); t = np.arange(n) / SR; g = np.ones(n)
for k, r in RESPIRO.items():
    p = [x for x in J['pal'] if x['f'] == k][-1]['b']; q = INI[k + 1] if k + 1 < len(INI) else D; g = np.maximum(g, np.interp(t, [p - .05, p + .15, q - .15, q + .1], [1, 2, 2, 1]))
g *= np.interp(t, [D - .15, D + .3, T - 1.3, T], [1, 2.6, 2.6, 0]); m *= g[:, None].astype(np.float32); x = v + m
ef = [(D - .22, 'woosh_5.wav')]
for f, i, tp in PLANOS:
    if tp == 'T': ef.append((([w for w in J['pal'] if w['f'] == f][i]['a'] - .05 if i else INI[f]) - .18, 'quick_whoosh.wav'))
for tq, arq in ef:   # sons discretos, bem abaixo da voz
    s = le_audio(EDIT / 'sons' / arq, SR, 2); s = s * .10 / np.abs(s).max(); i = max(0, int(tq * SR)); e = min(n, i + len(s)); x[i:e] += s[:e - i]
x.astype(np.float32).tofile(R / 'tmp' / 'x.f32'); ent = ['ffmpeg', '-y', '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', str(R / 'tmp' / 'x.f32'), '-af']
q = json.loads(re.search(r'\{[^{}]*\}', roda(ent + ['loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-']).stderr.decode('utf-8', 'replace')).group())
roda(ent + [f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true", '-ar', '48000', R / 'mix.wav'])
roda(['ffmpeg', '-y', '-v', 'error', '-i', R / 'video.mp4', '-i', R / 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{T:.3f}', R / 'final.mp4'])
print(f'voz {vl:.1f} LUFS, trilha na fala {mede(m[a:b]):.1f} LUFS (15 a 18 abaixo da voz) -> {R / "final.mp4"}')
