# beatriz-video

Skill do Claude Code para os Reels da Beatriz Galindo Advocacia, no padrão aprovado em 22/12/2026. **Windows e Mac.**

## Instalar (instruções para o Claude)

O `SKILL.md` tem que ficar direto em `~/.claude/skills/beatriz-video/`.

Windows (PowerShell):
```powershell
git clone --depth 1 https://github.com/diogenesregis/beatriz-video-skill "$env:USERPROFILE\.claude\skills\beatriz-video"
```
Mac:
```bash
git clone --depth 1 https://github.com/diogenesregis/beatriz-video-skill ~/.claude/skills/beatriz-video
```
Já tem? `git -C <pasta> pull`. Depois siga `references/instalacao.md` (o teste é opcional). Se a skill não aparecer, abra uma conversa nova ou leia o `SKILL.md` direto.

As fontes e os logos da cliente não estão aqui. O `projeto_novo.py` pega da pasta dela no OneDrive da agência.

## Modelos incluídos
- `assets/modelos/yunet.onnx`: detector de rosto YuNet, OpenCV Zoo (licença MIT).
- `assets/modelos/modnet_q.onnx`: recorte de retrato MODNet, versão ONNX de Xenova/modnet (licença Apache 2.0).

`tests/teste_sintetico.py` roda a skill inteira com imagem e voz sintéticas. Passou num Windows limpo em 22/12/2026.
