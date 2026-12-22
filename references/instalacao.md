# Instalação (uma vez por computador)

O Claude faz tudo isto sozinho quando a pessoa pede "prepara meu computador pra skill beatriz-video". Tudo é gratuito.

## Windows 10/11
1. **Python 3.11 a 3.13:** `winget install Python.Python.3.12`. Feche e abra o terminal.
2. **ffmpeg completo:** `winget install Gyan.FFmpeg`. Confira: `ffmpeg -hide_banner -filters | findstr zscale` tem que mostrar uma linha. Sem `zscale`, o vídeo HDR do iPhone não converte.
3. **Bibliotecas:** `python -m pip install -r "<pasta da skill>\requirements.txt"`.
4. **Transcrição:** o modelo `large-v3` do Whisper (~3 GB) baixa sozinho no primeiro uso. Com placa NVIDIA usa a placa; sem ela, um take de 80 s leva alguns minutos. Computador fraco: `WHISPER_MODELO=medium`, com mais conferência no texto.
5. **Chave do Magnific** (só pra baixar imagem e trilha do banco grátis): a própria pessoa roda `python -m keyring set magnific-api-key cab` e cola a chave no terminal. Fica no Gerenciador de Credenciais. Nunca peça a chave no chat.
6. **Pasta da cliente:** `Identidade Visual Clientes\Beatriz Galindo Advogada`, no OneDrive da agência, tem que estar sincronizada. Se ela fica num lugar diferente, use `--marca` ou crie a variável `BEATRIZ_MARCA`.
7. Se aparecer caractere estranho no terminal: `setx PYTHONUTF8 1` e abra de novo.

No Git Bash a variável vai na frente (`WHISPER_MODELO=medium python src/voz.py`). No PowerShell: `$env:WHISPER_MODELO="medium"; python src/voz.py`.

## Mac
`brew install ffmpeg` e, num ambiente separado, `python3 -m venv ~/beatriz-venv && ~/beatriz-venv/bin/pip install -r <skill>/requirements.txt mlx-whisper`. O `mlx-whisper` é opcional e deixa a transcrição mais rápida em chip Apple. Confira se o ffmpeg tem `zscale`.

## Ajustes
- `BEATRIZ_RENDER`: outra pasta pros arquivos pesados (um projeto ocupa de 1 a 3 GB).
- `BEATRIZ_PARTES`: quantas partes renderizam ao mesmo tempo. Com menos de 16 GB de memória, use 2.

## Teste (opcional)
Precisa de um componente a mais: `python -m pip install scikit-image`. Depois, `python "<skill>/tests/teste_sintetico.py"` faz um vídeo curto do começo ao fim, sem material da cliente e sem chave. Se terminar com `TESTE OK`, está tudo pronto.
