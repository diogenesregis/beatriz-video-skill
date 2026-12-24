---
name: beatriz-video
description: Edição dos Reels da Beatriz Galindo Advocacia (@beatrizgalindoadv, direito imobiliário, cliente mensalista) no padrão aprovado em 22/12/2026. Funciona no Windows e no Mac. Cobre a advogada falando pro celular, cor do HDR do iPhone, letreiro dourado da parede refeito inteiro, três enquadramentos que nunca deixam texto em cima do rosto, placas vinho com serifa, tela do termo jurídico, legenda que acende na palavra dita, imagens de banco do Magnific, trilha discreta, cartela "no perfil", caixinha de perguntas, revisão medida e entrega na pasta POSTAR. Use SEMPRE que o pedido envolver vídeo, Reels, corte, legenda, placa, capa, trilha ou card do Trello da Beatriz Galindo (ou "Dra. Beatriz", "BG Advocacia", herança, inventário, usucapião, ITBI ou contrato de imóvel da Beatriz), mesmo sem citar a skill.
---

# Reels da Beatriz Galindo

Este padrão existe pra o perfil ter uma cara só: **todo Reels da Beatriz sai daqui, sem inventar outro estilo.** A criatividade vai no gancho, nas imagens de banco e no ritmo, nunca em fonte, cor, posição ou efeito novo.

O erro que mais custa é texto em cima do rosto. Por isso o enquadramento é calculado e a revisão mede a distância entre o queixo e o texto.

## Antes de começar

- **Primeira vez no computador:** siga `references/instalacao.md`. No Windows o comando é `python`; no Mac, `python3`.
- Rode tudo de dentro da pasta `edit/` do projeto.
- Os arquivos pesados ficam fora do OneDrive, em `beatriz_render/<projeto>` na pasta do usuário.

## Fluxo

**0. Card e plano.** Leia o card do Trello (o bruto vem anexado). Depois do passo 2, mande um plano curto e **espere o OK antes de renderizar**: gancho, falas que saem e por quê, termo da tela cheia, placas, imagens de banco e duração.

**1. Projeto.** `python "<skill>/scripts/projeto_novo.py" "<pasta do projeto>"`. As fontes e os logos são da cliente e não vêm na skill: o script procura a pasta `Beatriz Galindo Advogada` no OneDrive da agência. Se não achar, peça o caminho e use `--marca`. Nunca troque a fonte por outra parecida.

**2. Bruto.** `python src/prepara.py "<bruto.mov>"`. Converte a cor, transcreve e lista cada trecho de som com início, fim e texto.
- Ela costuma repetir frase quando erra. Fica a última versão boa.
- Se duas frases dizem a mesma coisa, fica uma.
- O Whisper às vezes junta ou inventa palavra. Na dúvida, transcreva só o trecho.
- `PODE TER GAGUEIRA`: ela disse algo como "Sua família… sua família tem" ou "para regu… para regularizar", e o Whisper escreveu a frase limpa. Transcreva pedaços de 0,5 a 1 s, corte a tentativa errada e, se a emenda cair no meio da frase, cubra com imagem de banco: no rosto dela dá pulo.

**3. Enquadramento.** `python src/parede.py`. Mede o rosto no take inteiro, calcula os três planos e refaz o letreiro. **Abra `verify/enquadramento.jpg`:** o queixo fica acima da linha amarela e o letreiro aparece inteiro.
- Parede sem letreiro ou câmera na mão: o script mantém a parede como foi gravada.
- Letreiro já inteiro na gravação: rode `python src/parede.py original`.
- **O letreiro refeito fica menor que o real.** Avise quem aprova na primeira vez, e sugira que ela grave mais longe.

**4. Roteiro.** Edite `src/roteiro.py`. Ele vem com o modelo aprovado e explica cada campo. Depois `python src/voz.py`, que mostra o índice e a hora de cada palavra e avisa se alguma fala saiu cortada. Complete PLANOS, LEGENDA, PLACAS e TELA com esses índices.

**5. Imagens de banco e trilha.** `python src/banco.py video "termo em inglês"` monta a folha de opções; `baixa ID` e `baixa-musica 6559` baixam. Buscar e baixar é grátis. Gerar qualquer coisa gasta crédito: diga quanto e espere o OK.

**6. Conferir e renderizar.**
```
python src/monta.py quadros 0 2 4.5 7 10 13 16 20 24 28 32 36
python src/monta.py
python src/mix.py
python src/revisa.py
```
O render leva de 5 a 15 minutos, conforme o computador. Rode em segundo plano.

**7. Revisão obrigatória** (`references/revisao.md`). `REPROVADO` não se entrega. Com as medidas OK, ainda abra as três folhas em tamanho grande.

**8. Entrega.** `python src/entrega.py "TEMA" 2.2`. Sai o vídeo e a capa (o quadro do gancho completo) em `POSTAR/`, mais uma prévia leve. Mande a prévia pro Diógenes e **só suba no Trello depois do OK dele**: vídeo no card e card no topo de PARA APROVAÇÃO.

## O padrão (medidas em `references/identidade.md`)

| Elemento | Regra |
|---|---|
| Rosto | olhos no terço de cima, queixo acima de y 1185; **nenhum texto acima de y 1200** |
| Planos | W aberto com letreiro, M médio, C fechado; troca a cada 1,5 a 4 s, nunca dois iguais seguidos |
| Gancho | plano W + placa com a pergunta; as primeiras palavras já acesas no primeiro quadro |
| Placas | caixa vinho com fio dourado e serifa em caixa alta; cada palavra entra quando é dita; até 3 por vídeo |
| Tela do termo | uma por vídeo: o termo jurídico grande sobre a imagem dela desfocada em vinho, com 0,65 s de respiro |
| Legenda | Century Gothic Bold branca; o bloco aparece apagado e acende palavra a palavra; 1 ou 2 termos em dourado |
| Banco | 4 a 6 imagens de 1,5 a 2,5 s, ligadas ao que ela diz, com cara de Brasil |
| Fala | 1,12x, pausas curtas, corte só em silêncio |
| Trilha | lounge elegante, 17 LU abaixo da voz; sobe só na tela do termo e na cartela |
| Fim | cartela vinho com logo e "no perfil." |

## O que não fazer

- Texto, placa ou legenda encostando na boca ou no queixo, nem por um quadro.
- Letra amarela com contorno, palavra pulando, ícone, emoji, tela preta com texto, preto e branco desfocado. Nada disso é deste padrão.
- Rosto dela parado em silêncio. Respiro só com a tela do termo ou imagem de banco no ar.
- Imagem de banco com texto em inglês, dólar, placa "for sale" ou martelo de juiz.
- Prometer resultado. É advocacia: "pode", "dependendo do caso", "uma análise jurídica". As placas repetem o que ela diz, sem aumentar.

## Caixinha de perguntas

Mesmo padrão, trocando o gancho por `tipo='caixinha'` com a pergunta do seguidor, também abaixo do queixo. **Este desenho ainda não foi aprovado:** no primeiro vídeo de caixinha, mande um quadro pro Diógenes antes de renderizar.
