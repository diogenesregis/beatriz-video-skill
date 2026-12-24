# utilidades comuns (Windows e Mac): pastas, leitura de vídeo pelo ffmpeg, imagem com acento no caminho, rosto (YuNet), recorte (MODNet), Whisper, chave do Magnific
import os, sys, json, subprocess, platform, re
from pathlib import Path
import numpy as np
WIN = platform.system() == 'Windows'; MAC = platform.system() == 'Darwin'
for s_ in (sys.stdout, sys.stderr):
    try: s_.reconfigure(encoding='utf-8')
    except Exception: pass
SRC = Path(__file__).resolve().parent; EDIT = SRC.parent; PROJ = EDIT.parent
# arquivos pesados ficam FORA do OneDrive, numa pasta local por projeto
RENDER = Path(os.environ.get('BEATRIZ_RENDER') or Path.home() / 'beatriz_render') / PROJ.name
W, H, FPS = 1080, 1920, 30
COR_BRUTO = 'bt601'   # leitura do bruto que dá o vinho saturado do vídeo aprovado; não trocar

def pasta_render():
    for d in ('banco', 'partes', 'tmp'): (RENDER / d).mkdir(parents=True, exist_ok=True)
    return RENDER
def roda(cmd, **k):
    """roda um programa e para com a mensagem de erro dele se falhar"""
    r = subprocess.run([str(c) for c in cmd], capture_output=True, **k)
    if r.returncode: raise SystemExit('ERRO em ' + str(cmd[0]) + ':\n' + r.stderr.decode('utf-8', 'replace')[-1500:])
    return r
def le_json(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def grava_json(p, o): Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')
def imwrite(p, im, q=88):   # o cv2.imwrite do Windows falha com acento no caminho
    import cv2
    ext = Path(p).suffix; ok, b = cv2.imencode(ext, im, [1, q] if ext == '.jpg' else []); Path(p).write_bytes(b.tobytes())
def info(p):
    s = json.loads(roda(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames,color_transfer:format=duration', '-of', 'json', p]).stdout)
    v = s['streams'][0]; a, b = v['r_frame_rate'].split('/')
    return dict(w=v['width'], h=v['height'], fps=float(a) / float(b), dur=float(s['format']['duration']), hdr=v.get('color_transfer') in ('arib-std-b67', 'smpte2084'))
def le_audio(p, sr=48000, canais=1, af='anull'):
    r = roda(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-af', af, '-ac', canais, '-ar', sr, '-f', 'f32le', '-']); a = np.frombuffer(r.stdout, np.float32)
    return a if canais == 1 else a.reshape(-1, canais)

class Video:
    """quadro exato por índice, lido pelo ffmpeg (funciona com acento no caminho, no Windows e no Mac)"""
    def __init__(s, p, w, h, fps, matriz='bt709'): s.p, s.w, s.h, s.fps, s.mz, s.i, s.proc, s.q = str(p), w, h, fps, matriz, -1, None, None
    def _abre(s, i):
        s.fecha(); s.proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (i - .5) / s.fps):.6f}', '-i', s.p, '-an', '-vf', f'scale=in_color_matrix={s.mz}:in_range=tv,format=bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); s.i = i - 1
    def quadro(s, i):
        if i == s.i and s.q is not None: return s.q.copy()
        if s.proc is None or i <= s.i or i - s.i > 90: s._abre(i)
        while s.i < i:
            b = s.proc.stdout.read(s.w * s.h * 3)
            if len(b) < s.w * s.h * 3:
                if s.q is None: raise SystemExit(f'fim do vídeo {s.p} no quadro {i}')
                return s.q.copy()   # passou do fim: segura o último
            s.i += 1; s.q = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3)
        return s.q.copy()
    def fecha(s):
        if s.proc: s.proc.kill(); s.proc.stdout.close(); s.proc.wait(); s.proc = None

def modelo(nome):
    p = EDIT / 'modelos' / nome
    return p if p.exists() else SRC.parent / 'assets' / 'modelos' / nome
_c = {}
def rosto(f):
    """maior rosto do quadro BGR: dict(x, y, w, h, olhos, boca, queixo) em pixels do quadro, ou None"""
    import cv2
    esc = 640 / max(f.shape[:2]); g = cv2.resize(f, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA); h, w = g.shape[:2]
    if 'yu' not in _c: _c['yu'] = cv2.FaceDetectorYN.create('onnx', np.frombuffer(modelo('yunet.onnx').read_bytes(), np.uint8), np.zeros(0, np.uint8), (w, h), .7)
    _c['yu'].setInputSize((w, h)); r = _c['yu'].detect(g)[1]
    if r is None: return None
    r = max(r, key=lambda v: v[2] * v[3])[:14] / esc
    ol, bo = (r[5] + r[7]) / 2, (r[11] + r[13]) / 2
    return dict(x=float(r[0]), y=float(r[1]), w=float(r[2]), h=float(r[3]), cx=float((r[4] + r[6] + r[10] + r[12]) / 4), olhos=float(ol), boca=float(bo), queixo=float(bo + .62 * (bo - ol)))
def recorte(f):
    """máscara 0-1 da pessoa (MODNet), do tamanho do quadro BGR recebido"""
    import cv2, onnxruntime as ort
    if 'mn' not in _c:
        o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('BEATRIZ_FIOS', '2')); o.log_severity_level = 3
        _c['mn'] = ort.InferenceSession(modelo('modnet_q.onnx').read_bytes(), o, providers=['CPUExecutionProvider'])
    h, w = f.shape[:2]; k = 384 / min(h, w); tw, th = int(round(w * k / 32)) * 32, int(round(h * k / 32)) * 32
    x = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 127.5 - 1
    m = _c['mn'].run(None, {_c['mn'].get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    return np.clip(cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR), 0, 1)

def transcreve(a16, prompt=None):
    """Whisper local (grátis). a16 = áudio 16 kHz mono float32. Devolve [(ini, fim, palavra)] e o texto. Mac: mlx-whisper se houver; Windows: faster-whisper."""
    mod = os.environ.get('WHISPER_MODELO', 'large-v3')
    if MAC and mod == 'large-v3':
        try:
            import mlx_whisper
            r = mlx_whisper.transcribe(a16, path_or_hf_repo='mlx-community/whisper-large-v3-mlx', language='pt', word_timestamps=True, condition_on_previous_text=False, **({'initial_prompt': prompt} if prompt else {}))
            return [(float(x['start']), float(x['end']), x['word'].strip()) for s in r['segments'] for x in s.get('words', [])], r['text'].strip()
        except ImportError: pass
    from faster_whisper import WhisperModel
    if 'fw' not in _c:
        try: _c['fw'] = WhisperModel(mod, device='cuda', compute_type='float16'); list(_c['fw'].transcribe(np.zeros(16000, np.float32), language='pt')[0])
        except Exception: _c['fw'] = WhisperModel(mod, device='cpu', compute_type='int8')
    s = list(_c['fw'].transcribe(a16, language='pt', word_timestamps=True, condition_on_previous_text=False, initial_prompt=prompt, vad_filter=False)[0])
    return [(w.start, w.end, w.word.strip()) for x in s for w in (x.words or [])], ' '.join(x.text.strip() for x in s)

def fonte_qa(tam):
    from PIL import ImageFont
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, tam)
    return ImageFont.load_default()
def chave_magnific():
    """chave da API do Magnific, nunca gravada em arquivo nem impressa: variável MAGNIFIC_API_KEY ou cofre do sistema (Windows: Gerenciador de Credenciais, Mac: Keychain)"""
    k = os.environ.get('MAGNIFIC_API_KEY')
    if k: return k.strip()
    if MAC:   # antes do keyring: ele pode ficar parado esperando uma janela de permissão
        r = subprocess.run(['security', 'find-generic-password', '-s', 'magnific-api-key', '-w'], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip(): return r.stdout.strip()
    try:
        import keyring
        for u in ('cab', os.environ.get('USERNAME') or os.environ.get('USER') or ''):
            k = keyring.get_password('magnific-api-key', u)
            if k: return k.strip()
    except Exception: pass
    raise SystemExit('chave do Magnific não encontrada. A pessoa guarda uma vez, no terminal:  python -m keyring set magnific-api-key cab')
