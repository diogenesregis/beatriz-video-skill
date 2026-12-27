# monta o vídeo no padrão da Beatriz.
# uso: python src/monta.py                     -> vídeo inteiro (partes em paralelo)
#      python src/monta.py quadros 0 2.2 5 9   -> verify/quadros.jpg, pra conferir antes de renderizar
import sys
from multiprocessing import Process
from comum import *
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from roteiro import *
from parede import Parede, aplica
R = pasta_render(); FT = EDIT / 'fontes'; MARCA = EDIT / 'marca'
VINHO, NUDE, CREME, BRANCO = (87, 32, 37), (226, 194, 162), (250, 242, 234), (255, 255, 255)
fnt = lambda n, s: ImageFont.truetype(str(FT / n), s)
SER = lambda s: fnt('serifa.ttf', s); GOT = lambda s: fnt('gothic.ttf', s); GOB = lambda s: fnt('gothic_bold.ttf', s)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
J = le_json(R / 'palavras.json'); INI, DUR = J['ini'], J['dur']; FAL = [[p for p in J['pal'] if p['f'] == k] for k in range(len(FALAS))]
G = le_json(R / 'geometria.json'); BR = le_json(R / 'bruto.json'); N = int(round((DUR + FIM) * FPS)); Q = lambda t: int(round(t * FPS))
P = lambda f, i: FAL[f][i]['a']
quando = lambda r: DUR if r[0] >= len(INI) else INI[r[0]] if r[1] == 0 else P(*r) - .05   # (número de falas, 0) = fim da fala
# ---------- conferência do roteiro
def confere():
    for k, (x, y, t) in enumerate(FALAS):
        if len(FAL[k]) != len(t.split()) or [p['w'] for p in FAL[k]] != t.split(): raise SystemExit(f'a fala {k} mudou depois do voz.py: rode python src/voz.py de novo')
    if len(LEGENDA) != len(FALAS): raise SystemExit(f'LEGENDA tem {len(LEGENDA)} itens e FALAS tem {len(FALAS)}: precisa ser um por fala')
    for k in RESPIRO:
        if plano(Q(INI[k] + (FALAS[k][1] - FALAS[k][0]) / VEL + RESPIRO[k] / 2))[2] in ('W', 'M', 'C'): raise SystemExit(f'RESPIRO na fala {k} cai no rosto dela parada: só pode com a TELA ou imagem de banco')
# ---------- planos
PL = [[quando((f, i)), 0, tp] for f, i, tp in PLANOS]
for k in range(len(PL)): PL[k][1] = PL[k + 1][0] if k + 1 < len(PL) else DUR
def plano(n):
    for a, b, tp in PL:
        if Q(a) <= n < Q(b): return a, b, tp
    return PL[-1]
def tempo_bruto(t):
    k = max(i for i in range(len(INI)) if INI[i] <= t + 1e-6); x, y, _ = FALAS[k]; return min(x + (t - INI[k]) * VEL, y - .02)
_v = {}
def bruto(t):
    if 'b' not in _v: _v['b'] = Video(R / 'bruto.mp4', W, H, BR['fps'], COR_BRUTO); _v['p'] = Parede()
    return _v['b'].quadro(int(np.floor(tempo_bruto(t) * BR['fps'] + 1e-6)))
# cor: curva que leva a pele pro nível do Reels de referência (luma perto de 0,65), um pouco mais quente e com o brilho da testa segurado
x_ = np.arange(256) / 255.; y_ = x_ ** globals().get('CLAREIA', .92); y_ = np.where(y_ > .78, .78 + (y_ - .78) * .72, y_)
LUT = np.stack([np.clip(y_ * g, 0, 1) * 255 for g in (.95, 1.0, 1.015)], -1).astype(np.uint8)[None]
def dela(t, tp, p, n):
    f = bruto(t); f = cv2.LUT(_v['p'].limpa(f, n), LUT)
    b, g, r = cv2.split(f); w = np.clip((r.astype(np.float32) - g - 62) / 30, 0, 1); f[..., 0] = b - (.42 * w * np.clip(b.astype(np.float32) - g, 0, 255)).astype(np.uint8)   # vermelho da parede: menos magenta, mais vinho da marca
    c = G['cam'][tp]; z = c['z'] + {'W': .022, 'M': .03, 'C': .035}[tp] * p; return aplica(f, c, z)   # aproximação lenta em subpixel (não treme)
def recorta_banco():   # recorte vertical do banco, uma vez só, com 10% de folga pra aproximação
    for i, (ini, cx, _) in BANCO.items():
        o = R / 'banco' / f'{i}_v.mp4'; chave = f'{ini}|{cx}'; m = o.with_suffix('.txt')
        if o.exists() and m.exists() and m.read_text() == chave: continue
        s = R / 'banco' / f'{i}.mp4'
        if not s.exists(): raise SystemExit(f'falta baixar a imagem de banco {i}: python src/banco.py baixa {i}')
        q = info(s); cw = min(q['w'], int(q['h'] * 9 / 16) // 2 * 2); x = int(np.clip((cx or q['w'] / 2) - cw / 2, 0, q['w'] - cw))
        roda(['ffmpeg', '-y', '-v', 'error', '-ss', ini, '-i', s, '-an', '-t', 9, '-vf', f"crop={cw}:{q['h']}:{x}:0,scale=1188:2112:force_original_aspect_ratio=increase:flags=lanczos,crop=1188:2112,format=yuv420p,setsar=1", '-c:v', 'libx264', '-crf', 12, '-g', 24, '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o]); m.write_text(chave)
def banco(i, k, p):   # um quadro do banco por quadro do vídeo: nunca repete quadro
    if i not in _v: _v[i] = Video(R / 'banco' / f'{i}_v.mp4', 1188, 2112, info(R / 'banco' / f'{i}_v.mp4')['fps'])
    f = _v[i].quadro(k); z = H / 2112 * (1 + .05 * p); topo = BANCO[i][2] == 'topo'
    f = cv2.warpAffine(f, np.float32([[z, 0, 540 - 594 * z], [0, z, 0 if topo else 960 - 1056 * z]]), (W, H), flags=cv2.INTER_AREA)
    g = f.astype(np.float32) / 255; l = g.mean(2, keepdims=True); g = l + (g - l) * .86; m = float(l.mean())   # banco claro desce pro clima do vídeo
    if m >= .3: g = np.clip(g, 0, 1) ** 1.22 * .92
    return (np.clip(g * np.float32([.94, .985, 1.03]), 0, 1) * 255).astype(np.uint8)
yy = np.arange(H, dtype=np.float32)[:, None, None]; g_ = np.clip((yy - 1020) / 620, 0, 1); GRAD = 1 - .52 * g_ * g_ * (3 - 2 * g_); TINTA = np.float32([20, 12, 30]) * (1 - GRAD)
# ---------- texto
def cola(f, im, a=1.0, dy=0):
    x, y, A = im; y += int(round(dy)); h, w = A.shape[:2]; r = f[y:y + h, x:x + w].astype(np.float32); al = A[..., 3:] * a; f[y:y + h, x:x + w] = (r * (1 - al) + A[..., :3] * al).astype(np.uint8)
def rec(im):
    b = im.getchannel('A').getbbox(); a = np.asarray(im.crop(b)).astype(np.float32); return b[0], b[1], np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3] / 255])
D0 = ImageDraw.Draw(Image.new('L', (8, 8)))
def larg(t, f, sp=0): return D0.textlength(t, font=f) if sp == 0 else sum(D0.textlength(c, font=f) + sp for c in t) - sp
def palavra(t, x, y, f, cor, sp=0, sombra=True):
    im = Image.new('RGBA', (W, H)); s = Image.new('RGBA', (W, H)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(s); u = x
    for ch in ([t] if sp == 0 else t):
        if sombra: e.text((u, y + 2), ch, font=f, fill=(0, 0, 0, 200), anchor='ls')
        d.text((u, y), ch, font=f, fill=cor + (255,), anchor='ls'); u += D0.textlength(ch, font=f) + sp
    return rec(Image.alpha_composite(s.filter(ImageFilter.GaussianBlur(7)), im) if sombra else im)
def linha(txt, y, f, cor, ts, sp=0, sombra=False):
    x = (W - larg(txt, f, sp)) / 2; o = []
    for w, t in zip(txt.split(), ts): o.append((t, palavra(w, x, y, f, cor, sp, sombra))); x += larg(w, f, sp) + larg(' ', f) + 2 * sp
    return o
def tempos(txt, f, i0, i1):   # cada palavra da linha entra na palavra dita correspondente
    n = len(txt.split()); return [P(f, int(round(q))) for q in np.linspace(i0, i1, n)]
def cabe(fam, tam, txt, maxl, sp=0):
    while larg(txt, fam(tam), sp) > maxl: tam -= 2
    return fam(tam)
# ---------- legenda: Century Gothic Bold 56 branca, 1 ou 2 linhas equilibradas, até 780 px, última linha em y 1335
fL = GOB(56); BLOCOS = []
for k, L in enumerate(LEGENDA):
    i = 0; de = False
    for b in [b.strip() for b in (L or '').split('|')]:
        if b in ('', '@'): break
        ws = []
        for w in b.split():
            de = de or w.startswith('*'); c = w.strip('*')
            if i >= len(FAL[k]) or c != FAL[k][i]['w']: raise SystemExit(f'LEGENDA da fala {k}: "{c}" não bate com "{FAL[k][i]["w"] if i < len(FAL[k]) else "fim da fala"}"')
            ws.append((c, de, FAL[k][i])); de = de and not w.endswith('*'); i += 1
        J_ = lambda q: ' '.join(w[0] for w in q); lin = [ws]
        if larg(J_(ws), fL) > 780:
            c = min(range(1, len(ws)), key=lambda c: max(larg(J_(ws[:c]), fL), larg(J_(ws[c:]), fL))); lin = [ws[:c], ws[c:]]
            if max(larg(J_(q), fL) for q in lin) > 860: raise SystemExit(f'bloco de legenda comprido demais: "{b}". Divida com |')
        its = []
        for q, ln in enumerate(lin):
            x = (W - larg(J_(ln), fL)) / 2
            for w, d_, p in ln: its.append((p['a'], palavra(w, x, 1335 - (len(lin) - 1 - q) * 72, fL, NUDE if d_ else BRANCO))); x += larg(w + ' ', fL)
        BLOCOS.append(dict(a=ws[0][2]['a'] - .06, ult=ws[-1][2]['a'], fim=ws[-1][2]['b'], its=its))
for q, b in enumerate(BLOCOS):
    b['b'] = min(BLOCOS[q + 1]['a'] if q + 1 < len(BLOCOS) else 1e9, b['fim'] + .35)
    for c in [Q(p[0]) / FPS - 1e-4 for p in PL]:   # a legenda não atravessa o corte depois da última palavra
        if b['ult'] + .08 < c < b['b']: b['b'] = c
# ---------- placas: entre y 1212 e 1530, sempre abaixo do queixo
def caixa(x0, y0, x1, y1, tipo):
    im = Image.new('RGBA', (W, H)); s = Image.new('RGBA', (W, H)); ImageDraw.Draw(s).rounded_rectangle((x0, y0 + 10, x1, y1 + 14), 14, fill=(0, 0, 0, 120)); d = ImageDraw.Draw(im)
    if tipo == 'caixinha':
        d.rounded_rectangle((x0, y0, x1, y1), 26, fill=BRANCO + (255,)); d.rounded_rectangle((x0, y0, x1, y0 + 78), 26, fill=VINHO + (255,)); d.rectangle((x0, y0 + 40, x1, y0 + 78), fill=VINHO + (255,)); d.text((540, y0 + 52), 'Faça uma pergunta', font=GOB(32), fill=CREME, anchor='ms')
    else: d.rounded_rectangle((x0, y0, x1, y1), 12, fill=VINHO + (244,)); d.rounded_rectangle((x0 + 11, y0 + 11, x1 - 11, y1 - 11), 6, outline=NUDE + (120,), width=2)
    return rec(Image.alpha_composite(s.filter(ImageFilter.GaussianBlur(16)), im))
EST = dict(rotulo=(GOB, 30, NUDE, 2), titulo=(SER, 64, CREME, 1), destaque=(SER, 64, NUDE, 1), apoio=(GOT, 33, CREME, 0)); PLS = []
for pc in PLACAS:
    tipo = pc['tipo']; gr = tipo == 'gancho'; cx_ = tipo == 'caixinha'; passo = []; ant = None
    for e, *_ in pc['linhas']:
        t = 'titulo' if e == 'destaque' else e
        passo.append(128 if cx_ and ant is None else 58 if cx_ else {(None, 'rotulo'): 62, (None, 'titulo'): 94 if gr else 86, ('rotulo', 'titulo'): 80, ('titulo', 'titulo'): 82 if gr else 72, ('titulo', 'apoio'): 54, ('apoio', 'apoio'): 44, ('rotulo', 'apoio'): 54, ('apoio', 'titulo'): 78}.get((ant, t), 60)); ant = t
    if 'barra' in pc: passo[-1] += 24
    h = sum(passo) + 38; k = min(1, 318 / h)
    if k < .9: raise SystemExit(f'placa com texto demais ({len(pc["linhas"])} linhas): no máximo 3 títulos, ou rótulo + 2 títulos + apoio')
    y = y0 = int(1526 - h * k); its = []; yb = None
    for (e, txt, f, i0, i1), ps in zip(pc['linhas'], passo):
        y += ps * k; fam, tam, cor, sp = (GOB, 44, VINHO, 0) if cx_ else EST[e]; tam = 68 if gr and e in ('titulo', 'destaque') else tam
        if 'barra' in pc and e == 'apoio': yb = int(y - 40 * k)
        its += linha(txt, y, cabe(fam, tam, txt, 810, sp), cor, tempos(txt, f, i0, i1), sp)
    a, b = quando(pc['de']), quando(pc['ate'])
    if a == 0: its[:2] = [(-1, i[1]) for i in its[:2]]   # o primeiro quadro já abre com texto forte (é o que aparece no feed)
    x = (96, 984) if gr else (80, 1000)
    PLS.append(dict(a=a, b=b, y0=y0, gr=gr or cx_, cx=caixa(x[0], y0, x[1], 1526, tipo), its=its, barra=None if 'barra' not in pc else (pc['barra'][0], P(*pc['barra'][1:]), (yb or 1500) - 6)))
# ---------- tela do termo-chave
TL = None
if any(p[2] == 'T' for p in PL):
    f = TELA['fala']; TL = []; y = 800
    for n_, (e, txt, i0, i1) in enumerate(TELA['linhas']):
        if e == 'rotulo': TL += linha(txt, y, cabe(GOB, 31, txt, 860, 4), NUDE, tempos(txt, f, i0, i1), 4); y += 185
        else: TL += linha(txt, y, cabe(SER, 158 if n_ == 1 else 128, txt, 880), CREME, tempos(txt, f, i0, i1)); y += 135
    TLf = P(f, TELA['linhas'][-1][3]); TLy = int(y - 135 + 65)
# ---------- cartela final
def cartela():
    X, Y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)); r = np.clip(1 - np.hypot(X * .75, Y * .8 + .12), 0, 1)[..., None]
    return np.clip(np.float32([26, 18, 58]) + r * np.float32([22, 22, 48]) + np.random.default_rng(1).normal(0, 1.1, (H, W, 1)), 0, 255).astype(np.uint8)
CART = cartela(); lg = Image.open(MARCA / 'logo_principal.png').convert('RGBA'); lg = lg.crop(lg.getchannel('A').getbbox()); lg = lg.resize((680, int(lg.height * 680 / lg.width)), Image.LANCZOS); im_ = Image.new('RGBA', (W, H)); im_.alpha_composite(lg, (200, 600)); LOGO = rec(im_)
yb_ = 600 + lg.height + 150; FT_ = []; risco = None
for q, l in enumerate(CARTELA):
    if l.startswith('*'): l = l.strip('*'); y = yb_ + (q - 1) * 66 + 108; FT_.append((.95, palavra(l, (W - larg(l, GOB(56))) / 2, y, GOB(56), NUDE, 0, False))); risco = y + 18
    else: FT_.append((.45 + q * .12, palavra(l, (W - larg(l, GOT(46))) / 2, yb_ + q * 66, GOT(46), CREME, 0, False)))
# ---------- quadro
def quadro(n):
    t = n / FPS; f = None
    if t < DUR - 1e-6:
        a, b, tp = plano(n); p = (t - a) / (b - a)
        f = banco(tp[2:], n - Q(a), p) if tp[0] == 'B' else dela(t, 'M' if tp == 'T' else tp, p, n)
        if tp == 'T':
            k = ease((t - a) / .3); s = cv2.GaussianBlur(cv2.resize(f, (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 5); s = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * .30 + np.float32([32, 24, 72]) * .62; f = (f * (1 - k) + s * k).astype(np.uint8)
            for tw, im in TL:
                e = ease((t - tw + .05) / .28)
                if e > 0: cola(f, im, e, 18 * (1 - e))
            w = int(150 * ease((t - TLf) / .5))
            if w > 2: f[TLy:TLy + 3, 540 - w:540 + w] = NUDE[::-1]
        else:
            f = (f * GRAD + TINTA).astype(np.uint8)
            for pc in PLS:
                if pc['a'] - 1e-6 <= t < pc['b'] - 1e-6 and Q(pc['a']) <= n < Q(pc['b']):
                    e = 1 if pc['a'] == 0 else ease((t - pc['a']) / .3); x, y, A = pc['cx']; h = A.shape[0]; hh = max(4, int(h * e)); o = (h - hh) // 2; cola(f, (x, y + o, A[o:o + hh]))
                    if e <= .6: continue
                    for tw, im in pc['its']:
                        u = ease((t - tw + .05) / .22)
                        if pc['gr']: cola(f, im, .38 + .62 * u)   # gancho legível desde o primeiro quadro
                        elif u > 0: cola(f, im, u, 10 * (1 - u))
                    if pc['barra']:
                        q_, tb, y = pc['barra']; c = ease((t - pc['a'] - .15) / .35); g = 16 * ease((t - tb) / .5); L = 760 * c; x0 = 540 - L / 2; sg = (L - (q_ - 1) * g) / q_
                        for q in range(q_): cv2.rectangle(f, (int(x0 + q * (sg + g)), y - 11), (int(x0 + q * (sg + g) + sg), y), NUDE[::-1], -1)
        for bk in BLOCOS:
            if bk['a'] <= t < bk['b']:
                for tw, im in bk['its']: cola(f, im, ease((t - bk['a'] + .04) / .12) * (.42 + .58 * ease((t - tw + .06) / .14)))
    if t > DUR - .12:
        c = CART.copy(); u = t - DUR + .1; e = ease(u / .5)
        if e > 0: cola(c, LOGO, e, 16 * (1 - e))
        for tw, im in FT_:
            e = ease((u - tw) / .35)
            if e > 0: cola(c, im, e, 12 * (1 - e))
        w = int(125 * ease((u - 1.2) / .4))
        if risco and w > 2: c[risco:risco + 3, 540 - w:540 + w] = NUDE[::-1]
        k = min(1, (t - DUR + .12) / .15) if f is not None else 1; f = c if f is None else (f * (1 - k) + c * k).astype(np.uint8)
    return f
def parte(k, a, b):
    cv2.setNumThreads(2)
    p = subprocess.Popen([str(c) for c in ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', FPS, '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', 16, '-preset', 'fast', '-threads', 2, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', R / 'partes' / f'p{k}.mp4']], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(quadro(n).tobytes())
    p.stdin.close(); raise SystemExit(p.wait())
if __name__ == '__main__':
    confere(); recorta_banco()
    if sys.argv[1:2] == ['quadros']:
        o = [cv2.resize(quadro(min(N - 1, int(float(t) * FPS))), (432, 768), interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]
        while len(o) % 6: o.append(np.zeros_like(o[0]))
        (EDIT / 'verify').mkdir(exist_ok=True); imwrite(EDIT / 'verify' / 'quadros.jpg', np.vstack([np.hstack(o[i:i + 6]) for i in range(0, len(o), 6)])); print('verify/quadros.jpg'); raise SystemExit
    K = int(os.environ.get('BEATRIZ_PARTES', min(5, max(1, (os.cpu_count() or 2) // 2)))); ed = [N * i // K for i in range(K + 1)]; ps = [Process(target=parte, args=(k, ed[k], ed[k + 1])) for k in range(K)]; print(f'{N} quadros em {K} partes...', flush=True)
    [p.start() for p in ps]; [p.join() for p in ps]
    if any(p.exitcode for p in ps): raise SystemExit('uma parte do render falhou; veja o erro acima')
    (R / 'partes' / 'lista.txt').write_text(''.join(f"file 'p{k}.mp4'\n" for k in range(K)), encoding='utf-8')
    roda(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', R / 'partes' / 'lista.txt', '-c', 'copy', R / 'video.mp4']); print(f'vídeo sem som pronto: {N / FPS:.2f} s. Agora: python src/mix.py')
