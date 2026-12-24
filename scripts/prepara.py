# prepara o bruto: vídeo em cor normal (HDR do iPhone -> SDR), fala transcrita por ilha de som e medidas do rosto.
# uso: python src/prepara.py "<bruto.mov>"   -> grava na pasta local de render e imprime a fala com os tempos pra montar o roteiro
import sys
from comum import *
R = pasta_render(); src = Path(sys.argv[1]).resolve(); i = info(src); fps = 60 if i['fps'] > 45 else 30
tom = 'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,' if i['hdr'] else ''
if '--so-fala' not in sys.argv:
    print(f"{i['w']}x{i['h']} {i['fps']:.2f} qps {i['dur']:.1f} s", 'HDR' if i['hdr'] else 'SDR', '-> convertendo...', flush=True)
    if i['w'] > i['h']: print('ATENÇÃO: o arquivo está DEITADO. Confira se o vídeo precisa ser girado antes de seguir.')
    roda(['ffmpeg', '-y', '-v', 'error', '-i', src, '-an', '-vf', f'{tom}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={fps},format=yuv420p,setsar=1',
          '-c:v', 'libx264', '-crf', '10', '-g', '30', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', R / 'bruto.mp4'])
    grava_json(R / 'bruto.json', dict(fps=fps, dur=info(R / 'bruto.mp4')['dur'], origem=str(src)))
# aresample com first_pts=0: o som do iPhone começa uns 0,02 s depois da imagem e esse atraso não pode se perder
a = le_audio(src, 48000, 1, 'aresample=48000:first_pts=0'); a.astype(np.float32).tofile(R / 'bruto.f32')
a16 = le_audio(src, 16000, 1, 'aresample=16000:first_pts=0'); n = len(a16) // 160
e = 20 * np.log10(np.sqrt((a16[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9); lim = max(np.percentile(e, 5) + 8, np.percentile(e, 95) - 25); v = e > lim
il = []; k = 0
while k < n:   # ilha = som contínuo; pausa = 0,12 s ou mais de silêncio
    if v[k]:
        j = k
        while j < n and v[j:j + 12].any(): j += 1
        if j - k >= 6: il.append([k / 100, j / 100])
        k = j
    k += 1
ws, txt = transcreve(a16, 'Beatriz Galindo, advogada. Imóvel, herança, inventário, usucapião, matrícula, registro, ITBI, contrato.')
grava_json(R / 'fala.json', dict(ilhas=il, palavras=ws, limiar=float(lim)))
print(f'\nFALA (limiar {lim:.0f} dB). Corte sempre 0,05 a 0,10 s ANTES do início e DEPOIS do fim de uma ilha; ilha curta sem texto é respiro ou clique.')
for q, (x, y) in enumerate(il):
    t = ' '.join(w for p, r, w in ws if x - .15 <= (p + r) / 2 < (il[q + 1][0] - .15 if q + 1 < len(il) else 1e9))
    print(f'{x:7.2f} -{y:7.2f}  pausa {il[q + 1][0] - y if q + 1 < len(il) else 0:4.2f}  {t}')
for k, (p, r, w) in enumerate(ws):   # o Whisper esconde gagueira: escreve a frase limpa, mas uma palavra fica longa demais
    prox = ws[k + 1][0] if k + 1 < len(ws) else r
    if min(prox, r + .6) - p > .55 + .07 * len(w): print(f'PODE TER GAGUEIRA ou repetição em {p:.2f}-{prox:.2f} ("{w}" durou {min(prox, r + .6) - p:.1f} s): transcreva pedaços menores desse trecho antes de cortar')
