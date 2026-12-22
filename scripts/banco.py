# banco grátis do Magnific: buscar e baixar NÃO gasta crédito. Gerar qualquer coisa gasta: avise o custo e espere o OK.
#   python src/banco.py video "casa antiga brasil" "signing document"   -> verify/busca_<termo>.jpg (folha com os ids)
#   python src/banco.py baixa 10967323 2390807                          -> pasta local de render/banco
#   python src/banco.py musica "elegant lounge"   |   python src/banco.py baixa-musica 6559
import sys, io, re, json, shutil, urllib.request, urllib.parse
from comum import *
API = 'https://api.magnific.com/v1'; R = pasta_render(); K = None
def get(url, bruto=False, chave=True):
    global K
    if chave and K is None: K = chave_magnific()
    with urllib.request.urlopen(urllib.request.Request(url, headers={'x-magnific-api-key': K, 'Accept-Language': 'pt-BR'} if chave else {}), timeout=120) as f: b = f.read()
    return b if bruto else json.loads(b.decode('utf-8'))
lista = lambda j: j.get('data') or j.get('results') or [] if isinstance(j, dict) else j
def baixa(tipo, i, saida):
    if saida.exists() and saida.stat().st_size > 10000: print('já tem', saida); return
    j = get(f'{API}/{tipo}/{i}/download'); d = j.get('data', j); u = d.get('url') or d.get('download_url') if isinstance(d, dict) else None
    u = u or re.findall(r'https?://[^"\s]+', json.dumps(j))[0]; tmp = saida.with_suffix('.parte')
    with urllib.request.urlopen(u, timeout=300) as r, open(tmp, 'wb') as f: shutil.copyfileobj(r, f)
    tmp.replace(saida); print(i, round(saida.stat().st_size / 1e6, 1), 'MB ->', saida)
if __name__ == '__main__':
    if len(sys.argv) < 3: raise SystemExit(Path(__file__).read_text(encoding='utf-8').split('import')[0])
    cmd, termos = sys.argv[1], sys.argv[2:]
    if cmd == 'video':
        from PIL import Image, ImageDraw
        fnt = fonte_qa(13); (EDIT / 'verify').mkdir(exist_ok=True)
        for t in termos:
            cs = []
            for it in lista(get(f'{API}/videos?' + urllib.parse.urlencode({'term': t, 'page': 1, 'order': 'relevance'})))[:18]:
                th = [x for x in it.get('thumbnails', []) if x.get('width', 0) >= 400] or it.get('thumbnails', [])
                try: im = Image.open(io.BytesIO(get(th[0]['url'], True, False))).convert('RGB')
                except Exception: continue
                im.thumbnail((300, 180)); c = Image.new('RGB', (300, 220)); c.paste(im, ((300 - im.width) // 2, 0)); d = ImageDraw.Draw(c)
                d.text((3, 182), (it.get('name') or '')[:44], font=fnt, fill='white'); d.text((3, 200), f"{it['id']} {str(it.get('duration', ''))[3:]} {it.get('aspect_ratio', '')} {it.get('quality', '')}", font=fnt, fill=(255, 220, 0)); cs.append(c)
            S = Image.new('RGB', (1800, 220 * max(1, (len(cs) + 5) // 6)))
            for k, c in enumerate(cs): S.paste(c, (k % 6 * 300, k // 6 * 220))
            o = EDIT / 'verify' / ('busca_' + re.sub(r'[^a-z0-9]+', '_', t.lower())[:40] + '.jpg'); S.save(o, quality=82); print(t, '->', o, len(cs), 'opções')
    elif cmd == 'musica':
        for t in termos:
            for it in lista(get(f'{API}/music?' + urllib.parse.urlencode({'q': t})))[:15]:
                n = lambda v: ', '.join(x.get('name', '') if isinstance(x, dict) else str(x) for x in v) if isinstance(v, list) else (v or '')
                print(f"{it.get('id')} | {it.get('title') or it.get('name')} | {it.get('time') or it.get('duration')} | {n(it.get('genres'))} | {n(it.get('moods'))}")
    elif cmd == 'baixa': [baixa('videos', i, R / 'banco' / f'{i}.mp4') for i in termos]
    elif cmd == 'baixa-musica': [baixa('music', i, R / 'banco' / f'{i}.mp3') for i in termos]
