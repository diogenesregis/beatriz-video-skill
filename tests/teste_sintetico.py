# teste do começo ao fim sem material da cliente: parede com letreiro falso, rosto de domínio público (NASA) e voz do sistema.
# uso: python tests/teste_sintetico.py [pasta temporária]
import os, sys, shutil, subprocess, tempfile, platform, urllib.request
from pathlib import Path
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SK = Path(__file__).resolve().parent.parent; T = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()) / 'João Ação é teste'; T.mkdir(parents=True, exist_ok=True)   # acento e espaço de propósito
os.environ.update(BEATRIZ_RENDER=str(T / 'render'), BEATRIZ_PARTES=os.environ.get('BEATRIZ_PARTES', '2'), WHISPER_MODELO=os.environ.get('WHISPER_MODELO', 'small'), PYTHONUTF8='1', BEATRIZ_SEM_TRAVA='1')   # sem a trava: o teste precisa passar pela parede refeita
def roda(*c, **k): print('>', *[Path(str(x)).name for x in c][:6], flush=True); subprocess.run([str(x) for x in c], check=True, **k)
sis = next(f for f in ('C:/Windows/Fonts/arial.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f))
# marca falsa, com a mesma organização de pastas da verdadeira
M = T / 'Beatriz Galindo Advogada'; A = M / "LOGO E MARCA D'ÁGUA" / "MARCAS D'ÁGUA"; F = M / 'POST PADRÃO' / 'FONTE'; A.mkdir(parents=True, exist_ok=True); F.mkdir(parents=True, exist_ok=True)
for n in ('centurygothic.ttf', 'centurygothic_bold.ttf', 'TT Ramillas Trial Light.ttf'): shutil.copyfile(sis, F / n)
for n, (w, h) in {'04 - LOGOTIPO ALTERNATIVO.png': (1138, 394), '02 - LOGOTIPO PRINCIPAL.png': (1418, 738)}.items():
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); d.text((0, 0), 'LOGO\nTESTE', font=ImageFont.truetype(sis, h // 3), fill=(226, 194, 162, 255)); im.save(A / n)
# voz: espeak (pt-br) se houver; senão a voz do Windows ou do Mac
FR = ['Seu contrato foi assinado sem registro?', 'Isso pode trazer problema no futuro.', 'Existe uma solução chamada registro de imóvel.', 'Compartilhe esse vídeo com quem precisa.']; wav = []
esp = shutil.which('espeak-ng') or next((p for p in ('C:/Program Files/eSpeak NG/espeak-ng.exe',) if os.path.exists(p)), None)
for i, f in enumerate(FR):
    o = T / f'f{i}.wav'
    (T / 'frase.txt').write_text(f, encoding='utf-8')
    if esp: roda(esp, '-v', 'pt-br', '-s', '140', '-b', '1', '-w', o.name, '-f', 'frase.txt', cwd=T)   # nome relativo: o espeak não aceita acento no caminho
    elif platform.system() == 'Darwin': roda('say', '-v', 'Luciana', '-o', T / f'f{i}.aiff', f); roda('ffmpeg', '-y', '-v', 'error', '-i', T / f'f{i}.aiff', o)
    else: (T / 'f.ps1').write_text(f"Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile('{o}'); $s.Speak('{f}'); $s.Dispose()", encoding='utf-8-sig'); roda('powershell', '-ExecutionPolicy', 'Bypass', '-File', T / 'f.ps1')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(o), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-20', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True); wav.append(np.frombuffer(r.stdout, np.float32))
P = [np.zeros(48000, np.float32)]; t = 1.0; TP = []
for w in wav: TP.append((round(t - .06, 2), round(t + len(w) / 48000 + .08, 2))); P += [w, np.zeros(33600, np.float32)]; t += len(w) / 48000 + .7
a = np.concatenate(P) + np.random.default_rng(0).normal(0, 1e-4, sum(map(len, P))).astype(np.float32); a.tofile(T / 'a.f32'); D = len(a) / 48000
# imagem: parede vinho com letreiro cortado na borda + rosto da astronauta Eileen Collins (NASA, domínio público)
from skimage import data
r = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR); g = cv2.resize(r[:400, 60:400], None, fx=2.6, fy=2.6, interpolation=cv2.INTER_CUBIC); m = np.zeros(g.shape[:2], np.uint8); cv2.ellipse(m, (430, 330), (230, 330), 0, 0, 360, 255, -1); cv2.rectangle(m, (60, 700), (860, 1040), 255, -1); al = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[..., None] / 255
X, Y = np.meshgrid(np.linspace(0, 1, 1080), np.linspace(0, 1, 1920)); bg = np.stack([45 + 25 * X, 20 + 12 * X, 110 + 50 * (1 - X) + 20 * Y], -1).astype(np.float32); im = Image.fromarray(np.zeros((1920, 1080), np.uint8)); d = ImageDraw.Draw(im); ft = ImageFont.truetype(sis, 190); d.text((200, 20), 'LETREIRO', font=ft, fill=255); d.text((200, 230), 'CORTADO', font=ft, fill=255); l = np.asarray(im).astype(np.float32)[..., None] / 255; bg = bg * (1 - l) + np.float32([140, 180, 208]) * l
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', str(T / 'a.f32'), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt2020,zscale=t=arib-std-b67:m=bt2020nc:r=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'ultrafast', '-crf', '16', '-x265-params', 'log-level=error', '-tag:v', 'hvc1', '-color_trc', 'arib-std-b67', '-color_primaries', 'bt2020', '-colorspace', 'bt2020nc', '-c:a', 'aac', '-shortest', str(T / 'bruto ção.mov')], stdin=subprocess.PIPE); rg = np.random.default_rng(1)
for n in range(int(D * 30)):
    f = bg.copy(); dx, dy = int(8 * np.sin(n / 17)), int(6 * np.sin(n / 11)); y, x = 600 + dy, 110 + dx; h, w = g.shape[:2]; f[y:y + h, x:x + w] = f[y:y + h, x:x + w] * (1 - al) + g * al; p.stdin.write(np.clip(f + rg.normal(0, 1.5, f.shape), 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); assert p.wait() == 0   # HDR HLG 10 bits, como o iPhone dela grava
sys.path.insert(0, str(SK / 'scripts')); import comum; assert comum.info(T / 'bruto ção.mov')['hdr'], 'o bruto do teste deveria ser HDR'
# roteiro do teste: usa placa, tela do termo, banco, caixinha e cartela
PJ = T / 'Projeto ção'; py = sys.executable; roda(py, SK / 'scripts' / 'projeto_novo.py', PJ, '--marca', M); E = PJ / 'edit'
(E / 'src' / 'roteiro.py').write_text(f'''VEL = 1.12
FIM = 2.0
MUSICA = 1
FALAS = {[(a_, b_, f) for (a_, b_), f in zip(TP, FR)]!r}
RESPIRO = {{2: 0.5}}
PLANOS = [(0, 0, 'W'), (1, 0, 'M'), (1, 3, 'B:7'), (2, 0, 'C'), (2, 3, 'T'), (3, 0, 'W')]
BANCO = {{'7': (0, None, '')}}
LEGENDA = [None, 'Isso pode trazer *problema* | no futuro.', 'Existe uma solução | @', None]
PLACAS = [dict(tipo='caixinha', de=(0, 0), ate=(1, 0), linhas=[('titulo', 'Seu contrato foi', 0, 0, 2), ('titulo', 'assinado sem registro?', 0, 3, 5)]),
 dict(tipo='placa', de=(3, 0), ate=(4, 0), barra=(3, 3, 2), linhas=[('rotulo', 'COMPARTILHE', 3, 0, 0), ('titulo', 'ESSE VÍDEO', 3, 1, 2), ('apoio', 'com quem precisa', 3, 3, 5)])]
TELA = dict(fala=2, linhas=[('rotulo', 'CHAMADA', 3, 3), ('grande', 'Registro', 4, 4), ('grande', 'de imóvel', 5, 6)])
CARTELA = ['Para mais informações,', '*no perfil.*']
''', encoding='utf-8')
B = T / 'render' / PJ.name / 'banco'; B.mkdir(parents=True, exist_ok=True); roda('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:r=25:d=6', '-pix_fmt', 'yuv420p', B / '7.mp4'); roda('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'sine=f=220:d=8', B / '1.mp3')
roda(py, 'src/prepara.py', T / 'bruto ção.mov', cwd=E)
for s in ('parede', 'voz', 'monta', 'mix', 'revisa'): roda(py, f'src/{s}.py', cwd=E)
roda(py, 'src/entrega.py', 'Tésté ção', '1.5', cwd=E)
q = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames', '-of', 'csv=p=0', str(next((PJ / 'POSTAR').glob('*.mp4')))], capture_output=True, text=True, check=True).stdout; print(q); assert 'h264,1080,1920' in q and 'aac' in q
print('saídas em', PJ); print('TESTE OK')
