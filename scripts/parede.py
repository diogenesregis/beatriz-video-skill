# enquadramento e parede: mede o rosto no take inteiro, resolve os três enquadramentos (W aberto, M médio, C fechado) e refaz o letreiro inteiro.
# uso: python src/parede.py [auto|original]   -> geometria.json, parede.npz e verify/enquadramento.jpg (ABRA e confira)
# 'original' mantém a parede como foi gravada (use quando o letreiro já aparece inteiro ou a câmera está na mão)
import sys
from comum import *
import cv2
from PIL import Image
R = pasta_render(); J = le_json(R / 'bruto.json'); TEXTO = 1200   # nada de texto acima desta linha do vídeo pronto (o queixo fica acima)
def amostras(n=28):
    v = Video(R / 'bruto.mp4', W, H, J['fps'], COR_BRUTO); o = []
    for t in np.linspace(1, J['dur'] - 1, n): o.append(v.quadro(int(t * J['fps'])))
    v.fecha(); return o
def letreiro(larg):   # logo oficial com volume e sombra de letra-caixa
    a = Image.open(EDIT / 'marca' / 'logo_letreiro.png').convert('RGBA').getchannel('A'); a = a.crop(a.getbbox()); ss = 3
    a = a.resize((larg * ss, int(a.height * larg / a.width) * ss), Image.LANCZOS); pad = 30 * ss; A = np.zeros((a.height + 2 * pad, a.width + 2 * pad), np.float32); A[pad:-pad, pad:-pad] = np.asarray(a) / 255
    mv = lambda x, dx, dy: cv2.warpAffine(x, np.float32([[1, 0, dx], [0, 1, dy]]), (x.shape[1], x.shape[0])); lado = A.copy()
    for k in range(1, 5 * ss): lado = np.maximum(lado, mv(A, -k * .55, k * .8))
    som = cv2.GaussianBlur(mv(lado, -6 * ss, 7 * ss), (0, 0), 5 * ss); d = lambda x: cv2.resize(x, (x.shape[1] // ss, x.shape[0] // ss), interpolation=cv2.INTER_AREA)
    return d(A), d(lado), d(som)
def prepara(modo='auto'):
    Q = amostras(); F = [rosto(q) for q in Q]; F = [f for f in F if f]
    if len(F) < len(Q) * .6: raise SystemExit('rosto não encontrado na maior parte do take: confira se o vídeo está em pé e com ela de frente')
    md = {k: float(np.median([f[k] for f in F])) for k in F[0]}; qx = float(np.percentile([f['queixo'] for f in F], 95)); HR = min(H, int(md['olhos'] + 260))
    M = [recorte(q[:HR]) for q in Q]; topo = []
    for m in M:
        ys = np.where((m[:, int(md['cx'] - 160):int(md['cx'] + 160)] > .5).sum(1) > 40)[0]; topo.append(ys[0] if len(ys) else HR)
    # trava: o recorte tem que cobrir o rosto e a testa; se falhar, a parede não é refeita (apagaria parte da cabeça)
    x0, x1, y0, y1 = int(md['cx'] - md['w'] * .3), int(md['cx'] + md['w'] * .3), int(md['olhos'] - (md['boca'] - md['olhos']) * .9), int(min(HR, md['boca'])); cobre = np.mean([(m[y0:y1, x0:x1] > .6).mean() > .93 for m in M])
    cab = min(float(np.percentile(topo, 4)), md['olhos'] - .75 * (md['queixo'] - md['olhos']))
    P = np.stack([q[:HR] for q in Q]).astype(np.float32); P[np.stack(M) > .12] = np.nan
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); med = np.nanmedian(P, 0)
    pes = np.isnan(med[..., 0]); med = np.nan_to_num(med); viu = np.isnan(P[..., 0]).mean(0) < .5
    gs = [cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)[20:int(cab * .8), 20:-20].astype(np.float32) for q in Q]; cam = max(np.hypot(*cv2.phaseCorrelate(gs[0], g)[0]) for g in gs[1:])
    # letras: o que se destaca da parede lisa
    L = med.mean(2); L[~viu] = np.nan; pq = np.nan_to_num(cv2.resize(np.nan_to_num(L, nan=float(np.nanmedian(L))), None, fx=.25, fy=.25)).clip(0, 255).astype(np.uint8)
    bg = cv2.resize(cv2.GaussianBlur(cv2.medianBlur(pq, 91).astype(np.float32), (0, 0), 12), (W, HR)); dif = np.nan_to_num(L - bg)
    claro = (dif > 22) & viu; tem = claro[:int(cab + 40)].mean() > .015; base = 0
    if tem:
        r = np.where(claro[:int(cab + 60)].sum(1) > 14)[0]; base = int(r[-1]) + 1
    print(f"rosto: olhos {md['olhos']:.0f}, boca {md['boca']:.0f}, queixo {md['queixo']:.0f} (pior {qx:.0f}), cabelo {cab:.0f}, centro x {md['cx']:.0f} | câmera mexe {cam:.1f} px | letreiro na parede: {'sim, até y %d' % base if tem else 'não'}")
    if modo == 'auto' and tem and cobre < .95 and not os.environ.get('BEATRIZ_SEM_TRAVA'): modo = 'original'; print(f'-> parede mantida como foi gravada: o recorte do cabelo falhou em {100 - cobre * 100:.0f}% das amostras')
    if modo == 'auto' and (not tem or cam > 8):
        modo = 'original'; print('-> parede mantida como foi gravada:', 'não há letreiro' if not tem else 'a câmera se mexe, refazer a parede ficaria falso')
    # enquadramentos. z = zoom, T = topo do recorte no bruto. O queixo nunca passa da linha TEXTO - 15.
    d = md['queixo'] - md['olhos']; lim = TEXTO - 15
    def quadro(alvo_d, y_olhos, zmin, tmin=0):
        z = max(alvo_d / d, zmin, 1.0)
        for _ in range(60):   # menor zoom em que o queixo cabe acima do texto; se precisar, os olhos sobem
            T = max(md['olhos'] - y_olhos / z, qx - lim / z, tmin, 0)
            if T <= H - H / z: return z, float(T)
            z += .01
        return z, T
    zW, tW = quadro(min(322, d * 1.3), 775, 1.06); G = dict(modo=modo, TEXTO=TEXTO, HR=HR, base=base)
    minT = 0
    if modo == 'auto':
        bb = Image.open(EDIT / 'marca' / 'logo_letreiro.png').convert('RGBA').getchannel('A').getbbox(); alto = (bb[3] - bb[1]) / (bb[2] - bb[0]); teto = tW + 26; zM0 = max(1.2 * zW, min(398 / d, 1.6)); piso = min(cab - 22, H - H / zM0 - 14); lg = int(min(730, (piso - teto) / alto, .80 * W / zW)); 
        if lg < 430: print(f'AVISO: sobra pouco espaço acima da cabeça; o letreiro refeito fica com {lg} px. Olhe a folha; se ficar ruim, rode com "original".')
        cy = teto + lg * alto / 2; minT = cy + lg * alto / 2 + 14; G.update(larg=lg, cy=cy)
    zM, tM = quadro(max(min(398, d * 1.6), d * zW * 1.2), 525, zW * 1.2, minT); zC, tC = quadro(max(min(452, d * 1.8), d * zM * 1.13), 578, zM * 1.12, minT + 8)
    def cx(z): m = 540 / z; return float(np.clip(md['cx'], m, W - m))
    G['cam'] = {k: dict(z=z, T=T, cx=cx(z)) for k, z, T in (('W', zW, tW), ('M', zM, tM), ('C', zC, tC))}
    for k, c in G['cam'].items(): print(f"  {k}: zoom {c['z']:.2f}  olhos em y {(md['olhos'] - c['T']) * c['z']:.0f}  queixo (pior) {(qx - c['T']) * c['z']:.0f}  topo do cabelo {(cab - c['T']) * c['z']:.0f}")
    if min((cab - c['T']) * c['z'] for c in G['cam'].values()) < 0: print('AVISO: o topo do cabelo sai do quadro em algum plano (ela está perto da câmera). Use mais o W e as imagens de banco.')
    if G['cam']['C']['z'] > 1.75: print('AVISO: plano fechado acima de 1,75x perde nitidez; prefira usar W e M.')
    if modo == 'auto':
        G['cx'] = float(np.clip(md['cx'], G['larg'] / 2 + 40 + G['cam']['W']['cx'] - 540 / zW, G['cam']['W']['cx'] + 540 / zW - G['larg'] / 2 - 40))
        H0 = min(HR, base + 130); mk = (np.abs(dif[:H0]) > 7) & viu[:H0]; mk[base + 14:] = False
        mk = cv2.dilate(cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) > 0
        ok = viu[:H0] & ~mk; ok = cv2.erode(ok.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; ok &= ~(cv2.dilate(pes[:H0].astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
        yy, xx = np.mgrid[0:H0, 0:W]; u = xx / 540 - 1; w_ = yy / (H0 / 2) - 1; B_ = np.stack([u ** a * w_ ** b for a in range(5) for b in range(5 - a)], -1).astype(np.float32); B = B_[ok][::23]; Y = med[:H0][ok][::23]; p = np.ones(len(B))
        for _ in range(6): c = np.linalg.lstsq(B * p[:, None], Y * p[:, None], rcond=None)[0]; e = np.abs(B @ c - Y).max(1); p = 1 / np.maximum(e, 2) ** .5
        pl = (B_ @ c).astype(np.float32); print(f'  parede refeita: diferença mediana pra parede real {np.median(np.abs(pl - med[:H0])[ok]):.1f} (até 3 é bom)')
        if np.median(pl[..., 2] - pl[..., 1]) > 30: pl[..., 1] = np.minimum(pl[..., 1], .38 * pl[..., 2]); pl[..., 0] = np.clip(pl[..., 0], .40 * pl[..., 2], .60 * pl[..., 2])   # parede vinho: sem puxar pro cinza
        sempre = ok & (np.isnan(P[:, :H0, :, 0]).sum(0) == 0); A, l, s = letreiro(G['larg'])
        np.savez_compressed(R / 'parede.npz', pl=pl.astype(np.float16), am=sempre, ref=med[:H0][sempre].mean(0), A=A, lado=l, som=s, mk=mk)
    grava_json(R / 'geometria.json', G); return G
class Parede:
    def __init__(s):
        s.G = le_json(R / 'geometria.json')
        if s.G['modo'] == 'original': return
        z = np.load(R / 'parede.npz'); s.pl, s.am, s.ref = z['pl'].astype(np.float32), z['am'], z['ref']; s.mk = z['mk']; s.A, s.l, s.s = z['A'], z['lado'], z['som']; s.H0 = s.pl.shape[0]
        g = np.random.default_rng(3); s.gr = [cv2.GaussianBlur(g.normal(0, 1, (s.H0, W)).astype(np.float32), (0, 0), .9) * 2.4 for _ in range(6)]
        y = np.arange(s.H0)[:, None]; r = np.clip((s.G['base'] + 105 - y) / 95, 0, 1); s.rampa = (r * r * (3 - 2 * r)).astype(np.float32)
        h, w = s.A.shape; s.y, s.x = int(s.G['cy'] - h / 2), int(s.G['cx'] - w / 2); s.luz = np.linspace(.93, 1.05, h)[:, None, None] * np.linspace(.95, 1.05, w)[None, :, None]
    def limpa(s, f, n=0):
        if s.G['modo'] == 'original': return f
        t = f[:s.H0].astype(np.float32); p = s.pl * (t[s.am].mean(0) / s.ref); h, w = s.A.shape; y0, y1 = max(0, s.y), min(s.H0, s.y + h); x0, x1 = max(0, s.x), min(W, s.x + w); k = (slice(y0 - s.y, y1 - s.y), slice(x0 - s.x, x1 - s.x))
        r = p[y0:y1, x0:x1] * (1 - .6 * s.s[k][..., None]); r = r * (1 - s.l[k][..., None]) + np.float32([52, 76, 106]) * s.luz[k] * s.l[k][..., None]; p[y0:y1, x0:x1] = r * (1 - s.A[k][..., None]) + np.float32([140, 180, 208]) * s.luz[k] * s.A[k][..., None]
        m = recorte(f[:s.G['HR']])[:s.H0]; m = np.where(s.mk & (m < .97) & (t.mean(2) > s.pl.mean(2) + 12), 0, m)   # resto de letra dourada na beira do cabelo não fica
        a = (s.rampa * (1 - cv2.GaussianBlur(m, (0, 0), .8)))[..., None]; f[:s.H0] = np.clip(t * (1 - a) + (p + s.gr[n % 6][..., None]) * a, 0, 255).astype(np.uint8); return f
def aplica(f, c, z=None, T=None):
    z = z or c['z']; T = c['T'] if T is None else T
    return cv2.warpAffine(f, np.float32([[z, 0, 540 - c['cx'] * z], [0, z, -T * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
if __name__ == '__main__':
    G = prepara(sys.argv[1] if len(sys.argv) > 1 else 'auto'); pr = Parede(); (EDIT / 'verify').mkdir(exist_ok=True); o = []
    for q in amostras(3):
        f = pr.limpa(q); 
        for k in 'WMC':
            g = aplica(f, G['cam'][k]); cv2.line(g, (0, TEXTO), (W, TEXTO), (0, 255, 255), 3); o.append(cv2.resize(g, (324, 576), interpolation=cv2.INTER_AREA))
    imwrite(EDIT / 'verify' / 'enquadramento.jpg', np.hstack(o)); print('folha: verify/enquadramento.jpg (linha amarela = começo da área de texto; o queixo tem que ficar acima)')
