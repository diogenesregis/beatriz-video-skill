# Revisão obrigatória

`python src/revisa.py` mede. Depois, os olhos: abra as folhas em tamanho grande. Erro em miniatura passa batido.

1. **`pior_rosto.jpg`:** o momento em que o texto chega mais perto do rosto. Boca e queixo livres? Com folga negativa, troque o plano por W ou M ou tire uma linha.
2. **`emendas.jpg`:** último e primeiro quadro de cada corte. Procure legenda que sobrou, olho fechado longo, dois planos iguais, placa aparecendo pela metade.
3. **`varredura.jpg`:** leia como história. A imagem de banco combina com a frase? O letreiro está inteiro? Tem resto de letra ou mancha em volta do cabelo?
4. **Fala:** 95% ou mais igual ao roteiro com o Whisper grande. Diferença no fim de uma fala costuma ser corte comendo a palavra: aumente o fim em 0,1 s.
   - `PODE PARECER TRAVADO` no `voz.py` é obrigatório resolver: um estalo de boca antes da frase, seguido de silêncio com ela parada, faz o cliente achar que o vídeo travou.
5. **Sentido:** toda fala termina numa ideia fechada. O que foi cortado não fez falta?
6. **Som:** trilha de 15 a 18 LU abaixo da voz.
7. **Jurídico:** placa e legenda dizem só o que ela disse. Nome do instituto e grafia conferidos.

Conserto é no `roteiro.py`. Mudou FALAS, VEL ou RESPIRO: rode o `voz.py` de novo antes do `monta.py`.
