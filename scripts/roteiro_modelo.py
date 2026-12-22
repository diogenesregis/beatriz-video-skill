# ROTEIRO do vídeo. Este é o modelo aprovado (22/12/2026), com textos neutros no lugar dos reais. Troque tudo pelo vídeo novo.
# Tempos das FALAS em segundos do BRUTO (python src/prepara.py mostra as ilhas de som). Índice de palavra começa em 0 (python src/voz.py mostra).
VEL = 1.12                      # velocidade da fala
FIM = 3.4                       # cartela final (s)
MUSICA = 6559                   # id do banco grátis do Magnific ("Apricots", lounge elegante)

# (início, fim, texto exato). Uma fala por frase ou oração completa; o corte cai em silêncio de verdade.
FALAS = [
    (1.06, 3.82, 'Aqui entra a pergunta que abre o vídeo?'),
    (3.92, 7.74, 'Aqui entra a resposta curta em uma frase.'),
    (8.20, 10.90, 'Aqui começa a situação do cliente,'),
    (11.10, 15.57, 'mas aparece o problema que ele não esperava.'),
    (29.08, 34.88, 'Quando isso acontece, há uma saída chamada termo jurídico principal.'),
    (38.13, 41.60, 'que o pedido seja decidido pela justiça,'),
    (41.82, 44.82, 'mesmo sem a concordância de todos.'),
    (73.08, 79.76, 'Compartilhe esse vídeo com quem precisa saber disso.'),
]
RESPIRO = {4: 0.65}             # pausa depois da fala 4: só quando a TELA está no ar, nunca no rosto dela

# planos: (fala, palavra que abre o plano, tipo). W aberto com letreiro | M médio | C fechado | T tela de termo | 'B:id' imagem de banco
# troque de plano a cada 1,5 a 4 s e nunca repita o mesmo enquadramento em seguida
PLANOS = [
    (0, 0, 'W'), (1, 0, 'C'), (2, 0, 'M'), (2, 3, 'B:10967323'), (3, 0, 'B:2390807'), (3, 4, 'M'),
    (4, 0, 'C'), (4, 3, 'T'), (5, 0, 'W'), (6, 0, 'M'), (7, 0, 'W'),
]
# imagens de banco: id: (início em s, centro x do recorte vertical no arquivo original ou None = meio, 'topo' se tem rosto)
BANCO = {
    '10967323': (0.3, 930, ''),        # casa colonial brasileira
    '2390807': (0.2, 2480, 'topo'),    # homem sério de braços cruzados
}

# legenda por fala: '|' separa os blocos, *...* fica dourado, '@' = daqui em diante a TELA ou a PLACA mostra o texto, None = sem legenda
LEGENDA = [
    None,
    'Aqui entra a resposta curta | em *uma frase.*',
    'Aqui começa | a situação do *cliente,*',
    'mas aparece o problema | que ele *não esperava.*',
    'Quando *isso acontece,* | @',
    None,
    None,
    '*Compartilhe* esse vídeo | com quem precisa saber disso.',
]

# placas: de = (fala, palavra), ate = (fala, palavra) onde ela sai (sempre num corte; (número de falas, 0) = fim do vídeo falado). Só em plano W ou M.
# linhas: (estilo, 'TEXTO', fala, primeira palavra, última palavra) -> cada palavra entra quando é dita
# estilos: rotulo (pequeno, dourado), titulo (serifa creme), destaque (serifa dourada), apoio (linha fina)
PLACAS = [
    dict(tipo='gancho', de=(0, 0), ate=(1, 0), linhas=[('titulo', 'AQUI ENTRA', 0, 0, 1), ('titulo', 'A PERGUNTA QUE', 0, 2, 4), ('destaque', 'ABRE O VÍDEO?', 0, 5, 7)]),
    dict(tipo='placa', de=(5, 0), ate=(7, 0), linhas=[('rotulo', 'O PEDIDO PODE SER', 5, 1, 3), ('titulo', 'DECIDIDO', 5, 4, 4), ('titulo', 'PELA JUSTIÇA', 5, 5, 6), ('apoio', 'mesmo sem a concordância de todos', 6, 0, 5)]),
    # barra=(n, fala, palavra): uma barra que se divide em n partes na palavra dita. Ex.: barra=(3, 9, 7)
    # tipo='caixinha': pergunta do seguidor em caixa branca. AINDA NÃO APROVADA: mostrar ao Diógenes antes de postar
]
# tela cheia do termo-chave (plano 'T'), no máximo uma por vídeo
TELA = dict(fala=4, linhas=[('rotulo', 'HÁ UMA SAÍDA CHAMADA', 3, 6), ('grande', 'Termo jurídico', 7, 8), ('grande', 'principal', 9, 9)])

CARTELA = ['Para mais informações,', 'nossos canais de atendimento', 'estão disponíveis', '*no perfil.*']
