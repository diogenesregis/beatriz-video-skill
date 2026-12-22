# entrega. uso: python src/entrega.py "TEMA DO VÍDEO" [segundo da capa]   -> POSTAR/ (vídeo grande + capa) e PREVIA 720p na pasta do projeto
import sys, shutil
from comum import *
R = pasta_render(); nome = 'BEATRIZ GALINDO - ' + sys.argv[1].upper(); (PROJ / 'POSTAR').mkdir(exist_ok=True)
shutil.copy2(R / 'final.mp4', PROJ / 'POSTAR' / f'{nome} - REELS.mp4')
if len(sys.argv) > 2: roda(['ffmpeg', '-y', '-v', 'error', '-ss', sys.argv[2], '-i', R / 'final.mp4', '-frames:v', '1', PROJ / 'POSTAR' / f'{nome} - CAPA (REELS).png'])
roda(['ffmpeg', '-y', '-v', 'error', '-i', R / 'final.mp4', '-vf', 'scale=720:-2', '-c:v', 'libx264', '-crf', '22', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', PROJ / f'PREVIA 720p - {sys.argv[1].upper()}.mp4'])
print('pronto em', PROJ / 'POSTAR')
