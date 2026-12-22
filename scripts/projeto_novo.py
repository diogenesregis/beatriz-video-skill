# projeto novo. uso: python "<pasta da skill>/scripts/projeto_novo.py" "<pasta do projeto>" [--marca "<pasta Beatriz Galindo Advogada>"]
# cria edit/ (src, fontes, marca, modelos, sons, verify) e POSTAR/. Não apaga nem troca roteiro que já exista.
# As fontes e os logos são da cliente e não vêm na skill: saem da pasta dela no OneDrive da agência.
import os, sys, shutil, unicodedata
from pathlib import Path
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
SK = Path(__file__).resolve().parent.parent; a = sys.argv[1:]; marca = None
if '--marca' in a: i = a.index('--marca'); marca = Path(a[i + 1]); del a[i:i + 2]
if not a: raise SystemExit('diga a pasta do projeto')
E = Path(a[0]).resolve() / 'edit'; nf = lambda s: unicodedata.normalize('NFC', s).lower()
for d in ('src', 'fontes', 'marca', 'modelos', 'sons', 'verify'): (E / d).mkdir(parents=True, exist_ok=True)
(E.parent / 'POSTAR').mkdir(exist_ok=True)
for f in (SK / 'scripts').glob('*.py'):
    if f.name == 'projeto_novo.py': continue
    o = E / 'src' / ('roteiro.py' if f.name == 'roteiro_modelo.py' else f.name)
    if o.name == 'roteiro.py' and o.exists(): continue
    shutil.copy2(f, o)
for d in ('modelos', 'sons'):
    for f in (SK / 'assets' / d).iterdir(): shutil.copy2(f, E / d / f.name)
def acha_marca():
    if os.environ.get('BEATRIZ_MARCA'): return Path(os.environ['BEATRIZ_MARCA'])
    h = Path.home(); rz = [Path(os.environ[k]) for k in ('OneDriveCommercial', 'OneDrive', 'OneDriveConsumer') if os.environ.get(k)] + list(h.glob('OneDrive*')) + list((h / 'Library' / 'CloudStorage').glob('OneDrive*'))
    rz += [p for p in h.iterdir() if p.is_dir() and not p.name.startswith('.') and p.name not in ('Library', 'AppData')]   # pasta compartilhada sincronizada fora do OneDrive pessoal
    for r in rz:
        for m in ('Beatriz Galindo Advogada', '*/Beatriz Galindo Advogada', '*/*/Beatriz Galindo Advogada'):
            try:
                for p in r.glob(m):
                    if (p / 'POST PADRÃO').exists() or any('LOGO' in q.name.upper() for q in p.iterdir()): return p
            except OSError: continue
marca = marca or acha_marca(); falta = []
QUER = {'fontes/gothic.ttf': ('centurygothic.ttf', ''), 'fontes/gothic_bold.ttf': ('centurygothic_bold.ttf', ''), 'fontes/serifa.ttf': ('tt ramillas trial light.ttf', ''),
        'marca/logo_letreiro.png': ('04 - logotipo alternativo.png', 'marcas d'), 'marca/logo_principal.png': ('02 - logotipo principal.png', 'marcas d')}   # os logos de fundo transparente ficam em MARCAS D'ÁGUA
arqs = [Path(r) / f for r, _, fs in os.walk(marca) for f in fs] if marca and marca.exists() else []
for o, (nome, pasta) in QUER.items():
    if (E / o).exists(): continue
    c = [f for f in arqs if nf(f.name) == nome and (not pasta or nf(f.parent.name).startswith(pasta))]
    if c: shutil.copyfile(c[0], E / o)   # copyfile: também baixa o arquivo que está só na nuvem
    else: falta.append(f'{o}  (arquivo "{nome}")')
print('projeto pronto em', E); print('marca:', marca or 'NÃO ACHEI a pasta da cliente')
if falta: print('FALTAM arquivos da marca:\n  ' + '\n  '.join(falta) + '\nPeça à pessoa o caminho da pasta "Beatriz Galindo Advogada" (fica em Identidade Visual Clientes, no OneDrive da agência) e rode de novo com --marca "<caminho>". Não troque por outra fonte.'); raise SystemExit(1)
print('próximo: entre na pasta edit e rode  python src/prepara.py "<bruto>"')
