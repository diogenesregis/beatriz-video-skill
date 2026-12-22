# revisão obrigatória. uso: python src/revisa.py   -> mede e grava verify/varredura.jpg, verify/emendas.jpg e verify/pior_rosto.jpg (ABRA as três)
from comum import *
import cv2, difflib, re, unicodedata
import monta as M
R = M.R; V = EDIT / 'verify'; V.mkdir(exist_ok=True); v = Video(R / 'final.mp4', W, H, FPS); lp = Video(R / 'bruto.mp4', W, H, M.BR['fps']); erro = []
cortes = [M.Q(p[0]) for p in M.PL[1:]]; ant = None; rep = []; var = []; em = []; pior = (9999, 0, '')
for n in range(M.N):
    f = v.quadro(n); p = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA); t = n / FPS
    if ant is not None and t < M.DUR and np.abs(p.astype(int) - ant).mean() < .02: rep.append(round(t, 2))
    ant = p.astype(int)
    if n % 45 == 20: var.append(cv2.resize(f, (324, 576), interpolation=cv2.INTER_AREA))
    if n + 1 in cortes or n in cortes: em.append(p)
    tp = M.plano(n)[2]
    if n % 5 == 0 and t < M.DUR and tp in ('W', 'M', 'C'):   # rosto medido no bruto e levado pro enquadramento do plano
        topo = [pc['y0'] for pc in M.PLS if pc['a'] <= t < pc['b']] + [min(i[1] for _, i in b['its']) + 14 for b in M.BLOCOS if b['a'] <= t < b['b']]; r = rosto(lp.quadro(int(M.tempo_bruto(t) * M.BR['fps']))) if topo else None
        if r:
            c = M.G['cam'][tp]; fol = min(topo) - (r['queixo'] - c['T']) * c['z']
            if fol < pior[0]: pior = (fol, t, tp)
if rep: erro.append(f'quadros repetidos em {rep[:8]}')
print(f'menor folga entre o queixo e o texto: {pior[0]:.0f} px, em {pior[1]:.2f} s, plano {pior[2]}')
if pior[0] < 0: erro.append(f'texto em cima do rosto em {pior[1]:.2f} s: troque o plano por W ou M, ou tire uma linha da placa')
imwrite(V / 'pior_rosto.jpg', cv2.resize(v.quadro(int(pior[1] * FPS)), (720, 1280)))
g = lambda o, c: np.vstack([np.hstack((o + [np.zeros_like(o[0])] * (-len(o) % c))[i:i + c]) for i in range(0, len(o), c)])
imwrite(V / 'varredura.jpg', g(var, 10)); imwrite(V / 'emendas.jpg', g(em, 12)); v.fecha(); lp.fecha()
for a, b, tp in M.PL:
    if b - a > 4.5: print(f'plano longo: {tp} de {a:.1f} a {b:.1f} s ({b - a:.1f} s). Vale trocar o enquadramento no meio.')
for (a, b, x), (_, _, y) in zip(M.PL, M.PL[1:]):
    if x == y: print(f'dois planos {x} seguidos em {b:.1f} s: parece pulo de corte')
for pc in M.PLS:
    if pc['b'] - pc['its'][-1][0] < .5: print(f"placa de {pc['a']:.1f} s: a última palavra entra {pc['b'] - pc['its'][-1][0]:.1f} s antes de ela sair; confira se dá pra ler")
ws, ouviu = transcreve(le_audio(R / 'final.mp4', 16000)); L = lambda s: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split(); q = ' '.join(f[2] for f in M.FALAS)
s = difflib.SequenceMatcher(None, L(q), L(ouviu)); print(f'fala do vídeo pronto x roteiro: {s.ratio() * 100:.0f}% igual')
for op, a, b, c, d in s.get_opcodes():
    if op != 'equal': print('   diferença:', ' '.join(L(q)[a:b]) or '(nada)', '->', ' '.join(L(ouviu)[c:d]) or '(nada)')
r = roda(['ffmpeg', '-i', R / 'final.mp4', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr.decode('utf-8', 'replace'); print('som:', re.findall(r'I:\s+(-?[\d.]+ LUFS)', r)[-1], '| pico', re.findall(r'Peak:\s+(-?[\d.]+ dBFS)', r)[-1])
print('REPROVADO:\n  ' + '\n  '.join(erro) if erro else 'medidas OK. Agora abra varredura.jpg, emendas.jpg e pior_rosto.jpg e leia o vídeo como história.')
