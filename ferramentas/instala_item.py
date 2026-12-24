# -*- coding: utf-8 -*-
u"""Poe a entrada de um item NOSSO no `itemInfo.lua` do cliente.

    python instala_item.py              # aplica (faz backup antes)
    python instala_item.py --verificar  # so relata, nao grava
    python instala_item.py <itemInfo.lua> [--verificar]

O `itemInfo.lua` e a tabela que da nome, descricao e arte a cada item do lado do
cliente. Sem entrada la, um item novo do servidor aparece sem nome e o cliente
reclama. Ele NAO e alcancado por `@reloaditemdb`: e lido uma vez, na
inicializacao, entao toda mudanca exige fechar e reabrir o cliente.

Por que isto e um script e nao uma edicao a mao: o arquivo tem 22 MB, esta em
ANSI, e os `resourceName` sao bytes CP949 coreanos. Editor ou ferramenta que
assuma UTF-8 reescreve esses bytes e corrompe as ~26 mil entradas de uma vez,
sem dar erro nenhum - o estrago so aparece no jogo, e depois de fechado nao da
para saber o que era. Aqui e tudo `rb`/`wb`, byte a byte, sem decodificar nada.

E tambem por isso o `cliente\\` estar fora do git nao e problema: o gerador fica
versionado, a saida nao. Rodar este script reconstroi a alteracao num cliente
novo.

Idempotente: se a entrada ja existe identica, nao faz nada; se existe diferente,
substitui o bloco inteiro. Rodar duas vezes nunca duplica.

Roda em Python 2.7 (`C:\\Python27\\python.exe`).
"""
import os
import re
import shutil
import sys
import time

ITEMINFO = os.path.join(r'C:\GuerraDoEmperium\cliente',
                        'SystemEN', 'LuaFiles514', 'itemInfo.lua')


# Fica aqui em cima, e nao la embaixo com o resto do codigo, porque a receita
# das Caixas de Primeiros Socorros e MONTADA em tempo de carga do modulo e
# pode levantar `Erro` antes de a primeira funcao ser chamada.
class Erro(Exception):
    pass


# --------------------------------------------------------------- a receita
#
# Um dicionario por item. Acrescentar item e editar esta tabela, nao o codigo.
#
#   id        o mesmo ID do db/guerra/item_db.yml. Os dois lados TEM que bater:
#             o servidor manda o numero, o cliente procura por ele aqui.
#   nome      o que aparece no inventario. Literal `u'...'`, COM acento: o
#             texto e gravado em cp1252, a mesma codificacao em que o bRO
#             entrega os dele e a que o cliente desenha por causa do patch
#             AlwaysAscii. Ver PENDENCIAS.md, secao "Acentuacao no dialogo".
#   descricao um PARAGRAFO por elemento, nao uma linha de tela. O cliente
#             dobra o texto sozinho na largura da caixa, entao nao ha por que
#             quebrar a mao: quebrar so onde a quebra significa alguma coisa
#             (um item de lista, uma regua, a ficha de Tipo/Peso no fim).
#             Medido em 2026-08-07 contra o `iteminfo_new.lub` do bRO, que
#             entrega a descricao do Emperium (714) numa unica string de 349
#             caracteres e a do Bat-Katar (1298) em 444 - e o bRO esta no ar.
#             O monte de linhas de exatos 60 caracteres do itemInfo.lua e
#             convencao manual velha do kRO, nao um teto do cliente.
#             "____..." e a regua separadora que o proprio arquivo usa, e
#             `^RRGGBB` troca a cor.
#   covas     quantas covas de carta o item tem. OPCIONAL, zero se faltar.
#             E o que poe o "[1]" no fim do nome e o que faz a janela
#             de encaixe de carta enxergar a cova. TEM que bater com o
#             `Slots:` do item_db - o servidor manda o numero, o
#             cliente desenha o que estiver escrito aqui, e divergir
#             nao da erro nenhum.
#   visual    o id de visual (o `View:` do item_db). OPCIONAL, zero se
#             faltar. So peca de cabeca e de manto usa; para o resto
#             zero e o valor certo.
#   arte_de   ID de outro item de quem copiamos o `resourceName`, BYTE A BYTE.
#             O `resourceName` e so um nome de recurso: nada impede dois IDs
#             apontarem para o mesmo desenho, e assim nao precisamos criar
#             icone, imagem de collection nem sprite de chao. Quando um item
#             nosso for merecer arte exclusiva, ai entra o instala_visual.py.
#             Copiar em tempo de execucao, e nao colar os bytes aqui, e o que
#             garante que eles cheguem intactos.
#   recurso   o `resourceName` POR EXTENSO, no lugar de `arte_de`. So ASCII -
#             nome coreano continua sendo caso de `arte_de`. Existe para o caso
#             "traduzir entrada alheia SEM mexer na arte": ali `arte_de`
#             apontando para o proprio item parece a resposta obvia e e uma
#             armadilha, porque o script se le a si mesmo e uma rodada ruim
#             vira a fonte da rodada seguinte. Ver a nota do 19272.

ITENS = [
    {
        'id': 30999,
        'nome': u'Maçã da Inocência',
        'arte_de': 512,                     # a Maca comum
        'descricao': [
            u'Ao adentrar em Valhalla caída o viajante recebe uma maçã',
            u'que simboliza a inocência na renovação.',
            u'Optar por atalhos pode fazer com que a maçã desapareça.',
            u'_______________________',
            u'Pode ser concedida ao Deus da Guerra no level máximo em',
            u'troca de melhorias.',
            u'_______________________',
            u'^0000CCTipo:^000000 Etc',
            u'^0000CCPeso:^000000 1',
        ],
    },
    {
        'id': 30998,
        'nome': u'Moeda Nova',
        'arte_de': 6080,                    # a Moeda Manuk
        # Uma linha por UNIDADE DE SENTIDO, e nao por largura: o paragrafo
        # inteiro cabe numa string so. Quem dobra o texto na caixa e o
        # cliente - medido em 2026-08-07 contra o iteminfo_new.lub do bRO,
        # que entrega a descricao do Emperium (714) numa unica linha de 349
        # caracteres e a do Bat-Katar (1298) em 444. Ver o LEIAME.md.
        'descricao': [
            u'A moeda do reino anterior estava corrompida, e por isso criar uma nova moeda foi a primeira coisa que a Ordem fez quando vieram salvar Rune Midgard.',
            u'_______________________',
            u'- Todo cidadão ganha 10 moedas por dia pelo Logue e Ganhe.',
            u'- As moedas também podem ser obtidas em troca de Flores Visionárias (MVP);',
            u'- As moedas também podem ser obtidas em troca de Moedas do Explorador;',
            u'- As moedas também podem ser obtidas em troca de Caveira Humana;',
            u'_______________________',
            u'Novos serviços aceitam a moeda.',
            u'^FF0000Não tente vender em NPCs comuns!^000000',
            u'_______________________',
            u'^0000CCTipo:^000000 Etc',
            u'^0000CCPeso:^000000 0',
        ],
    },
    # As duas caixas da Maquina, 2026-08-07. Elas nao sao item de jogo novo:
    # sao EMBALAGEM. A loja de troca (npc/guerra/barters_guerra.yml) cobra por
    # unidade, entao "5 por 1 Moeda" so existe se as 5 forem um item so.
    # Dezesseis das dezoito linhas daquela loja usam caixa que o bRO ja tinha
    # pronta; estas duas sao as que faltavam. Ver db/guerra/item_db.yml.
    #
    # O texto segue a VOZ DAS CAIXAS DO bRO, e nao a das duas entradas acima:
    # primeira linha "Uma caixa contendo N ...", depois o efeito do conteudo.
    # Foi lido do iteminfo_new.lub (13610, 16395, 16262) para nao inventar
    # forma nova para um item que o jogador vai ver ao lado de quinze irmaos.
    {
        'id': 30997,
        'nome': u'Cx. Bênção do Ferreiro (5)',
        # A caixa de 3 do bRO. Copiar a arte dela e nao a MECANICA e
        # deliberado: aquela entrega por `getgroupitem`, e sorteio aqui nao
        # faz sentido nenhum.
        'arte_de': 101047,
        'descricao': [
            u'Uma caixa contendo 5 Bênçãos do Ferreiro.',
            u'^000088Garrafa mágica que só pode ser usada junto com outros minérios na hora de refinar. Em casos de falha, você não perderá o equipamento e o refino atual, mas esse item será consumido independente do resultado.^000000',
            u'_______________________',
            u'A janela de refino exige a Bênção para passar de +7, e a quantidade cresce rápido: +8 pede 1, +9 pede 2, e daí 4, 7, 11, 16 e 22.',
            u'_______________________',
            u'^0000CCTipo:^000000 Caixa',
            u'^0000CCPeso:^000000 0',
        ],
    },
    {
        'id': 30996,
        'nome': u'Cx. Poção de Guyak (30)',
        # A PROPRIA Poção de Guyak (12710), desde 2026-08-12, a pedido: a
        # caixa passa a ter a cara do que tem dentro.
        #
        # Ate entao era a arte da caixa de 20 do bRO (Guyak_Pudding_20_Box,
        # 22668) - aquele ITEM foi reprovado por trazer 20 e por ter nome
        # COREANO no itemInfo.lua, e so a arte tinha sido aproveitada. O
        # desenho dela e a caixa generica de consumivel, igual a de meia
        # duzia de irmas da mesma loja, e por isso nao dizia nada.
        #
        # As duas fontes tem "4 de 4 ok" no estado_item.py; a troca e de
        # gosto, nao de disponibilidade.
        'arte_de': 12710,
        'descricao': [
            u'Uma caixa contendo 30 Poções de Guyak.',
            u'^000088Duplica a velocidade de movimento por 5 minutos.^000000',
            u'_______________________',
            u'A produção desse consumível se tornou muito mais eficiente desde que decidiram fazer poções com Guyak, em vez de pudins. O efeito ainda é o mesmo!',
            u'_______________________',
            u'^0000CCTipo:^000000 Caixa',
            u'^0000CCPeso:^000000 0',
        ],
    },
    # O trofeu da arena, 2026-08-08. A fonte existe desde o mesmo dia: o
    # OnPCKillEvent do npc/guerra/honra_de_combate.txt. A segunda linha da
    # descricao MUDOU em 2026-08-30, quando a arena ficou com uma regra so -
    # ela prometia "reputacao positiva", e isso deixou de ser verdade. O texto
    # daqui e o certo; o cliente so recebe rodando esta ferramenta e
    # publicando patch. Ver db/guerra/item_db.yml, entrada 30995, e
    # PENDENCIAS.md.
    {
        'id': 30995,
        'nome': u'Caveira Humana',
        # A Caveira comum (Skull_), que tem os 4 arquivos completos neste
        # cliente - `estado_item.py --id 7420` da "4 de 4 ok". Copiar o
        # resourceName dela poupa criar arte para um item que e, no desenho,
        # exatamente a mesma caveira.
        'arte_de': 7420,
        'descricao': [
            u'Caveira humana de um jogador morto em combate.',
            u'_______________________',
            u'Essa caveira só cai de jogadores no level máximo dentro da Arena de Prontera.',
            u'_______________________',
            u'^0000CCTipo:^000000 Etc',
            u'^0000CCPeso:^000000 0',
        ],
    },
    # O premio de guerra, 2026-08-13. Como a Caveira acima, ele ainda nao tem
    # fonte: nada no servidor o entrega. Ver db/guerra/item_db.yml, entrada
    # 30994, para o porque de cada numero - e para o porque do NOME, que era
    # para ser "Bolinho de Arroz" e nao pode: 555, 564 e 7613 ja se chamam
    # assim neste itemInfo.lua.
    {
        'id': 30994,
        'nome': u'Rolinho de Arroz',
        # O 555 (Rice_Cake), que o cliente chama de "Bolinho de Arroz" e tem
        # "4 de 4 ok" no estado_item.py. A MECANICA vem do 14524, o
        # consumivel de guerra do bRO; so o desenho vem daqui, porque era o
        # bolinho de arroz que o pedido tinha em mente.
        'arte_de': 555,
        'descricao': [
            u'Bolinho de arroz prensado que os cozinheiros da Ordem preparam na véspera da Guerra do Emperium. Só chega às mãos de quem ainda estava de pé no fim dela.',
            u'_______________________',
            u'^000088Recupera 100% do HP e do SP.^000000',
            u'^000088Não tem tempo de recarga.^000000',
            u'_______________________',
            u'^FF0000Prêmio de guerra: não pode ser negociado, vendido nem largado no chão.^000000',
            u'_______________________',
            u'^0000CCTipo:^000000 Consumível',
            u'^0000CCPeso:^000000 1',
        ],
    },
    # A TINTA PARA PAREDE INFINITA (30993), 2026-08-27. O insumo que nao
    # acaba das sete habilidades de Trapaceiro/Renegado que gastam Tinta
    # para Parede. Quem a carrega tem o requisito de Tinta ZERADO - a
    # habilidade passa na checagem e nada e descontado. A regra e nossa e
    # esta em src/custom/tinta_infinita.hpp; ver CLAUDE.md secao 2.
    #
    # A arte vem da PROPRIA Tinta para Parede (6123), e a escolha e o
    # ponto do item: e a mesma tinta, e o jogador tem de reconhece-la de
    # imediato na mochila. Item nosso com desenho proprio seria trabalho de
    # instala_visual.py sem ganho nenhum aqui.
    {
        'id': 30993,
        'nome': u'Tinta para Parede Infinita',
        'arte_de': 6123,                    # a Tinta para Parede comum
        'descricao': [
            u'Um pote de tinta que não seca e não acaba. Enquanto estiver na bolsa, nenhuma pintura consome tinta.',
            u'_______________________',
            u'^000088Substitui a Tinta para Parede em todas as habilidades que a exigem, e não é consumida ao usá-las.^000000',
            u'^000088O Pincel de Grafite continua sendo necessário, a menos que se carregue o Pincel do Infinito.^000000',
            u'_______________________',
            u'^0000CCTipo:^000000 Etc',
            u'^0000CCPeso:^000000 1',
        ],
    },
    # O PINCEL DO INFINITO (30992), 2026-08-28. O irmao da Tinta Infinita, e
    # a primeira receita desta tabela com ARTE PROPRIA de verdade.
    #
    # POR QUE NAO DEU PARA USAR `arte_de`, que resolveu as dez receitas
    # anteriores: aqui o item novo e o item velho fazem A MESMA COISA. A Tinta
    # Infinita podia usar o desenho da Tinta comum porque o jogador nunca tem
    # as duas com a mesma funcao ativa; o Pincel do Infinito senta na mochila
    # ao lado do Pincel de Maquiagem e do Pincel de Grafite, e tres pinceis
    # identicos e um problema de leitura, nao de estetica.
    #
    # A arte saiu do `doura_arte.py`: os quatro arquivos do 6121, recoloridos
    # para ouro pela luminancia (o volume da peca original fica intacto) mais
    # uma aura na ponta, que e o que a descricao promete. Sao arquivos soltos
    # em `cliente/data/`, que vencem o GRF pelo DataFolderFirst - ou seja
    # MUDANCA DE CLIENTE, que vai por patch. Reverter e apagar.
    #
    # Por isso o campo aqui e `recurso` e nao `arte_de`: o nome do recurso e
    # nosso e e ASCII, entao nao ha byte CP949 a copiar de ninguem.
    {
        'id': 30992,
        'nome': u'Pincel do Infinito',
        'recurso': 'pincel_do_infinito',
        'descricao': [
            u'Pincel feito com minerais de um meteoro de alto impacto, banhado a ouro. Possui uma aura que se materializa na ponta.',
            u'',
            u'Usado para pinturas de rosto, corporais e de parede, infinito.',
            u'_______________________',
            u'^000088Substitui o Pincel de Maquiagem e o Pincel de Grafite, e dispensa a Tinta para Pele em todas as habilidades que a exigem.^000000',
            u'^000088Não é consumido ao usá-las.^000000',
            u'^000088A Tinta para Parede continua sendo necessária.^000000',
            u'_______________________',
            u'^0000CCTipo:^000000 Etc',
            u'^0000CCPeso:^000000 1',
        ],
    },
    # A MOEDA DE NATAL (30991), 2026-12-23. A moeda do Evento de Natal: o
    # Papai Noel de Prontera (npc/guerra/natal.txt) a troca pela Meia Furada
    # que o Poring Noel deixa cair. Ver db/guerra/item_db.yml, entrada 30991,
    # para o porque de ser moeda nova e nao a Moeda Nova.
    #
    # A arte e a do Floco de Neve (7088): o cristal de gelo que o kRO ja usa
    # na moeda de evento de inverno dele (1001903). Trocar o desenho e trocar
    # este numero e rodar o script de novo.
    #
    # A ultima linha da descricao fala do destino da moeda, que ainda nao
    # existe (PENDENCIAS.md). Quando a loja nascer, o texto muda aqui - e so
    # chega ao jogador por patch.
    {
        'id': 30991,
        'nome': u'Moeda de Natal',
        'arte_de': 7088,                    # o Floco de Neve
        'descricao': [
            u'Um floco de neve que não derrete, cunhado pelo Papai Noel para quem ajudou a recuperar as meias roubadas do Natal.',
            u'_______________________',
            u'- O Papai Noel da praça de Prontera troca cada Meia Furada por uma Moeda de Natal.',
            u'- As Meias Furadas caem dos Poring Noel, que aparecem em todos os mapas com monstros durante o Natal.',
            u'_______________________',
            u'^FF0000Não tente vender em NPCs comuns!^000000',
            u'_______________________',
            u'^0000CCTipo:^000000 Etc',
            u'^0000CCPeso:^000000 0',
        ],
    },
    # O CHAPEU DO EDEN (19272), 2026-08-18. Nao e item nosso: o rAthena o tem
    # inteiro (Garden_Of_Eden, View 1653, Head_Top, 1 cova). O que faltava era
    # o NOME - o itemInfo.lua deste cliente traz o 19272 com o nome COREANO, e
    # item sem nome em portugues nao entra em loja (regra 4.2).
    #
    # POR QUE NAO FOI PELO completa_iteminfo.py: o bRO tambem tem o 19272 em
    # coreano. Quem tem o nome em portugues la e o 19315, que e o MESMO item
    # com outro numero - mesmo `identifiedResourceName` (Garden_Of_Eden),
    # mesmo ClassNum 1653, mesma cova, e a mesma ficha (DEF 5, peso 40,
    # nivel 90/100). O texto abaixo e o do 19315, palavra por palavra.
    #
    # POR QUE NAO SE CRIOU O 19315 AQUI, que foi a receita da Lacma (13049 ->
    # 28739, ver o cabecalho de mercado_contemporaneo.txt): o 19272 e citado
    # por TRES conjuntos do db/re/item_combos.yml, e dois dos parceiros ja
    # estao a venda no quarteirao - a Fada do Eden (20991) no Capeiro e o
    # Simbolo do Eden (460050) no Escudeiro. Conjunto e casado por AegisName,
    # entao trocar o ID derrubaria os tres, calado. Aqui sai mais barato
    # traduzir a entrada do que renumerar o item.
    #
    # RESSALVA REGISTRADA: a descricao do bRO promete "Dano magico de todas as
    # propriedades +15%" e o `Script:` do nosso vendor da `bMagicAtkEle,10`.
    # E a armadilha de sempre (CLAUDE.md 5, "a descricao discorda do script")
    # - o vendor e de outra revisao. Nao mexi no numero: mudar bonus e decisao
    # do dono, nao consequencia de por o item na vitrine.
    {
        'id': 19272,
        'nome': u'Chapéu do Éden',
        # A PROPRIA ARTE, escrita por extenso e nao por `arte_de: 19272`. Era
        # `arte_de` ate 2026-08-20, e isso somado ao bug do `(?<!un)` (ver
        # `recurso`) deixou o chapeu com o gorro generico de item nao
        # identificado no icone, na collection e no sprite de chao, de
        # 2026-08-18 a 2026-08-20. Auto-referencia nao se recupera sozinha: o
        # valor errado vira a fonte da rodada seguinte.
        'recurso': u'Garden_Of_Eden',   # o mesmo do 19315 do bRO
        # Os dois campos que a entrada coreana ja trazia, e que sao a
        # razao de `covas`/`visual` existirem: sem eles o nome sairia
        # sem o "[1]" e a peca perderia o id de visual. Batem com o
        # `Slots: 1` e o `View: 1653` do 19272 em db/re/item_db_equip.yml.
        'covas': 1,
        'visual': 1653,
        'descricao': [
            u'Este extravagante chapéu adorna sua cabeça com um pedaço do Paraíso. Encantado com a dádiva dos mais altos anjos, este chapéu é um verdadeiro presente do paraíso.',
            u'^0000ffINT +5. DES +5.^000000',
            u'^0000ffDano mágico de todas as propriedades +15%.^000000',
            u'Refino +8 ou mais:',
            u'^0000ffConjuração variável -15%.^000000',
            u'Refino +11 ou mais:',
            u'^0000ffDano mágico de todas as propriedades +20% adicional.^000000',
            u'^FA4E09Conjunto^000000',
            u'^FA4E09[Carta Arquimaga Kathryne]^000000',
            u'^0000ffTempo de recarga de [Telecinesia] -120 segundos.^000000',
            u'^0000ffDesequipar o item remove a [Telecinesia] ativada.^000000',
            u'Tipo: ^777777Equip. para Cabeça^000000',
            u'Equipa em: ^777777Topo^000000',
            u'DEF: ^7777775^000000 DEFM: ^7777770^000000',
            u'Peso: ^77777740^000000',
            u'Nível necessário: ^77777790^000000',
            u'Classes: ^777777Todas^000000',
        ],
    },
    # A NONA ENTRADA, 2026-08-20: a Ferramenta Magica de Gelo (490029). E o
    # segundo caso do tipo "Chapeu do Eden" - item que existe inteiro no nosso
    # vendor e cuja entrada de cliente esta na LINGUA ERRADA. Aqui a lingua e
    # o INGLES (a entrada veio do ROenglishRE, `Server = "jRO"`), e o pedido do
    # dono em 2026-08-20 foi explicito: "vamos traduzir para Ferramenta Magica
    # de Gelo".
    #
    # POR QUE NAO FOI PELO completa_iteminfo.py: o bRO NAO TEM este ID. Nem
    # este, nem nenhum outro item da familia Magictool - varridos os 18845 do
    # `iteminfo_new.lub` em 2026-08-20, por nome e por `identifiedResourceName`,
    # e o resultado foi zero. Nao ha de onde copiar; o texto abaixo foi
    # traduzido a mao.
    #
    # E ELE CONTINUA SEM ARTE, e isso NAO se resolve aqui. O
    # `identifiedResourceName` e `Geffenia_Magictool_Ice`, e os quatro arquivos
    # dele nao existem nem no nosso data.grf nem no do bRO (conferido nos dois
    # em 2026-08-20). Por isso ele NAO ENTROU em loja nenhuma - item sem arte
    # entrega caixa de erro ao jogador (CLAUDE.md 4.4). O `arte_de` aponta para
    # ele mesmo, ou seja preserva o recurso que ja estava la: trocar por um
    # doador seria dar a ele o desenho de outro item, e isso e decisao do dono.
    # Ver a ressalva no cabecalho de npc/guerra/mercado_contemporaneo.txt.
    #
    # O TEXTO SEGUE O `Script:` DO VENDOR, e nao a descricao em ingles que
    # estava no arquivo - as duas discordavam num ponto que a regra manda
    # conferir (CLAUDE.md 5, "a descricao discorda do script"): a linha da
    # Maestria Arcana (`bonus bDelayrate,-30`) simplesmente NAO ESTAVA na
    # descricao inglesa. Foi acrescentada.
    #
    # OS SEIS NOMES DE HABILIDADE saem do `skillinfolist.lub` DESTE cliente,
    # que e a tabela que o jogo le (regra 4.12): WZ_STORMGUST = "Nevasca",
    # WL_COMET = "Cometa", WL_JACKFROST = "Esquife de Gelo", WL_FROSTMISTY =
    # "Zero Absoluto", WL_STASIS = "Distorcao Arcana" e WL_RECOGNIZEDSPELL =
    # "Maestria Arcana". Nenhum e traducao livre.
    #
    # E O SINAL DO `bSkillUseSP` FOI CONFERIDO, porque o nome do bonus sugere o
    # contrario do que ele faz: `bonus2 bSkillUseSP,sk,n` DIMINUI o consumo em
    # n (doc/item_bonus.txt:195). Entao o `,35` e o `,100` do script sao -35 e
    # -100 na tela, e nao +35 e +100.
    #
    # EM 2026-08-27 ELE GANHOU ARTE EMPRESTADA E UM NOME MAIOR, os dois a
    # pedido do dono, e foi o que finalmente o pos numa vitrine.
    #
    # A ARTE: o recurso original (`Geffenia_Magictool_Ice`) nao existe em GRF
    # nenhum - nem no nosso, nem no do bRO, reconferido nos dois em 2026-08-27.
    # Por isso ele passou um pedido inteiro fora das lojas: item sem arte
    # entrega caixa modal ao aparecer na vitrine (regra 4.4). O dono escolheu o
    # doador: `Ice_Stone_4th`, que e a Ice Stone (1000295) do proprio vendor e
    # tem os QUATRO arquivos no NOSSO data.grf - sprite de chao, .act, icone de
    # inventario e icone grande. Como a arte ja esta no GRF de 2021, ela NAO
    # precisa entrar em patch: quem tem o cliente ja a tem.
    #
    # O NOME passou de "Ferramenta Magica de Gelo" para "Ferramenta Magica de
    # Gelo da Geffenia", como o pedido de 2026-08-27 escreveu por extenso. Sao
    # 37 caracteres, dentro do que o nomes_pt_item_db.py aceita (o corte dele e
    # em 40).
    {
        'id': 490029,
        'nome': u'Ferramenta Mágica de Gelo da Geffenia',
        # A ARTE DA Ice Stone (1000295), por escolha do dono em 2026-08-27. O
        # recurso original, `Geffenia_Magictool_Ice`, nao tem arquivo nenhum -
        # ver a nota acima. `arte_de: 1000295` daria o mesmo, e o nome por
        # extenso foi preferido porque nao depende de aquele bloco continuar
        # existindo. NAO se usa `arte_de: 490029` aqui - ver a nota do 19272.
        'recurso': u'Ice_Stone_4th',
        # Batem com o `Slots: 1` do 490029 em db/re/item_db_equip.yml. Sem
        # `visual`: acessorio nao tem id de visual, e zero e o valor certo.
        'covas': 1,
        'descricao': [
            u'Um dos grandes tesouros do continente esquecido, Geffenia. Quem a obtém torna-se o soberano do zero absoluto.',
            u'^0000ffDEFM +10.^000000',
            u'^0000ffDano mágico contra todos os tamanhos +10%.^000000',
            u'A cada 3 de nível base:',
            u'^0000ffDano de [Nevasca] +2%.^000000',
            u'Ao aprender [Cometa] nv.5:',
            u'^0000ffConsumo de SP de [Esquife de Gelo] -35.^000000',
            u'^0000ffConjuração fixa de [Esquife de Gelo] -100%.^000000',
            u'Ao aprender [Esquife de Gelo] nv.5:',
            u'^0000ffDano de [Cometa] +50%.^000000',
            u'^0000ffConsumo de SP de [Cometa] -100.^000000',
            u'Ao aprender [Distorção Arcana] nv.5:',
            u'^0000ffDano de [Zero Absoluto] e [Esquife de Gelo] +50%.^000000',
            u'Ao aprender [Maestria Arcana] nv.5:',
            u'^0000ffPós-conjuração -30%.^000000',
            u'Tipo: ^777777Acessório^000000',
            u'DEF: ^7777772^000000 DEFM: ^7777770^000000',
            u'Peso: ^77777750^000000',
            u'Nível necessário: ^777777100^000000',
            u'Classes: ^777777Todas^000000',
        ],
    },
    # A DECIMA ENTRADA, 2026-08-27: o Arco Vigilante (18145). E o TERCEIRO caso
    # do tipo "Chapeu do Eden" - item que existe inteiro no nosso vendor e cuja
    # entrada de cliente esta na lingua errada -, e o primeiro em que as duas
    # metades da entrada estao em linguas DIFERENTES: o nome em COREANO
    # ("자경단 보우") e a descricao em INGLES (veio do ROenglishRE). O pedido do
    # dono em 2026-08-27 nomeou o item na propria lista: "Arco Vigilante".
    #
    # POR QUE NAO FOI PELO completa_iteminfo.py: o bRO TEM o ID, mas em coreano
    # e SEM DESCRICAO - o mesmo estado do 5970 (Rune Helm). Nao ha de onde
    # copiar nome nem texto; a descricao abaixo e traducao da inglesa que ja
    # estava no arquivo, conferida linha por linha contra o `Script:` do vendor.
    #
    # AS DUAS BATERAM, e isso foi conferido e nao suposto (CLAUDE.md 5, "a
    # descricao discorda do script"): "for each 20 base DEX, +5% bow damage" e
    # `5*(readparam(bDex)/20)`; o "+10% additional" do +7 e o `.@bonus += 10`;
    # e o "+50% Double Strafing" do +9 e o `bonus2 bSkillAtk,"AC_DOUBLE",50`.
    # Nada sobrou dos dois lados.
    #
    # O NOME DA HABILIDADE sai do `skillinfolist.lub` DESTE cliente (regra
    # 4.12): AC_DOUBLE = "Rajada de Flechas". "Double Strafing" e o nome ingles
    # do ROenglishRE, e nao entra.
    #
    # A LINHA DE CLASSES saiu do bRO, e nao da entrada inglesa: o 18109
    # (Catapulta) tem exatamente o mesmo `Jobs: Rogue` + `Classes: All_Third`/
    # `Fourth` do 18145, e a descricao dele no bRO diz "Classes: Renegados e
    # evolucoes". A entrada inglesa dizia so "Shadow Chaser", que e mais
    # apertado do que o item_db permite.
    #
    # O CONJUNTO NAO E CITADO, de proposito. O 18145 fecha um trio com o
    # Vigilante_Suits (15176) e o Vigilante_Bedge (28441) em
    # db/re/item_combos.yml, e o conjunto CONTINUA VALENDO - so nao aparece na
    # descricao. As duas outras pecas tem nome COREANO no itemInfo.lua deste
    # cliente e nao estao a venda em loja nenhuma: cita-las seria por coreano na
    # tela do jogador (regra 4.2 pelo avesso). Fica registrado em PENDENCIAS.md.
    {
        'id': 18145,
        'nome': u'Arco Vigilante',
        # O recurso e COREANO (`자경단보우`), entao nao cabe no campo `recurso`,
        # que e ASCII. E `arte_de: 18145` seria a auto-referencia que a nota do
        # 19272 proibe. A saida e o TERCEIRO caminho: o 18163 do vendor usa o
        # MESMO `identifiedResourceName` (conferido byte a byte no itemInfo.lua
        # desta maquina, e sao os dois unicos que o usam), entao copiar dele e
        # copiar o mesmo desenho sem ler o proprio bloco.
        'arte_de': 18163,
        # `covas` bate com o `Slots: 2` do 18145 em db/re/item_db_equip.yml.
        #
        # `visual` NAO bate com `View:` nenhum, e isso e o certo para ARMA: o
        # 18145 nao tem `View:` no item_db, e nenhum arco do vendor tem. O 73 e
        # o `ClassNum` que a entrada ja trazia - a numeracao de arma do
        # cliente, que e outra coisa e vive so deste lado. Zera-lo trocaria o
        # desenho do arco na mao do personagem, calado. Os vizinhos confirmam a
        # numeracao: 18109 e 1748 tambem sao 73, o 18143 e o 18163 sao 11.
        'covas': 2,
        'visual': 73,
        'descricao': [
            u'Arco de vigilante, dos que no passado se usavam para conter criminosos.',
            u'A cada 20 de DES base:',
            u'^0000ffDano com armas da classe Arco +5%.^000000',
            u'Refino +7 ou mais:',
            u'^0000ffDano com armas da classe Arco +10% adicional.^000000',
            u'Refino +9 ou mais:',
            u'^0000ffDano de [Rajada de Flechas] +50%.^000000',
            u'Tipo: ^777777Arco^000000',
            u'ATQ: ^777777140^000000 ATQM: ^7777770^000000',
            u'Peso: ^777777100^000000',
            u'Nível da arma: ^7777773^000000',
            u'Nível necessário: ^777777100^000000',
            u'Classes: ^777777Renegados e evoluções^000000',
        ],
    },
    # A DECIMA PRIMEIRA ENTRADA, 2026-08-27: o Pingente da Celine (490482). E o
    # caso mais fundo de todos - o item existe INTEIRO no vendor
    # (`Cel_Design_Pendant`, `Both_Accessory`, com DOIS conjuntos), e do lado do
    # cliente NAO EXISTE NADA: nem entrada no itemInfo.lua, nem arte.
    #
    # E O bRO NAO TEM ESTE ID. Varridos os 18845 do `iteminfo_new.lub` por
    # numero e por nome em 2026-08-27; o que ha de "Celine" e o Broche (28572),
    # o Laco (18849), a Fita (20232), o Adereco (32237) e dois vestidos. Entao
    # nao ha de onde copiar nome, descricao nem recurso - o completa_iteminfo.py
    # nao tem o que fazer aqui, e por isso o item passou de fora em 2026-08-27.
    #
    # O NOME veio do pedido do dono ("Pingente da Celine = 490482") e a ARTE foi
    # escolhida por ele: `Celine_Brooch`, o desenho do Broche da Celine, que tem
    # os QUATRO arquivos no NOSSO data.grf. `arte_de: 28572` daria o mesmo (o
    # 28572 e o nosso placeholder do Broche e usa esse recurso), e o nome por
    # extenso foi preferido pela mesma razao do 490029. Como a arte ja esta no
    # GRF de 2021, ela NAO precisa entrar em patch.
    #
    # A DESCRICAO E TRADUCAO DO `Script:` DO VENDOR, linha a linha, porque nao
    # ha texto de origem em lingua nenhuma. As duas equivalencias saem de
    # testemunha do proprio bRO: `bonus2 bMagicAtkEle,Ele_All,10` e "Dano magico
    # de todas as propriedades +10%" (a frase esta na descricao dos 22204 e
    # 20943).
    #
    # E O `bonus bSpl,3` E INERTE NESTE CLIENTE, o que fica dito aqui e nao na
    # tela: SPL e uma das seis caracteristicas de 4a classe (POW, STA, WIS, SPL,
    # CON, CRT), que chegaram ao kRO em 2022 - depois do nosso 2021-11-03. Este
    # cliente nao tem janela para elas e o pacote nao as leva, e o bRO desta
    # maquina tambem nao as nomeia em descricao nenhuma (procurado "SPL" nos
    # 18845: zero). A linha entra na descricao com a SIGLA, que e como o rAthena
    # a chama, para que a conta de efeito feche com o item_db (CLAUDE.md 5) - e
    # para que ela ja faca sentido no dia em que o cliente subir de versao.
    #
    # OS DOIS CONJUNTOS SAO CITADOS, e os dois FECHAM de verdade - o que nao era
    # obvio, porque so um deles fechava sozinho:
    #
    #   [Laco da Celine]    o db/re/item_combos.yml ja casa `Celines_Ribbon`
    #                       (18849) com o `Cel_Design_Pendant`, e o Laco esta a
    #                       venda no Chapeleiro, com nome em portugues. Nada a
    #                       fazer.
    #   [Broche da Celine]  o combo do vendor cita `Celine_Brooch`, que e o
    #                       28513 - e o que esta na nossa vitrine e o 28572,
    #                       `Celine_Brooch_BR`, o ID do bRO. Sao itens
    #                       diferentes, entao o conjunto NAO fecharia com a peca
    #                       que o jogador compra ao lado. Foi ESPELHADO em
    #                       db/guerra/item_combos.yml, copia exata do Script do
    #                       vendor com o nosso AegisName no lugar do dele.
    #
    # Sem esse espelho os dois acessorios ficariam na MESMA loja, a poucos
    # cliques um do outro, com um conjunto que a descricao promete e que nao
    # acontece - e conjunto que nao fecha nao da erro (regra do 19455).
    {
        'id': 490482,
        'nome': u'Pingente da Celine',
        'recurso': u'Celine_Brooch',
        # Bate com o `Slots: 1` do 490482 em db/re/item_db_equip.yml. Sem
        # `visual`: acessorio nao tem id de visual.
        'covas': 1,
        'descricao': [
            u'Pingente que a Celine desenhou para acompanhar o broche e o laço que levam o nome dela.',
            u'^0000ffSPL +3.^000000',
            u'^0000ffDano mágico de todas as propriedades +10%.^000000',
            u'^FA4E09Conjunto^000000',
            u'^FA4E09[Laço da Celine]^000000',
            u'A cada 2 refinos do Laço:',
            u'^0000ffDano mágico contra todas as raças +3%.^000000',
            u'^FA4E09Conjunto^000000',
            u'^FA4E09[Broche da Celine]^000000',
            u'^0000ffDano mágico contra oponentes de todas as propriedades +25%.^000000',
            u'Tipo: ^777777Acessório^000000',
            u'Peso: ^77777710^000000',
            u'Nível necessário: ^777777100^000000',
            u'Classes: ^777777Todas^000000',
        ],
    },
    # 2026-09-12: a COROA DA FE PLENA (400697), pedida pelo dono para a
    # vitrine do Chapeleiro. E o quinto caso do tipo "Chapeu do Eden" - item
    # que existe inteiro no vendor e nao existe no cliente -, e o mais seco
    # deles: o bRO NAO TEM o ID (`completa_iteminfo.py` responde
    # `[SEM BRO]`), o ROenglishRE tambem nao, e nao ha entrada em lingua
    # nenhuma para traduzir. O `FullFaith_Crown_US` e peca de iRO, e o unico
    # que fala dela nesta maquina e o `Script:` do proprio item_db.
    #
    # POR ISSO A DESCRICAO SAI DO `Script:`, linha a linha, com o vocabulario
    # que o bRO usa para cada bonus (medido no `iteminfo_new.lub`: 487
    # "Pos-conjuracao -N%", 79 "Dano magico de todas as propriedades +N%", 39
    # "Dano magico contra todas as racas +N%", 23 "Dano magico contra
    # oponentes de todas as propriedades +N%", 669 "ATQM +N"). O `bonus bSpl`
    # sai como `SPL +15` porque e assim que este cliente ja o escreve em 139
    # outras descricoes - regra 4.12, manda a tabela que o JOGO le.
    #
    # A PRIMEIRA LINHA E NOSSA, e e a unica coisa aqui que nao foi copiada de
    # lugar nenhum: nao existe texto de sabor desta peca ao nosso alcance.
    #
    # A ARTE VEM DA TIARA PAPAL (20489) por `arte_de`, e nao por `recurso`: o
    # `identifiedResourceName` do 20489 e COREANO (`C교황의관`), entao ASCII
    # nao serve. O 20489 e o IRMAO certo e nao um doador qualquer - ele e o
    # unico outro item do vendor com `View: 1475`, ou seja e exatamente a
    # coroa que o personagem vai vestir. E ele nao esta nesta receita, que e a
    # condicao para a fonte nao virar o resultado da rodada anterior.
    #
    # `covas: 1` e `visual: 1475` batem com o `Slots:` e o `View:` do 400697
    # em db/re/item_db_equip.yml.
    {
        'id': 400697,
        'nome': u'Coroa da Fé Plena',
        'arte_de': 20489,                   # a Tiara Papal, o outro View 1475
        'covas': 1,
        'visual': 1475,
        'descricao': [
            u'Coroa de quem entrega a fé inteira: quanto melhor lapidada a peça, mais poder ela devolve em magia.',
            u'^0000ffATQM +20 a cada 2 níveis de refino.^000000',
            u'^0000ffDano mágico de todas as propriedades +7% a cada 3 níveis de refino.^000000',
            u'Refino +7 ou mais:',
            u'^0000ffDano mágico +10%.^000000',
            u'Refino +9 ou mais:',
            u'^0000ffPós-conjuração -10%.^000000',
            u'Refino +11 ou mais:',
            u'^0000ffDano mágico contra todas as raças +15%.^000000',
            u'Refino +12 ou mais:',
            u'^0000ffDano mágico contra oponentes de todas as propriedades +15%.^000000',
            u'Refino +13 ou mais:',
            u'^0000ffConjuração fixa -0,5 segundos.^000000',
            u'Refino +14 ou mais:',
            u'^0000ffSPL +15.^000000',
            u'^0000ffDano mágico +30% adicional.^000000',
            u'Tipo: ^777777Equip. para Cabeça^000000',
            u'Equipa em: ^777777Topo^000000',
            u'DEF: ^77777770^000000 DEFM: ^7777770^000000',
            u'Peso: ^77777770^000000',
            u'Nível necessário: ^777777130^000000',
            u'Classes: ^777777Todas^000000',
        ],
    },
]


# ------------------------------- A cadeia das Caixas de Primeiros Socorros
#
# 2026-08-28. O primeiro item que todo personagem novo recebe e a Caixa de
# Primeiros Socorros (5) - o 23484, e ele esta escrito no `start_items` do
# `conf/char_athena.conf`, linha 124. Ela nasceu em COREANO, e o coreano nao
# para nela: abrir a caixa entrega cinco itens, um deles e a caixa SEGUINTE, e
# a corrente vai de cinco em cinco niveis ate o 95. Ao todo sao **35 itens** no
# fecho transitivo do 23484, e **31 deles** estavam com o nome em coreano - o
# que o jogador ve na primeira hora de jogo.
#
# O relato veio pelo 23485 (a caixa de nivel 10), que e o que sobra na mochila
# depois de abrir a primeira. O 23484 esta aqui porque ele e o que o jogador
# recebe de fato - e nao aparece em `npc/` nenhum, so naquela linha de conf.
#
# Nenhuma das duas ferramentas vizinhas resolvia:
#
#   completa_iteminfo.py   o bRO tem os IDs, mas TAMBEM em coreano - nao ha
#                          de onde copiar. E ele nao reescreve bloco alheio,
#                          de proposito.
#   nomes_pt_item_db.py    aquele copia o nome do CLIENTE para o servidor; o
#                          buraco esta justamente do lado do cliente.
#
# Sobrou este script, que e o unico que substitui bloco existente. E o mesmo
# caso do Chapeu do Eden (19272) e do Arco Vigilante (18145), so que em escala:
# "traduzir entrada alheia".
#
# DE ONDE SAIU O TEXTO, que e a parte que a regra 3 do CLAUDE.md governa: a
# maioria destes itens e a variante "[nao a venda]" de um item comum que o bRO
# JA TEM em portugues, com os MESMOS numeros - conferido campo a campo no
# item_db, nao suposto:
#
#   11570 = 501 Pocao Vermelha (45~65 HP, peso 7)
#   11566 = 503 Pocao Amarela (175~235 HP, peso 13)
#   11572 = 505 Pocao Azul (40~60 SP, peso 15)
#   11614 = 519 Leite (27~37 HP, peso 3)
#   11615 = 516 Batata Doce (15~23 HP, peso 2)
#   22544 = 656 Pocao do Despertar (mesmo Script, mesmo Jobs, mesmo nivel 40)
#   22543 = 657 Pocao da Furia Selvagem (idem, nivel 85)
#
# Nos dois ultimos a lista de `Jobs:` foi comparada conjunto a conjunto com a
# do irmao do bRO antes de a linha "Classes:" ser copiada - deram IGUAIS, e e
# isso que autoriza copiar a frase por extenso em vez de reescreve-la (nome de
# classe em portugues e onde essa traducao erraria calada).
#
# O PREFIXO `[Evento]` NAO E INVENCAO NOSSA: e como o bRO ja traduz o
# `[비매품]` ("nao a venda") do kRO nos dois itens desta mesma cadeia que ele
# tinha em portugues - 11565 `[Evento] Pocao Branca` e 22542 `[Evento] Pocao
# da Concentracao`. Seguir o vizinho de mochila vale mais que a traducao
# literal.
#
# A VOZ e a das entradas do bRO, e nao a das seis primeiras receitas deste
# arquivo: regua `--------------------------`, `Peso: ^777777N^000000`,
# `^0000ff...^000000` no efeito. Estes itens sentam na mochila ao lado do
# 11565, do 11569 e do 22542, que sao do bRO - duas vozes ali seria pior que
# uma voz que nao e a nossa.
#
# O PESO SAI DO item_db, NAO DA DESCRICAO INGLESA. Ela discorda em pelo menos
# um caso: o ingles do 11518 diz peso 1 e o `Weight: 50` do vendor diz 5. Quem
# manda o numero para a janela e o servidor, entao a descricao que fecha com
# ele e a certa (CLAUDE.md 5, entrada da Capa do Comandante).
#
# A ARTE veio de `arte_de` apontando para o IRMAO que compartilha o mesmo
# `identifiedResourceName`, nunca para o proprio item - a auto-referencia da
# secao do 19272. Os recursos aqui sao todos coreanos, entao `recurso` (ASCII)
# nao servia. Conferido byte a byte no itemInfo.lua desta maquina:
#
#   응급처치상자  as 19 caixas + 7641 Caixa com Primeiros Socorros  -> 7641
#   파란포션      11518, 11572 + 505 Pocao Azul                     -> 505
#   빨간포션      11570 + 501 Pocao Vermelha                        -> 501
#   노란포션      11566 + 503 Pocao Amarela                         -> 503
#   우유          11614 + 519 Leite                                 -> 519
#   고구마        11615 + 516 Batata Doce                           -> 516
#   각성포션      22544 + 656 Pocao do Despertar                    -> 656
#   버서크포션    22543 + 657 Pocao da Furia Selvagem               -> 657
#   수리용키트    23503..23506 + 6434 Kit de Reparo                 -> 6434
#
# Nenhum dos nove doadores esta nesta tabela, entao nenhum e reescrito - e por
# isso a fonte da arte nao pode virar o resultado da rodada anterior.

ITENS += [
    {
        'id': 11518,
        'nome': u'Poção Azul de Aprendiz',
        'arte_de': 505,                     # a Pocao Azul comum
        # `itemheal 0,5` - cinco de SP, e nao os 40~60 da Pocao Azul de
        # verdade. E o peso e 5 (`Weight: 50`), nao o 1 que o ingles dizia.
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Poção feita de ervas azuis moídas, preparada para aprendizes.',
            u'Dê um clique duplo no item para usar.',
            u'--------------------------',
            u'^0000ffRecupera 5 de SP.^000000',
            u'--------------------------',
            u'Peso: ^7777775^000000',
        ],
    },
    {
        'id': 11614,
        'nome': u'Leite Fresco',
        'arte_de': 519,                     # o Leite comum
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Leite acabado de tirar. É muito usado como alimento no crescimento das crianças.',
            u'Dê um clique duplo no item para usar.',
            u'--------------------------',
            u'^0000ffRecupera cerca de 27 a 37 de HP.^000000',
            u'--------------------------',
            u'Peso: ^7777773^000000',
        ],
    },
    {
        'id': 11615,
        'nome': u'Batata Doce Fresca',
        'arte_de': 516,                     # a Batata Doce comum
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Tubérculo roxo recém-colhido. Rico em amido e adocicado, é muito usado como alimento.',
            u'Dê um clique duplo no item para usar.',
            u'--------------------------',
            u'^0000ffRecupera cerca de 15 a 23 de HP.^000000',
            u'--------------------------',
            u'Peso: ^7777772^000000',
        ],
    },
    {
        'id': 11570,
        'nome': u'[Evento] Poção Vermelha',
        'arte_de': 501,                     # a Pocao Vermelha comum
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Poção feita de ervas vermelhas.',
            u'Dê um clique duplo no item para usar.',
            u'--------------------------',
            u'^0000ffRecupera cerca de 45 a 65 de HP.^000000',
            u'--------------------------',
            u'Peso: ^7777777^000000',
        ],
    },
    {
        'id': 11566,
        'nome': u'[Evento] Poção Amarela',
        'arte_de': 503,                     # a Pocao Amarela comum
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Poção feita de ervas amarelas.',
            u'Dê um clique duplo no item para usar.',
            u'--------------------------',
            u'^0000ffRecupera cerca de 175 a 235 de HP.^000000',
            u'--------------------------',
            u'Peso: ^77777713^000000',
        ],
    },
    {
        'id': 11572,
        'nome': u'[Evento] Poção Azul',
        'arte_de': 505,                     # a Pocao Azul comum
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Poção feita de ervas azuis.',
            u'Dê um clique duplo no item para usar.',
            u'--------------------------',
            u'^0000ffRecupera cerca de 40 a 60 de SP.^000000',
            u'--------------------------',
            u'Peso: ^77777715^000000',
        ],
    },
    {
        'id': 22544,
        'nome': u'[Evento] Poção do Despertar',
        'arte_de': 656,                     # a Pocao do Despertar comum
        # Texto do 656 do bRO, por extenso. O `Script:`, o `Jobs:` e o
        # `EquipLevelMin:` dos dois sao IGUAIS - comparados conjunto a
        # conjunto antes de copiar a linha "Classes:".
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Poção medicinal que acelera o metabolismo de quem a ingere.',
            u'--------------------------',
            u'^0000ffVelocidade de ataque +15%.^000000',
            u'^008080O bônus substitui o efeito da Poção da Concentração.^000000',
            u'--------------------------',
            u'Duração: ^77777730 minutos^000000',
            u'Peso: ^77777715^000000',
            u'Nível necessário: ^77777740^000000',
            u'Classes: ^777777Todas, exceto Bardos, Odaliscas, Sacerdotes e evoluções, Noviços^000000',
        ],
    },
    {
        'id': 22543,
        'nome': u'[Evento] Poção da Fúria Selvagem',
        'arte_de': 657,                     # a Pocao da Furia Selvagem comum
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Fórmula química extremamente potente que estimula a circulação, criando uma reação em cadeia.',
            u'--------------------------',
            u'^0000ffVelocidade de ataque +20%.^000000',
            u'^008080O bônus substitui o efeito da Poção da Concentração e do Despertar.^000000',
            u'--------------------------',
            u'Duração: ^77777730 minutos^000000',
            u'Peso: ^77777720^000000',
            u'Nível necessário: ^77777785^000000',
            u'Classes: ^777777Todas, exceto Noviços, Arqueiros, Invocadores, Gatunos e Mercenários, Sábios, Aprendizes, Ninjas e evoluções^000000',
        ],
    },
]


# O de-para que as descricoes das caixas citam. Ele existe para que a lista de
# conteudo de cada caixa seja MONTADA a partir do `Script:` do item_db, e nao
# escrita a mao ao lado dele: caixa que promete uma coisa e entrega outra e
# exatamente a divergencia calada da 4.11 do CLAUDE.md, e aqui haveria 22
# listas para divergir.
#
# Os dois ultimos NAO estao na tabela ITENS e nao sao reescritos: o bRO ja os
# tem em portugues. Estao aqui so porque as caixas de pocao os citam.
NOME_DO_CONTEUDO = {
    11518: u'Poção Azul de Aprendiz',
    11565: u'[Evento] Poção Branca',
    11566: u'[Evento] Poção Amarela',
    11569: u'Poção Laranja de Aprendiz',
    11570: u'[Evento] Poção Vermelha',
    11572: u'[Evento] Poção Azul',
    11614: u'Leite Fresco',
    11615: u'Batata Doce Fresca',
    12325: u'Lupa de Iniciante',
    22542: u'[Evento] Poção da Concentração',
    22543: u'[Evento] Poção da Fúria Selvagem',
    22544: u'[Evento] Poção do Despertar',
}

# As quatro caixas de 20 pocoes: (id, plural que vai no nome, id do conteudo).
# Todas com `Weight:` ausente no item_db, ou seja peso 0.
CAIXAS_DE_POCAO = [
    (23503, u'Vermelhas', 11570),
    (23504, u'Laranjas', 11569),
    (23505, u'Amarelas', 11566),
    (23506, u'Brancas', 11565),
]

# A corrente das 19 Caixas de Primeiros Socorros: (id, nivel minimo, conteudo).
# O conteudo e (quantidade, id) NA ORDEM do `Script:` de
# db/re/item_db_usable.yml, transcrito de la em 2026-08-28. A ultima linha de
# quase todas e a PROXIMA CAIXA - e o que faz disto uma corrente e o que leva
# o coreano do 23485 ate o nivel 95.
CAIXAS = [
    (23484, 5, [(10, 11518), (20, 11614), (15, 12325), (1, 22542), (1, 23485)]),
    (23485, 10, [(15, 11518), (40, 11614), (15, 12325), (1, 22542), (1, 23486)]),
    (23486, 15, [(20, 11518), (60, 11614), (10, 12325), (2, 22542), (1, 23487)]),
    (23487, 20, [(15, 11518), (80, 11615), (10, 12325), (2, 22542), (1, 23488)]),
    (23488, 25, [(20, 11518), (100, 11615), (5, 12325), (3, 22542), (1, 23489)]),
    (23489, 30, [(25, 11518), (120, 11615), (5, 12325), (3, 22542), (1, 23490)]),
    (23490, 35, [(15, 11572), (3, 22542), (1, 23491), (5, 23503)]),
    (23491, 40, [(15, 11572), (2, 22544), (1, 23492), (6, 23503)]),
    (23492, 45, [(20, 11572), (2, 22544), (1, 23493), (7, 23503)]),
    (23493, 50, [(20, 11572), (2, 22544), (1, 23494), (7, 23504)]),
    (23494, 55, [(25, 11572), (2, 22544), (1, 23495), (8, 23504)]),
    (23495, 60, [(25, 11572), (1, 23496), (9, 23504)]),
    (23496, 65, [(30, 11572), (1, 23497), (5, 23505)]),
    (23497, 70, [(30, 11572), (1, 23498), (6, 23505)]),
    (23498, 75, [(35, 11572), (1, 23499), (7, 23505)]),
    (23499, 80, [(35, 11572), (1, 23500), (8, 23505)]),
    (23500, 85, [(40, 11572), (2, 22543), (1, 23501), (7, 23506)]),
    (23501, 90, [(40, 11572), (2, 22543), (1, 23502), (8, 23506)]),
    (23502, 95, [(45, 11572), (2, 22543), (8, 23506)]),
]

NOME_DA_CAIXA = u'Caixa de Primeiros Socorros (%d)'
NOME_DA_CAIXA_DE_POCAO = u'[Evento] Cx. Poções %s (20)'

# A mesma frase vermelha que o ingles trazia, e ela nao e enfeite: `getitem`
# com a mochila cheia LARGA O ITEM NO CHAO (CLAUDE.md 5), e as caixas despejam
# ate 120 unidades de uma vez.
AVISO_DA_CAIXA = (u'^ff0000Atenção! Itens podem ser perdidos se o peso ou a '
                  u'quantidade que você carrega estiver no limite quando a '
                  u'caixa for aberta.^000000')


def _nome_do_conteudo(iid):
    u"""O nome em portugues do item que uma caixa entrega."""
    if iid in NOME_DO_CONTEUDO:
        return NOME_DO_CONTEUDO[iid]
    for cid, nivel, _ in CAIXAS:
        if cid == iid:
            return NOME_DA_CAIXA % nivel
    for cid, plural, _ in CAIXAS_DE_POCAO:
        if cid == iid:
            return NOME_DA_CAIXA_DE_POCAO % plural
    raise Erro('nao sei o nome em portugues do item %d, que alguma caixa '
               'entrega' % iid)


for _id, _plural, _conteudo in CAIXAS_DE_POCAO:
    ITENS.append({
        'id': _id,
        'nome': NOME_DA_CAIXA_DE_POCAO % _plural,
        'arte_de': 6434,                    # o Kit de Reparo
        'descricao': [
            u'^ff0000Intransferível.^000000',
            u'Uma caixa com 20 unidades de %s.' % _nome_do_conteudo(_conteudo),
            u'Boa para levar e abrir quando precisar.',
            u'--------------------------',
            AVISO_DA_CAIXA,
            u'--------------------------',
            u'Peso: ^7777770^000000',
        ],
    })

for _id, _nivel, _conteudo in CAIXAS:
    _linhas = [
        u'^ff0000Intransferível.^000000',
        u'Caixa de primeiros socorros com remédios simples. Ela contém:',
        u'--------------------------',
    ]
    _linhas += [u'%dx %s' % (_qtd, _nome_do_conteudo(_alvo))
                for _qtd, _alvo in _conteudo]
    _linhas += [
        u'--------------------------',
        AVISO_DA_CAIXA,
        u'--------------------------',
        u'Peso: ^7777770^000000',
        u'Nível necessário: ^777777%d^000000' % _nivel,
        u'Classes: ^777777Todas^000000',
    ]
    ITENS.append({
        'id': _id,
        'nome': NOME_DA_CAIXA % _nivel,
        'arte_de': 7641,                    # a Caixa com Primeiros Socorros
        'descricao': _linhas,
    })


# ------------------------------------------------------------------ leitura

# Entrada de primeiro nivel: UM tab, `[numero] = {`. As tabelas aninhadas
# (`identifiedDescriptionName = {`) tem dois tabs e nao sao indexadas por
# numero, entao nao casam. O terminador `\r\n\t},` - um tab so - fecha a
# entrada pelo mesmo motivo.
CABECALHO = re.compile(r'\r\n\t\[(\d+)\] = \{')
FIM = '\r\n\t},'


def bloco(dados, iid):
    u"""(inicio, fim) da entrada de `iid`, ou None se ela nao existe."""
    m = re.search(r'\r\n\t\[%d\] = \{' % iid, dados)
    if not m:
        return None
    f = dados.find(FIM, m.start())
    if f < 0:
        raise Erro('entrada [%d] comeca mas nao termina' % iid)
    return (m.start(), f + len(FIM))


def recurso(dados, iid):
    u"""Os bytes crus do `identifiedResourceName` de `iid`."""
    lim = bloco(dados, iid)
    if lim is None:
        raise Erro('item %d nao esta no itemInfo.lua - nao da para copiar a '
                   'arte dele' % iid)
    # O `(?<!un)` NAO E ENFEITE, e a falta dele custou dois itens desenhando
    # errado entre 2026-08-18 e 2026-08-20. A string "unidentifiedResourceName"
    # TERMINA em "identifiedResourceName", e a linha do UNidentified vem
    # primeiro no bloco - entao o regex sem lookbehind casava com ela e
    # devolvia o recurso do item NAO IDENTIFICADO.
    #
    # Falha calada e so pela metade: quando as duas linhas trazem o mesmo
    # recurso - o caso de todo Etc e todo consumivel, e das seis primeiras
    # receitas desta tabela - o resultado e identico e nada aparece. Ela so
    # morde EQUIPAMENTO, que e onde o kRO poe um recurso generico de "item nao
    # identificado" no primeiro campo. Foi o que aconteceu com o Chapeu do Eden
    # (19272): ele ficou com `캡`, o gorro generico, no lugar de
    # `Garden_Of_Eden` - icone de inventario, imagem de collection e sprite de
    # chao trocados. A cabeca vestida continuou certa, porque aquela vem do
    # `accessoryid`/`View` e nao daqui, e por isso o valida_visual.py dava
    # "8 de 8 ok" sobre um item com metade da arte errada.
    m = re.search(r'(?<!un)identifiedResourceName = "([^"]*)"',
                  dados[lim[0]:lim[1]])
    if not m:
        raise Erro('item %d nao tem identifiedResourceName' % iid)
    return m.group(1)


def arte_do(dados, item):
    u"""O recurso que a entrada vai levar: ou o literal de `recurso`, ou o do
    item apontado por `arte_de`.

    `recurso` existe para o caso "traduzir entrada alheia SEM mexer na arte".
    Ali `arte_de` apontando para o proprio item parece a resposta obvia e e uma
    armadilha: o script se le a si mesmo, entao basta uma rodada ruim para o
    valor errado virar a fonte da rodada seguinte, e nao ha mais de onde
    recuperar o certo. Escrever o nome do recurso na receita quebra esse laco -
    a receita e versionada, o cliente nao.

    So ASCII: `resourceName` e bytes CP949, e nome coreano nao sobrevive a um
    literal de arquivo-fonte. Para esses, `arte_de`, que copia byte a byte.
    """
    if 'recurso' in item:
        try:
            return item['recurso'].encode('ascii')
        except UnicodeEncodeError:
            raise Erro('o `recurso` do item %d nao e ASCII - use `arte_de`, '
                       'que copia os bytes sem interpretar' % item['id'])
    return recurso(dados, item['arte_de'])


def onde_entra(dados, iid):
    u"""(offset, id_anterior, id_seguinte) de onde a entrada deve ser posta.

    Para o Lua a posicao e indiferente - `tbl` e um construtor de tabela, e a
    chave e explicita. Isto e so para o arquivo continuar legivel: a entrada
    nova cai entre os vizinhos numericos, como se sempre tivesse estado la.

    O criterio e a primeira entrada com ID maior, em ordem de arquivo. Medido
    em 2026-07-31: o arquivo esta ordenado, com 10 inversoes locais (15877 ->
    15858 e parecidas) - nenhuma joga um ID grande para o comeco, que e o unico
    caso que enganaria esta busca. Se um dia enganar, o pior que acontece e a
    entrada ficar num lugar estranho; o jogo nao muda.
    """
    anterior = None
    for m in CABECALHO.finditer(dados):
        atual = int(m.group(1))
        if atual > iid:
            return (m.start(), anterior, atual)
        anterior = atual
    # Nenhum ID maior: vai para o fim, antes do `\r\n}` que fecha a tabela.
    fim = dados.rfind(FIM)
    if fim < 0:
        raise Erro('nao achei o fim da ultima entrada')
    return (fim + len(FIM), anterior, None)


# ------------------------------------------------------------------ escrita

def monta(item, arte):
    u"""O bloco de texto da entrada, no formato exato do arquivo: CRLF, tabs,
    e o mesmo conjunto de campos que as entradas vizinhas usam."""
    # O texto da receita e unicode; o arquivo e ANSI. A conversao e para
    # cp1252, que e a codepage ANSI desta maquina e a mesma em que o bRO
    # entrega os textos dele. Caractere que nao couber ali e recusado com
    # erro claro: um byte errado num arquivo de 22 MB nao da erro nenhum, so
    # um nome torto no inventario e a duvida de sempre sobre encoding.
    def texto_de(bruto):
        try:
            return bruto.encode('cp1252')
        except UnicodeEncodeError:
            raise Erro('o item %d tem caractere fora da cp1252 em %r'
                       % (item['id'], bruto))

    nome = texto_de(item['nome'])
    descricao = [texto_de(l) for l in item['descricao']]

    linhas = ['\r\n\t[%d] = {' % item['id']]
    a = linhas.append
    a('\t\tunidentifiedDisplayName = "%s",' % nome)
    a('\t\tunidentifiedResourceName = "%s",' % arte)
    a('\t\tunidentifiedDescriptionName = { "" },')
    a('\t\tidentifiedDisplayName = "%s",' % nome)
    a('\t\tidentifiedResourceName = "%s",' % arte)
    a('\t\tidentifiedDescriptionName = {')
    for i, linha in enumerate(descricao):
        virgula = '' if i == len(descricao) - 1 else ','
        a('\t\t\t"%s"%s' % (linha, virgula))
    a('\t\t},')
    # `slotCount` e `ClassNum` nasceram zero fixo, e por seis itens
    # seguidos isso esteve certo: os nossos nao tinham cova nem
    # visual de cabeca. O Chapeu do Eden (19272) e o primeiro que
    # tem os dois, e zerar qualquer um dos dois falha CALADO - o
    # nome sai sem o "[1]" e a janela de encaixe de carta nao
    # sabe da cova, e o ClassNum e o id de visual que o cliente usa
    # para desenhar a peca na cabeca. Continuam OPCIONAIS: quem nao
    # declarar segue com zero, que e o que os seis anteriores
    # querem.
    a('\t\tslotCount = %d,' % item.get('covas', 0))
    a('\t\tClassNum = %d,' % item.get('visual', 0))
    a('\t\tcostume = false')
    a('\t},')
    return '\r\n'.join(linhas)


def aplica(caminho, verificar):
    if not os.path.exists(caminho):
        raise Erro('nao achei %s' % caminho)
    fh = open(caminho, 'rb')
    dados = fh.read()
    fh.close()
    antes = len(dados)
    print 'arquivo: %s' % caminho
    print 'tamanho: %d bytes, %d entradas' % (
        antes, len(CABECALHO.findall(dados)))
    print

    mudou = False
    for item in ITENS:
        # O nome vive em unicode na receita; para o console desta maquina ele
        # vai em cp1252, como vai para o arquivo.
        nome = item['nome'].encode('cp1252', 'replace')
        novo = monta(item, arte_do(dados, item))
        lim = bloco(dados, item['id'])
        if lim is None:
            pos, ant, seg = onde_entra(dados, item['id'])
            dados = dados[:pos] + novo + dados[pos:]
            print '  [novo   ] %d %s  (+%d bytes, entre %s e %s)' % (
                item['id'], nome, len(novo), ant, seg)
            mudou = True
        elif dados[lim[0]:lim[1]] == novo:
            print '  [ja tem ] %d %s  identica, nada a fazer' % (
                item['id'], nome)
        else:
            velho = lim[1] - lim[0]
            dados = dados[:lim[0]] + novo + dados[lim[1]:]
            print '  [troca  ] %d %s  (%d -> %d bytes)' % (
                item['id'], nome, velho, len(novo))
            mudou = True

    print
    if not mudou:
        print 'Nada a fazer: o arquivo ja esta como a receita pede.'
        return 0

    print 'tamanho: %d -> %d bytes  (%+d)' % (antes, len(dados),
                                              len(dados) - antes)
    if verificar:
        print '\n--verificar: nenhum byte foi gravado.'
        return 0

    backup = '%s.BACKUP-%s' % (caminho, time.strftime('%Y%m%d-%H%M'))
    shutil.copy2(caminho, backup)
    print 'Backup: %s' % os.path.basename(backup)

    fh = open(caminho, 'wb')
    fh.write(dados)
    fh.close()
    print 'Gravado: %s' % caminho
    print
    print 'O cliente le o itemInfo.lua so na inicializacao - feche e reabra.'
    return 0


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) > 1:
        print __doc__
        sys.exit(1)
    try:
        sys.exit(aplica(args[0] if args else ITEMINFO,
                        '--verificar' in sys.argv))
    except Erro as e:
        print 'ERRO: %s' % e
        sys.exit(1)
