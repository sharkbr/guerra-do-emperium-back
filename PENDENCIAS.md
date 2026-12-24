# Pendências — Guerra do Emperium

**Só o que está em aberto.** O que já foi feito vive em `HISTORICO.md`; regras e
ordem de trabalho no `CLAUDE.md`; tabelas de consulta em `REFERENCIA.md`.

**Onde escrever:** ao concluir um item daqui, **apague-o deste arquivo** e
registre o que foi feito no `HISTORICO.md`, com data absoluta. Um item que
sobrevive aqui depois de pronto é ruído — foi por isso que este arquivo foi
separado em 2026-08-07.

> Este arquivo é versionado: **nunca colar senha real aqui.** As senhas reais
> vivem em `rathena/conf/import/`, que está fora do git.

Estado em 2026-08-08.

---

## 0. O bucket vai para a pasta `libraro/` — o código mudou, o bucket ainda não (2026-10-07)

O bucket `ftn` deixou de ser só nosso: outros projetos vão criar as pastas
deles, e tudo deste mora em `libraro/`. **O código já aponta para lá** —
`basePadrao` em `patcher/main.go` (com `VERSAO = 7`), o `publica_cliente.sh`
(variável `PASTA`, sobrescrevível por `SPACES_PASTA`) e o `SITE_DOWNLOAD_URL`
dos modelos. **Os objetos continuam na raiz**, e a ordem abaixo é a que não
deixa ninguém sem jogo no meio do caminho. Passos 1–3 rodam no **Windows** (a
chave do bucket só existe lá).

1. ~~**Copiar** a raiz para `libraro/`~~ — **FEITO em 2026-10-07, no
   Windows**: 7 objetos copiados no servidor, `rclone check` com 0 diferenças
   contra a raiz, `--confere` lista os 7 e o CDN dá 200 em
   `/libraro/base.txt`. A `libraro/Jogar.exe` ainda é o **6** (cópia da raiz)
   até o passo 2. Era: **copiar** a raiz para `libraro/`, sem apagar nada. É cópia no servidor,
   não sai byte desta máquina:
   `rclone copy spaces:ftn spaces:ftn/libraro --exclude "libraro/**" --s3-acl public-read`
   e conferir com `ferramentas/publica_cliente.sh --confere` (tem de listar os
   7 objetos e o CDN responder 200 em `/libraro/base.txt`).
2. ~~**Publicar o Atualizador 7**~~ — **FEITO em 2026-10-07**: canal
   (`Jogar-7.exe`) e `libraro/Jogar.exe` com o mesmo sha256
   (`6dfddc50…`). O CDN segura a cópia velha por até 600 s
   (`Cache-Control: max-age=600`), então logo depois de subir o sha pela
   URL limpa ainda é o do 6 — esperar, não reenviar. Era: publicar nos dois destinos (`RECEITAS.md` §11 — o
   passo 3 já sobe para `libraro/Jogar.exe`).
3. **Trocar o botão Baixar** em produção: `SITE_DOWNLOAD_URL` em
   `/etc/guerra/site.env` para `https://cdn.filiponegrao.com.br/libraro/Jogar.exe`
   e reiniciar o **site** (não o jogo).
4. **Só depois de um tempo, apagar a raiz.** Até lá ela atende o `Jogar.exe`
   velho que alguém baixou e ainda não abriu — ele pede a base na raiz. Quem
   já instalou não depende dela: o Atualizador 7 chega pelo canal, e um
   `Jogar.ini` com o endereço antigo é trocado pelo novo na leitura
   (`baseAntiga` em `patcher/main.go`).

---

## 0a. O painel de usuários — falta a conferência na tela do dono (2026-09-10)

**Está no ar.** Tabela aplicada e `implanta_site.sh` rodado em 2026-09-10; as
rotas `/api/admin/*` respondem 401 em vez de 404 e o HTML novo é servido. O que
foi feito e por quê está no `HISTORICO.md`, seção *"O painel de usuários, e a
trava que já não era mais de IP"*.

**Falta uma coisa só: abrir com a conta certa e olhar.** O painel só aparece
para `group_id >= 99`, e hoje **só a `librasupremo` (2000004)** tem isso — a
`fantasma` é grupo 20. Entrar com qualquer outra conta não mostra o botão, e é
o que aconteceu na primeira tentativa do dono.

| o quê | o que tem de acontecer |
|---|---|
| o botão | **Usuários** no topo do painel, em dourado |
| a lista | as contas do servidor, com o selo de situação em cada uma |
| bloqueios de endereço | deve dizer que está vazia — o ban automático saiu em 2026-09-06 |
| os números de tentativa | se **todos** derem 0, o `loginlog` está noutro banco (`log_db_db` do `conf/import/inter_conf.txt`) e o painel perdeu essa metade |
| as datas | `último login` tem de bater com o horário de Brasília. Três horas a menos = o `loc=Local` não pegou |

**O que ainda não se sabe:** nenhuma conta em produção estava travada na hora
do deploy, então o rótulo *"travada sozinha"* — o que separa a trava de senha
errada do castigo de gente — **ainda não foi visto com dado de verdade**. A
lógica foi conferida contra os três casos que se parecem, mas em banco de
teste. Da próxima vez que um jogador errar a senha sete vezes, é a hora de
olhar: a ficha dele tem de sair em azul, dizendo que passa sozinha.

---

## 0b. Os três relatos de 2026-08-17 — estilista, carta e janela de missões

Três coisas relatadas pelo dono depois de jogar. **A primeira (o Cupom de Roupa)
foi resolvida e conferida em jogo em 2026-08-22** — eram três defeitos
empilhados, e o registro está no `HISTORICO.md`, "O estilo de corpo que nunca
chegou a existir". As outras duas continuam abertas por falta de uma observação
que só o jogo dá.

### b) Carta Senhor das Trevas (4168) não abre a janela de encaixe — ABERTO

O que já está apurado, e o que ainda falta:

- **O `Locations: Shoes` está certo.** O nosso `item_db` e a descrição do bRO
  (`estado_item.py --id 4168 --descricao` → *"Equipa em: Calçado"*) concordam.
  Não é o caso da §4.14 — quem espera armadura está lembrando de outro servidor.
- **A janela só lista equipamento NÃO EQUIPADO.** O `clif_use_card`
  (`src/map/clif.cpp`) pula o que já está no corpo
  (`if( sd->inventory.u.items_inventory[i].equip > 0 ) continue;`), pula o não
  identificado e pula o que não tem cova livre. **Sem nenhum candidato o
  servidor não manda pacote nenhum** (`if( !c ) return;`) — nada acontece na
  tela, sem erro e sem linha de log.
- **No banco não há uma Carta Senhor das Trevas** em inventário, carrinho nem
  armazém de personagem nenhum (medido em 2026-08-17). O Abemus tinha, no
  último save, **três calçados com cova livre e fora do corpo** (22203, 470112,
  470204) — com a carta na bolsa a janela teria aberto.

**Falta saber:** em que personagem, com que carta na mão e com quais calçados
na bolsa o teste foi feito. Se havia calçado com cova **fora do corpo** e a
janela não abriu, aí sim há bug, e o próximo passo é sondar o `clif_use_card`.

### c) A janela de missões não mostra as quests ativas — ABERTO

**Os dois lados foram conferidos em 2026-08-17 e os dois estão certos**, o que
deixa o defeito num lugar que só o jogo mostra:

- **Servidor.** O `quest_db` carrega inteiro (4821 do rAthena + 19 nossos, sem
  aviso no console do map-server) e o Abemus tem **16 missões ativas** gravadas
  na tabela `quest`. Nenhum *"quest N not found in DB"* no console, ou seja
  nenhuma foi descartada no `intif_parse_questlog`.
- **Cliente.** As 17 ids do Abemus **todas** têm entrada em
  `System\OngoingQuestInfoList_Sakray.lub`, com `Title`, `Description` e
  `Summary`. O arquivo passa no `luac -p`, tem 11.701 entradas, nenhum byte de
  controle, e a forma é a mesma do arquivo oficial do ROenglishRE.

**Uma parte do relato NÃO é bug:** a missão da **Sala Secreta da Ordem** nunca
apareceu nessa janela e não vai aparecer — ela é uma cadeia de diálogo guardada
na variável `SalaSecretaOrdem`, de propósito (ver o cabeçalho de
`npc/guerra/menino_do_amuleto.txt`). Não passa pelo sistema nativo de quest.

**O teste que decide, e é uma reabertura de cliente só:** trocar
`System\OngoingQuestInfoList_Sakray.lub` pelo `.COREANO` ao lado e abrir o
jogo. Se as missões aparecerem **em coreano**, o problema é o arquivo gerado;
se continuarem sumidas, o problema está no pacote ou na janela, e aí a próxima
sonda é ler o 0x09F8 saindo do servidor.

---

## 0c. Morroc destruída — só o minimapa (2026-09-26)

A cidade, a muralha de pé e os 19 guardas foram vistos e aprovados pelo dono
em 2026-09-26, e o mapa saiu no patch — ver `HISTORICO.md`, "Morroc
destruída". As colisões ficaram como estão: *"não vejo conflitos
prejudiciais"*.

Fica uma decisão: o **minimapa** (`texture\유저인터페이스\map\morocc.bmp`)
continua desenhando a cidade inteira. Só muda se incomodar.

---

## 0d. A Roleta do Cassino — só o deploy (2026-09-26)

Testada e aprovada pelo dono em DEV; o exe foi aos jogadores no **patch 0036**,
publicado. Falta o **deploy** do servidor (`implanta.sh`, do Mac): `src/` mudou,
então é recompilar lá. Até o deploy, quem abrir o cliente novo e clicar numa
máquina não acha NPC nenhum — o arquivo ainda não existe em produção, e nada
quebra.

Ficou como está, por decisão do dono: o "Success" da vitória aparece atrás da
roleta. Não se descobriu qual dos dois é (a palavra desenhada no quadro 7 do
`SlotMachine.spr` ou o efeito `TamingSuccess.str`, que nenhum código achado
dispara); ver `HISTORICO.md`, "A Roleta do Cassino".

---

## 0e. Evento de Natal — falta ver no jogo, o patch, e o destino da moeda (2026-12-23)

Montado e carregado no servidor local sem erro no log; **não foi visto em
jogo**. O que foi feito está no `HISTORICO.md`, "Evento de Natal".

**1. Ver no jogo (DEV), nesta ordem:**

- **a neve** em qualquer mapa — Prontera, um campo, uma caverna;
- **o Poring Noel** num campo (ex.: `prt_fild08`): o nome tem de sair
  "Poring Noel", e não "Santa Poring" — se sair em inglês, o `--ja--` não
  achou o `JapaneseName` do `db/guerra/mob_db_guerra.yml`;
- **o drop:** só Meia Furada, perto de 1 em cada 5. Se cair bala, bolo ou o
  Gorro de Natal, o `db/guerra/mob_item_ratio.yml` não foi lido — conferir o
  `- Path:` no rodapé de `db/mob_item_ratio.yml`. **Testar numa conta que
  NÃO seja GM de grupo 99+ não importa aqui** (drop não é trava de item), mas
  `@autoloot` ajuda;
- **o Papai Noel** em `prontera 155,182`: as duas trocas (todas / quantas) e
  a moeda chegando **com nome** — o cliente de DEV já tem a entrada;
- **a árvore** no lugar da fonte. É a peça mais arriscada: foi copiada de
  Lutie pelo `planta_adereco.py` e conferida só offline (contagem de objetos,
  quadtree). Olhar se ela assenta no chão (a base afunda 1,9 de propósito,
  como em Lutie), se os 12 brilhos ficam em volta dela e se não sobrou jato
  d'água da fonte. **Desfazer é apagar `cliente\data\prontera.rsw`.**

**2. O patch.** Depois do ok em jogo, e não antes (`RECEITAS.md` §11). O
ensaio já deu o número 0037 com os dois arquivos:

```
python ferramentas/monta_patch.py --nome "Evento de Natal" \
    --nota "Arvore de Natal na praca de Prontera" --nota "Moeda de Natal" \
    SystemEN/LuaFiles514/itemInfo.lua data/prontera.rsw
```

e o `publica_patch.sh`. Mais o **deploy** do servidor (do Mac): NPC, os dois
`db/guerra/` e o enxerto no `db/mob_item_ratio.yml` — `@reloadmobdb` +
`@reloadscript` em produção bastam, sem reiniciar. **Sem o patch a moeda
chega SEM NOME** para quem joga (CLAUDE.md §4.18).

**3. Onde a Moeda de Natal é gasta — decisão do dono.** Hoje o Papai Noel a
entrega e nada a aceita. O caminho natural é uma loja de troca (`barter`, não
`itemshop` — CLAUDE.md §4.10) no próprio Papai Noel ou ao lado dele, com os
visuais de Natal que o cliente já tem em português (Gorro de Natal, Tiara de
Papai Noel, Bigode de Papai Noel, Asas de Natal, Guardiã do Natal…).

**4. O fim do Natal.** Desligar é comentar as duas linhas do Natal no
`scripts_guerra.conf`. A árvore sai por **patch** que apague o
`data/prontera.rsw` (`--apagar`), e o `prontera.rsw` do cliente de DEV sai à
mão. A Moeda de Natal fica com quem tem.

---

## 1. Falta ver no jogo

Tudo abaixo está **escrito, registrado no `scripts_guerra.conf` e conferido
offline**, mas nunca subiu uma vez sequer. Não são bugs conhecidos — são coisas
sem confirmação in-game.

| O quê | Onde | Desde |
|---|---|---|
| Mercado Contemporâneo (9 lojas de equipamento) | `prontera`, grade 3×3 | 2026-08-01 |
| Capacete de Intensificação (400287) | Chapeleiro | 2026-08-02 |
| Mesmerita (reset) | `prontera 144,173` | 2026-08-04 |
| Funcionária Kafra da praça | `prontera 152,191` | 2026-08-04 |
| Armazém do Clã | `prontera 149,191` | 2026-08-04 |
| Xanin e Edgard (estilista de roupa) | `prontera 172,201` / `170,200` | 2026-08-04 |
| Mestre do Refino | `prontera 184,177` | 2026-08-04 |
| Mercado de Visuais (3 lojas de traje) | `prontera`, y=155 | 2026-08-05 |
| Mercado de Cartas (9 lojas, 1410 cartas) | `prontera`, y=149/143/137 | 2026-08-05 |
| Logue e Ganhe — 20 dias de Moeda Nova | janela do cliente, sem NPC | 2026-08-07 |
| Criança — link de navegação e balão de MVP | `comodo 207,148` | 2026-08-08 |
| Manteleiro (13 mantos cosméticos) | `prontera 155,131` — mudou de `163,155` em 2026-08-20 | 2026-08-08 |
| Mister Peso | `prontera 99,64` | 2026-08-08 |
| Mestre das Montarias (Riding Creature Master em PT) | `prontera 130,213` | 2026-08-08 |
| Área de Treinamento no lugar novo | `prontera 157,187` | 2026-08-08 |
| Placar da Arena — modal novo, na coordenada nova | `prontera 142,180` | 2026-08-08 |
| Caveira Humana caindo de jogador morto | `pvp_n_1-5` | 2026-08-08 |
| Teletransportadora de Alberta — chegada e NPC | `alberta 117,57` / `105,63` | 2026-08-08 |
| Sombrios Gerais — loja, sprite levantado e facing novo | `auction_01 193,58` | 2026-08-11 |
| 22 itens novos em 7 lojas, e 2 que mudaram de vitrine | `prontera`, y=155 e y=161/173 | 2026-08-12 |
| Tranqueiras (55 materiais pelo preço de compra) — **e o sprite de classe** | `prontera 151,131` | 2026-08-12 |
| Chapeleiro sem a Boina Alada (10 itens, era 11) | `prontera 151,173` | 2026-08-12 |
| **31 peças de cabeça nas três lojas da fileira de cima, e o preço novo** | `prontera`, y=173 | 2026-08-12 |
| Arena de Combate com a Morte (`4_M_DEATH`), virada para leste | `prontera 145,179` — mudou de `147,180` em 2026-09-03 | 2026-08-12 |
| Regra nova da arena: sem anti-conluio, com piso de -10 | `pvp_n_1-5` | 2026-08-13 |
| "Arena de Prontera" no minimapa **e** no letreiro de entrada | cliente, sem NPC | 2026-08-13 |
| Guia de Prontera de volta ao ar | `prontera 154,187` | 2026-08-12 |
| Ticket de Inventário e Rédea na Máquina | `prontera 167,199` / `comodo 214,185` | 2026-08-12 |
| `*` e `-` aceitos no nome de personagem (`char_name_option: 1`) | tela de criação | 2026-08-16 |
| 53 itens novos, as 6 lojas e o `@autoloot` do grupo 0 — **agora na produção** | `prontera` | 2026-08-16 |
| **As 22 lojas de Prontera todas a 1 zeny, e a revenda em 0** | `prontera`, os três mercados | 2026-08-17 |
| **Amanhece às 06:00, anoitece às 18:00** | mundo inteiro, sem NPC visível | 2026-08-17 |
| **O Evento de Refino ligado** | janela de refino | 2026-08-17 |
| **O pilar roxo e o som quando cai carta** | qualquer monstro que solte carta | 2026-08-17 |
| **Os três acessórios de lado trocado** (490290, 490336, 490337) | janela de equipamentos | 2026-08-17 |
| **Zé do Caixão — 8 caixas e cubos a 1 zeny** | `prontera 159,131` | 2026-08-20 |
| **O Manteleiro no lugar novo** (de `163,155`) | `prontera 155,131` | 2026-08-20 |

**A Tranqueiras é a única da lista que pode falhar por um motivo novo**, e ele
é do lado do cliente: ela usa **sprite 5 (`JOB_MERCHANT`), uma classe de
jogador**, e nenhum dos 26 mil NPCs do rAthena faz isso. O ramo do
`status_set_viewdata` que atende esse caso deixa o penteado em **0**, e este
cliente só tem de 1 a 42 — as duas linhas de `setunitdata` no `OnInit` existem
por causa disso. O que a tela decide, e só ela: **se o corpo E a cabeça
desenham**. Se não desenharem, a troca já está escolhida no cabeçalho do
arquivo — sprite **776 (`4_M_TWMIDMAN`)**, e as duas linhas de `setunitdata`
saem junto.

**Ela não deve imprimir aviso nenhum ao carregar**, e isso é a segunda coisa a
conferir. Enquanto era de 1 zeny, imprimia 25 `npc_parse_shop: ... discounted
buying price`; desde que passou a cobrar o **preço de compra do `item_db`**
(`-1` na linha do `shop`, 2026-08-12) a conta do `npc.cpp:4153` dá zero para os
55, porque todos têm `Sell` igual a `Buy/2`. Aviso que apareça aponta um item
cujo `Sell` não é `Buy/2` — o número no próprio aviso diz qual.

**O Ouro (969) está de volta na lista, e só é seguro enquanto o preço for o de
compra.** Ele saiu na manhã de 2026-08-12 e voltou na tarde, junto com a troca
de preço. Pôr a loja de volta a 1 zeny com ele dentro devolve 74.999 de lucro
por clique — o maior buraco que o projeto já teve. As duas decisões estão
amarradas; os cabeçalhos do arquivo e do `scripts_guerra.conf` dizem isso.

**As 31 peças de cabeça pedem uma conferência que as outras linhas não pedem:
o PREÇO na tela.** Foi a rodada que estreou a regra 16 do `CLAUDE.md` — item
com `Buy` no `item_db` entra pelo `Buy`, não a 1 zeny —, e o que decide é o que
a janela da loja mostra:

- **Chapeleiro (19 itens):** o **Elmo de Aegir** tem de aparecer a **200.000**.
  Se aparecer a 1, a linha do `shop` não pegou e o buraco de 99.999 por clique
  está aberto. Os outros quatro com preço são 5388, 19262, 18508 e 400194, os
  três primeiros a 20.
- **Ocleiro (27 itens):** dez com preço — o Fogo Fátuo (19380) a **10**, os
  outros nove a 20.
- **Retoqueiro (12 itens):** só a Aura Amaldiçoada (420105) a 20.

**O número de avisos de `discounted buying price` tem de CAIR, não subir.** As
16 peças com preço de compra não disparam o aviso; as 15 a 1 zeny disparam, e
só elas. Aviso com item **fora** dessas 15 é engano de preço — o ID sai no
próprio aviso.

E a **Touca Exótica (400308)** é o único item da rodada que não existe no
vendor: se ela não aparecer na vitrine, o problema é o `db/guerra/item_db.yml`,
não a loja. Ela também é a única das 31 com conjunto nosso (Carta Lady Branca,
`db/guerra/item_combos.yml`).

**A Sombrios Totais (189,58) está conferida em jogo** — corpo, sorteio e a lista
de prêmios, esta depois de tirar a indentação que colava as linhas
(`CLAUDE.md` §5).

Falta a **Gerais**, e ela pede três coisas de uma vez, porque os três defeitos
eram de camadas diferentes:

1. **`@reloadbarterdb` além do `@reloadscript`** — a mercadoria dela vive no
   `barters_guerra.yml`, e é o que faz a janela de troca abrir com as quatro
   linhas e o ícone da Moeda Nova. Nunca foi aberta.
2. **Fechar e reabrir o cliente** — o sprite dela precisa do override de `.act`
   (`levanta_sprite_npc.py 2_COLAVEND -53`) para não aparecer enterrado, e
   sprite só é relido na inicialização.
3. **Olhar para que lado ela está virada** — nasceu em facing 4 (errado, olhava
   para o sul) e foi para 2 (oeste, olhando para a Totais).

E ela carrega uma dívida que não é dela: **o override de `.act` está fora do
git** e some em cliente novo, sem erro nenhum. A receita para repor é uma linha,
e está em `ferramentas/levanta_sprite_npc.py`.

**O roteiro é o mesmo para todos, e a ordem importa:**

1. `@reloaditemdb` e **depois** `@reloadscript` — a loja valida cada ID ao
   carregar, então o `item_db` precisa estar de pé antes. Loja de troca pede um
   terceiro, no meio: `@reloadbarterdb`.
2. **Fechar e reabrir o cliente** — entradas novas de `itemInfo.lua` e
   `accessoryid.lub` só são lidas na inicialização. Sem isso o item aparece sem
   nome ou o chapéu continua invisível, e a conclusão errada é achar que o
   script falhou.
3. Ir a Prontera, abrir cada loja e comprar um de cada. **É abrir a loja que
   dispara a caixa modal de arte faltando, não equipar.**

**Três coisas para olhar na primeira subida:**

- **Mercado de Cartas, loja de arma:** carrega 255 cartas na linha do `shop` e
  as outras 104 por `npcshopadditem` num `OnInit`. Se o `OnInit` falhar, a loja
  abre com 255 e **não dá erro nenhum** — o sintoma é só a lista curta. Conferir
  contando: `Carta de Arma` tem de mostrar **359**.
- **Honra de Combate:** exige rodar `sql-files/guerra_arena_pvp.sql` antes de
  subir, e **reiniciar o map-server** (não basta `@reloadscript`). Sem a
  tabela ninguém pontua, mas o anúncio de morte continua saindo — e é esse o
  sintoma que aparece primeiro.

  **A regra mudou em 2026-08-13** e o roteiro de teste mudou junto. São três
  coisas para provar, e duas delas só aparecem com um alvo **negativo**:
  (1) matar quem tem 0 ou mais pontua o matador e derruba o morto em 1;
  (2) matar quem já está negativo **não** dá ponto a ninguém, mas **continua**
  derrubando o morto — este é o caso que o código não fazia até agora;
  (3) o morto para em **-10** e não desce mais, e o número da placa tem de
  bater com o do modal de reputação (é o mesmo piso escrito em dois lugares —
  ver `ARQUITETURA.md` §4). Não há mais limite por par de contas nem espera
  entre uma morte e a seguinte: matar dez vezes seguidas tem de valer dez
  vezes, enquanto o alvo estiver em 0 ou acima.
- **Manteleiro:** é a primeira loja de manto cosmético do projeto, e é onde a
  arte nova de 2026-08-08 aparece. O que provar: (1) a loja **abre** — item sem
  os 4 arquivos de item dispara caixa modal ao abrir, não ao equipar; (2)
  **equipar cada um dos cinco que vieram do bRO** (480055, 480096, 480117,
  480118, 480121) e ver o manto desenhado, porque é aí que a sprite por classe
  é lida. Um `Cannot find File` ao equipar significa que a classe do
  personagem de teste ficou de fora da cópia — repor com
  `python ferramentas/instala_manto.py --ids <id> --aplicar`; (3) a **Aura
  Nevada** (480097) não veste manto nenhum e não é falha: ela é efeito de tela.

- **Arena, Área de Treinamento e Placar:** os três já trocaram de célula três
  vezes, e desde 2026-08-13 **não estão mais na mesma fileira**: a placa ficou
  em `142,180` e a porta do treino sozinha em `157,187`. A porta da arena
  dividiu o `y=180` com a placa até 2026-09-03, quando desceu para `145,179`. Nenhum dos dois arquivos da arena desliga
  NPC do rAthena hoje — o `disablenpc` saiu em 2026-08-12 —, então o sintoma
  antigo (NPC empilhado, sem erro no log) já não se aplica a eles; o do campo
  de treino ainda usa a receita e ainda imprime `debugmes` se errar o alvo. O
  que conferir na tela: **a placa aparece** em `142,180` (célula andável, sem
  vizinho a menos de quatro casas). O sprite da porta voltou ao `4_M_DEATH` no
  mesmo dia e já foi visto em jogo — esse não está mais em aberto.

- **Logue e Ganhe:** a janela abre sozinha no login e **não tem NPC** — se não
  aparecer, o roteiro acima não ajuda. O que provar, nesta ordem: (1) a janela
  abre e mostra **20 quadrados de Moeda Nova**, 10 nos dezenove primeiros e
  **50 no vigésimo** — se o ícone ou a quantidade divergirem, quem está
  desatualizado é o `CheckAttendance.lub` do cliente, não o servidor; (2) o
  prêmio chega por **RoDEX**, não direto no inventário; (3) o botão recusa a
  segunda retirada no mesmo dia.

  **Fechar e reabrir o cliente é obrigatório aqui**, e não pelo `itemInfo.lua`:
  o `System\CheckAttendance.lub` também só é lido na inicialização.

- **As células da escrivaninha do Centro da Ordem** (`auction_01`, escritas em
  2026-08-11). O móvel em si **já foi conferido pelo dono** — posição, tamanho
  e rotação passaram de primeira. O que falta é o bloqueio, que é a outra
  metade e mora no servidor: cinco `setwall` no `OnInit` de
  `npc/guerra/centro_da_ordem.txt`. Pede **`@reloadscript`** (só isso — o
  `.rsw` já está instalado). O que provar: (1) andar em volta e **não
  atravessar** `191,70-73` nem `192,73`; (2) **nenhum `debugmes`
  "A MESA ESTA ATRAVESSAVEL"** no log do map-server — é o aviso que o próprio
  bloco imprime se alguma célula não pegar; (3) que o caminho **contorna** a
  mesa em vez de o personagem travar, que é o sintoma de o cliente e o
  servidor discordarem.
  **A mesa cobre mais do que as cinco células**: a pegada medida é `x191-192`
  em `y70-73`, então dá para entrar em `192,70`, `192,71` e `192,72` — a
  metade leste do tampo. Foi entregue assim porque foi assim que veio o pedido;
  fechar é acrescentar os três pares ao `setarray` do bloco.
  **Mas fechar deixou de ser gratuito em 2026-08-11:** o Egebreu
  (`npc/guerra/comprador_de_caveiras.txt`) foi posto em `192,72`, uma das três.
  Fechá-la o deixa **em célula bloqueada** — ele continua clicável, mas ninguém
  mais encosta nele, e nada avisa. Quem fechar as três decide antes: ou deixa
  `192,72` de fora do `setarray`, ou move o Egebreu para `193,72` (anda, está
  livre, uma célula a leste, mesmo facing).

- **O sofá da alcova norte do Centro da Ordem** (`auction_01 179.5,84.0`,
  instalado em 2026-08-11). **Não pede `@reloadscript`** — não há script nesta
  peça; pede o cliente **reler o mapa**, ou seja sair e voltar ao salão
  (reabrir o cliente é a garantia). O que provar: (1) que ele aparece **entre**
  as células `179,84` e `180,84`, e não meia célula para o lado; (2) que está
  **de frente para o sul**, com o encosto na drapeação do fundo — a rotação foi
  medida e não escolhida (ver `HISTORICO.md`), mas é a primeira vez que essa
  medição decide alguma coisa, e é a tela que a confirma; (3) o **tamanho**:
  5,54 × 2,25 células numa alcova de ~9, com 1,7 de folga de cada lado — se
  ficar grande, o campo é a escala, e os usos oficiais descem até 0,80.

  **Ele não bloqueia passagem**, e isso é o esperado: as células `x177-182` em
  `y83-85` continuam andáveis e dá para atravessar o móvel. Fechar é um
  `setwall` no `centro_da_ordem.txt`, como o da escrivaninha — e aí vale a
  mesma conversa da mesa, sobre o Egebreu e as células dele.

- **As duas estátuas dos plintos do sul do Centro da Ordem**
  (`auction_01 182.5,68.5` e `176.5,68.5`, instaladas em 2026-08-11). Como o
  sofá: **não pede `@reloadscript`**, pede o cliente **reler o mapa** — sair e
  voltar ao salão. O que provar: (1) que cada uma está **centrada no seu
  plinto de 2×2**, e não meia célula para o lado; (2) o **facing**, que é a
  parte com risco de verdade — a `prn_statue_03` deve olhar para **oeste**
  (para o meio do salão) e a `prn_statue_08` para o **sul** (para a entrada,
  `177,67`). A convenção de ângulo está medida três vezes (ver
  `HISTORICO.md`), mas nesta família **modelos vizinhos têm frentes
  opostas** — a `prn_statue_02` está 180° fora da `_08` no `prt_lib` —, então
  estátua de costas é o defeito plausível aqui, e é mudar um número na receita.
  (3) O **tamanho**: 5,0 e 4,8 células de altura, contra os 29,25 unidades dos
  quatro `동상` que o salão já tem em pé. A `_03` passa **0,22 unidade** da
  beirada do plinto com um braço, a 3,5 células de altura — está previsto e
  medido; se incomodar na tela, o campo é a escala (0,96 resolve, ao custo de
  sair do 1,0 oficial).

  **Estas duas não precisam de `setwall`**, e é a primeira peça do salão que
  não precisa: as células dos plintos já nascem **bloqueadas** no `.gat`.

- **Os oito guardas do Centro da Ordem** (`npc/guerra/guardas_do_centro.txt`,
  escritos em 2026-08-11). Pede **`@reloadscript`** — nada de cliente. O que
  provar: (1) que **nascem os oito**, e não sete: os oito se chamam `Guarda` na
  tela e se distinguem só pelo sufixo `#co_*` do nome único, e nome único
  repetido faz o segundo não nascer, calado; (2) que cada um está **virado para
  a célula que o dono pediu** — o facing foi calculado da tabela do `dirx`/`diry`
  (`unit.cpp:70`), que anda anti-horária, e com a câmera padrão deste cliente as
  direções caem na diagonal da tela, então a conferência é olhar **para onde ele
  aponta no mapa**, não o lado da tela; (3) que os dois de `184,80` e `171,86`
  passam de tela com o `next` e fecham sem sobra.

  As dezesseis células (as oito deles e as oito que olham) já foram conferidas
  andáveis no `map_cache`, e nenhuma colide com NPC.

  **Duas coisas ditas ao dono e ainda não decididas por ele**: a fala de
  `184,80` diz "Crânios Humanos" e o item que existe é a **Caveira Humana**
  (30995) — quem procurar "Crânio" no inventário não acha nada; e a
  **Face-Sombria** (fala de `188,86`) não existe em lugar nenhum do servidor,
  nasce ali como boato.

---

## 1a2. Os três pedidos de 2026-08-17 — as sondas de cada um

**Os três estão NO AR desde 2026-08-17, 02:05** — deploy do `be300c0` para o
`7692aba`, com reinício dos quatro servidores, que é o que o Evento de Refino
exigia e valeu pelos `@reload*` dos outros dois. O que o servidor podia
responder já respondeu (`HISTORICO.md`, "O deploy, na madrugada do mesmo dia"):
os dois `.yml` carregaram, nenhum `Unknown syntax`, nenhum erro de script, e os
avisos de `discounted buying price` sumiram.

**Sobram as sondas de TELA**, e são diferentes em cada:

### O zeny infinito das lojas

Já carregado: `db/guerra/item_db_lojas.yml`, 1.603 entradas. (Se um dia mudar
sem reinício, os comandos são `@reloaditemdb` e `@reloadscript`.)

A sonda é uma só, e **não** é abrir a loja: comprar qualquer coisa no Ocleiro e
tentar vender ao próprio NPC. Tem que aparecer **0 zeny**. O item que responde
mais rápido é o **Tapa-Olho Ferido (19446)**, que valia 1.000.000 antes.

**Cuidado com a conta de teste:** grupo 99 não ajuda nem atrapalha aqui — preço
não passa pelas travas do §4.7 —, mas o `Descontar`/`Overcharge` de Mercador
**muda os dois lados**, então medir com um Mercador de nível alto dá outro
número. A sonda offline equivalente, e que não precisa de jogo, é
`python ferramentas/zera_revenda_das_lojas.py --conferir`.

**O que também precisa ser olhado:** o Elmo de Aegir (18728) voltou de 200.000
para 1 zeny na vitrine do Chapeleiro. Ele é a peça mais visível da mudança de
regra, e se alguém já comprou por 200.000 vai notar.

### O ciclo do dia

Já no ar, e o relógio da produção estava certo na subida (`Mon Aug 17 01:58
-03`) — então o `OnInit` das 02:05 deve ter posto o mundo em **noite**, e a
primeira prova natural são as **08:00 de 2026-08-17**.

Não há o que clicar. A sonda barata: `@time` para ver a hora do servidor e
esperar as 08:00 ou as 20:00 — ou, sem esperar, `@day` e `@night` na mão para
conferir que o efeito de escurecer chega. **Prontera tem o mapflag
`nightenabled`**, então serve de mapa de teste; masmorra e instância não
escurecem, e isso não é defeito.

O `OnInit` acerta o estado na subida: se o `@reloadscript` for dado depois das
20:00, o servidor deve **anoitecer na hora**, com a mensagem "Está
anoitecendo." na caixa de chat. Se não anoitecer, o suspeito é o relógio da
máquina, não o script — a sonda é `ssh <servidor> date`.

### O Evento de Refino

Já no ar: `db/guerra/refine_evento.yml`, 9 entradas lidas no boot das 02:05.
(**Não tem comando `@`** — ligar ou desligar é sempre reinício do map-server.
Login e char podem ficar de pé.)

A sonda que decide é a **janela de refino**, não o log: pôr um equipamento no
+10 e olhar a chance que ela mostra do +10 para o +11. Com o evento ligado deve
ser **40%** numa arma nível 1 ou 2 (era 18%) e **20%** numa armadura (era 8%).

Duas coisas que podem enganar:
- **o teto de refino é +16**, então não há o que ver de +17 para cima;
- **a janela não mostra minério que o jogador não tem**. Para conferir o HD é
  preciso ter HD Bradium/Carnium na mochila, senão a linha simplesmente não
  aparece e a leitura vira "o evento não pegou".

**Se ficar caro demais**, desligar é uma linha: comentar
`- Path: db/guerra/refine_evento.yml` no rodapé de `rathena/db/refine.yml` e
reiniciar o map-server de novo.

## 1b. Vence em dezembro de 2027 — os ciclos do Logue e Ganhe

`rathena/db/guerra/attendance.yml` tem **17 ciclos**, um por mês civil, e o
último termina em **2027-12-31**. Passado isso o sistema **morre calado**: sem
janela, sem erro, sem linha de log — o rAthena apenas não encontra período
corrente.

O conserto é uma linha: adiantar `ULTIMO` em
`ferramentas/monta_logue_e_ganhe.py` e rodar. Ele regrava os dois lados
(servidor e cliente) de uma vez. Ver `RECEITAS.md` §10.

Contexto de cada um: `HISTORICO.md`, e o cabeçalho do arquivo em `npc/guerra/`.

---

## 1c. O Corredor Fantasma — o que ficou em aberto

**A sala foi validada em jogo em 2026-08-08** e saiu do §1. O que sobrou aqui
não impede jogar: o primeiro é decisão, não esquecimento, e o segundo é só
confirmação que falta.

> **O destino da flor deixou de estar aberto em 2026-08-08.** A Alleria
> (`comodo 221,182`) paga 1 Moeda Nova por Flor Visionária — ver `HISTORICO.md`,
> seção "A Flor Visionária ganhou destino". Não é a troca do bRO (10 Flores por
> um Prêmio Visionário, com sorteio de carta de MVP), que continua cortada; os
> itens dela seguem sem uso no vendor (`23684` Cartão Visionário e o
> `IG_2018_VISIONARY_CARD` que ele abre). Os NPCs novos ainda não subiram — estão
> no §1.

**1. Os chefes aparecem com nome em inglês.** Nome de monstro vem do
**servidor**, não do `itemInfo.lua` — então o Corredor mostra "Amon Ra", não
"Amon Rá". Consertar é um `db/guerra/mob_db.yml` só com `Id` e `Name`, mas
**vale para o servidor inteiro**, não só para esta sala: é uma frente de
tradução própria, irmã da do §3, e não uma correção do Corredor. As linhas de
spawn já usam `--ja--`, então acompanham sozinhas no dia em que isso for feito.

**2. Os dois números novos nunca foram vistos em jogo.** O teste que aprovou a
sala pegou a versão de **2 flores garantidas e 65 chefes**. Logo depois eles
viraram **1 flor a 30% e 130 chefes**, e essa versão só foi conferida no boot
do servidor — não jogando. Nada sugere problema (é o mesmo caminho de código,
com outros números), mas fica dito.

Ao conferir a flor: **três mortes secas seguidas não querem dizer nada** com 30%
de chance — dá quase 35% de acontecer por acaso. Contar umas dez antes de
suspeitar. Se em dez não vier nenhuma, o suspeito é o nome do evento na linha de
spawn, e a armadilha está no `CLAUDE.md` §5.

**3. O Instinto de Defesa foi proibido na sala em 2026-08-18 — falta LINKAR e
ver em jogo.** O que foi feito está no `HISTORICO.md`, "O Instinto de Defesa dos
MVPs". Compilado sem erro com `-t:ClCompile`, mas **sem link**, porque o
map-server estava no ar: o exe do dev continua sendo o de 2026-08-17 21:57.
Como é código e não `db/`, **não tem comando de recarga** — nem em dev nem na
produção, que só recebe pelo `implanta.sh` (e o deploy sai do Mac).

Em dev, nesta ordem:

```
python ferramentas/servidor.py parar
MSBuild.exe src/map/map-server.vcxproj -p:Configuration=Release -p:Platform=x64 "-p:SolutionDir=<raiz>/rathena/"
python ferramentas/servidor.py subir
```

Como conferir: entrar na sala com **adaga ou espada** (o reflexo só alcançava
essas armas), achar um dos dois **2239 Stalker Gertie** e bater. Antes, três em
cada quatro golpes voltavam metade do dano; depois, nenhum — e não deve mais
sair animação de habilidade em cima dele.

**Duas decisões ficaram com o dono, e nenhuma foi tomada por conta própria:**

- **O 2239 continua com a habilidade fora daqui** — na instância Laboratório do
  Wolfchev —, e os irmãos dele (**2225 Gertie** e **2232 Stalker Gertie**) a têm
  em `lhz_dun04`. O bloqueio é por mapa, e só `vis_h01` entrou. Estender é uma
  linha na tabela.
- **Os outros reflexos da sala ficaram de pé**: `CR_REFLECTSHIELD` em seis
  chefes (1086, 1719, 2068, 2202, 2235, 2319) e `NPC_MAGICMIRROR` em três (1871,
  1874, 2131). Devolvem menos e passam pela redução geral, mas se doerem também
  são duas linhas na mesma tabela.

---

## 1d. A Teletransportadora oferece destino que derruba o cliente

Aberto em 2026-08-08, e **não** é sobre o Corredor Fantasma — apareceu ao testar
ele. O personagem foi levado ao "Sticky Sea" (`1@slug`) e o cliente caiu, com o
personagem **preso**: ao reconectar ele voltava ao mapa quebrado e caía de novo.

A causa é a regra 6 do `CLAUDE.md` na forma completa:

| | |
|---|---|
| `1@slug` no `db/map_index.txt` do rAthena | **sim** — o servidor aceita o warp |
| `.rsw`, `.gat`, `.gnd` no GRF deste cliente | **nenhum dos três** |
| Apelido no `resnametable.txt` | **não** — não é o falso negativo do `pvp_n_1-5` |

O `npc/custom/warper.txt` é o do próprio rAthena (Euphy), montado para um
cliente moderno, e **o `1@slug` não deve ser o único**: o menu de Instâncias e o
de Masmorras têm mapas pós-2021 que este kRO de 2021-11-03 não tem.

> **Metade varrida em 2026-08-08.** Os **109 mapas do `db/re/instance_db.yml`**
> foram cruzados com o `data.grf`: 73 das 78 instâncias têm todos os mapas, e as
> 5 restantes dependem de quatro mapas ausentes — `1@iwp`, `1@jorchs`,
> `1@jorlab`, `1@whl`. Os quatro **já estão comentados** no
> `conf/maps_athena.conf`, então o `@warp` para eles agora responde "mapa não
> encontrado" em vez de prender o personagem. As cinco instâncias não perdem
> nada: nenhuma tem script, são registros órfãos do `db/`.
>
> **Falta ainda a varredura do menu de Masmorras** e dos destinos do
> `teletransportadora.txt` que não são instância — é lá que o `1@slug` mora.

**Sobre o passo 2 da receita abaixo:** o `resnametable.txt` deste cliente existe
e tem 2155 linhas (dentro do `data.grf`, sem cópia solta em `data\`) — a
checagem de apelido é obrigatória mesmo. Nenhum dos quatro mapas acima está
apelidado; eles faltam de verdade.

### Como fechar

A varredura é barata e já existe pronta em pedaços — `ferramentas/grf.py` lista
os `.rsw` do GRF, e foi assim que o `vis_h01` foi aprovado antes de virar o
Corredor. O que falta é o laço:

> **A cópia do passo 3 já existe desde 2026-08-08.** É o
> `npc/guerra/teletransportadora.txt`, criada por outro motivo (mover o par de
> Alberta — ver §4c), e é ela que sobe hoje. O passo 3 deixou de depender de
> nada: é editar aquele arquivo. O que falta é a varredura dos passos 1 e 2.

1. Extrair todo `warp "<mapa>"` do `npc/guerra/teletransportadora.txt`.
2. Cruzar com os `.rsw` do `data.grf` **e com o `resnametable.txt`** — pular a
   segunda tabela dá falso positivo em mapa apelidado.
3. Podar do menu os que faltarem — em cópia nossa em `npc/guerra/`, **não**
   editando o arquivo do rAthena (o cabeçalho do `scripts_guerra.conf` já
   registra que é esse o caminho no dia em que se quiser versão própria).

**Tirar personagem preso**, enquanto isso: com ele offline (`online = 0` na
tabela `char`), `UPDATE char SET last_map='prontera', last_x=152, last_y=188
WHERE char_id=...`. Conferir o `save_map` junto — se ele também estiver no mapa
quebrado, o personagem volta para lá ao morrer.

---

## 1e. A Criança de Comodo — duas estreias

Aberto em 2026-08-08, com a NPC de `comodo 207,148`
(`npc/guerra/crianca_de_comodo.txt`). A NPC em si está na tabela do §1, com
todas as outras que faltam ver no jogo. O que fica aqui é o que **não** se
resolve olhando a NPC aparecer.

**1. Os links de navegação são os primeiros do projeto, e desde 2026-08-13 são
dois.** "Fica aqui o Corredor" e "Fica aqui" são etiquetas `<NAVI>` dentro do
`mes`, e quem as lê é o **cliente**, não o servidor — então nada no log do
map-server vai dizer se funcionou. O que provar, nesta ordem: (1) o texto sai
**azul e sublinhado**, não com as etiquetas à mostra — se aparecer `<NAVI>` cru
na tela, este cliente não tem o recurso e o conserto é tirar a etiqueta; (2)
clicar no primeiro traça o caminho até `comodo 208,187` (o Espectro) e clicar no
segundo até `comodo 154,98` (a porta leste do Cassino) no minimapa.

Os dois links convivem na mesma janela e apontam para lados opostos da cidade —
o Espectro fica ao norte, o Cassino a oeste. **Clicar num e depois no outro** é o
teste que separa "o link funciona" de "o link é decorativo": se o segundo clique
não redesenhar o caminho, o marcador está preso no primeiro alvo.

Se sair o caminho mas sem marcador, é o campo do ícone (`000`, sem ícone) — o
cabeçalho do arquivo explica os três números e o que trocar. Se der para clicar
e nada acontecer, o suspeito é a tabela de navegação do cliente, e **não** o
script: `comodo` foi conferido em `navi_map` antes de escrever, mas o override
em `cliente\data\luafiles514\lua files\navigation\` é do ROenglishRE e pode
estar descasado do GRF de 2021 — a armadilha de sempre.

**2. O balão de MVP nunca foi disparado por NPC nosso.** É `specialeffect
EF_MVP` (68) num `OnTimer3000`, e o caminho é outro que o do emote da Alleria:
aquilo é `emotion`, isto é efeito de tela. Deve subir de 3 em 3 segundos sozinho,
sem clicar. **Não confundir com o emote da Alleria**, do outro lado da cidade: o
dela é um balão de conversa com a mão chamando; o desta é o banner de MVP, o
mesmo que sobe quando um chefe morre.

**3. O sprite mudou em 2026-08-13**, a pedido do dono: era 944 (`4_M_DST_CHILD`,
o menino da própria Comodo), passou a **962** (`4_M_RUSCHILD`, o menino de
Rachel). As duas conferências de sempre foram feitas — `JT_4_M_RUSCHILD = 962` no
`npcidentity.lub` deste cliente e no `src/map/npc.hpp`, com
`data\sprite\npc\4_m_ruschild.spr` e `.act` na tabela do `data.grf`. O que falta
é olhar: **sprite de criança fica enterrado no chão com facilidade** (a
armadilha do `.act`, `CLAUDE.md` §5), e o 962 nunca foi usado neste servidor.

**A promessa do Cassino fechou.** A segunda caixa prometia, desde 2026-08-08, um
cassino que não existia — adiantamento deliberado, e a coordenada da Criança foi
escolhida em cima disso (`207,148` é o canto de aposta de Comodo). O **Cassino
Casa Rosa** entrou em 2026-08-12 (`npc/guerra/cassino_de_comodo.txt`, §1m), e em
2026-08-13 a frase ganhou o nome dele e o link para a porta.

O par de `npc/other/comodo_gambling.txt` do rAthena continua exatamente ali — a
**Devellin** de `204,148` (três células da Criança) e a **Kachua** de `219,158`,
as duas em inglês, à espera da frente de tradução do §3. O Cassino nasceu no
`cmd_in02` e **convive** com elas; não houve substituição.

---

## 1f. As instâncias da Ordem dos Exploradores — falta ver no jogo

Aberto em 2026-08-08. **A Ordem dos Exploradores já está construída** — ver a
§1g. O que continua em aberto é o outro lado: as **instâncias que ela manda
caçar** nunca foram abertas em jogo, uma a uma.

Isso importa mais agora do que quando esta seção nasceu. Cada uma das 14
missões escritas aponta para o chefe de uma destas instâncias, e o Id de mob
de cada alvo foi lido do `monster`/`areamonster` do script, não testado. Uma
instância que não abre, ou um chefe que não nasce, deixa a missão
correspondente **impossível sem nada no log**.

**A Vila dos Porings foi vista no jogo em 2026-08-08 e funcionou.** É a
primeira instância validada, e por isso é também o teste recomendado da Ordem
inteira (§1g, passo 2). **Faltam 15.**

### O que já está resolvido, e é quase tudo

**As instâncias do rAthena já estão todas carregadas.** O caminho é
`npc/re/scripts_main.conf` → `npc/re/scripts_athena.conf:65-112` (47 arquivos,
só `WaveMode.txt` comentado) + `npc/scripts_athena.conf:120-123` (4 pre-RE).
**Não há nada a "ativar"** — exceto uma, abaixo.

O critério "sem requisito de quest" do browiki foi **conferido contra o script**,
não aceito de fora: em todas as 15 da tabela, a quest que o NPC de entrada exige
é iniciada pelo **próprio script** (o `setquest` daquele id não existe em mais
nenhum arquivo de `npc/`). O gate é nível + tempo de espera, e se resolve
falando com a NPC.

| # | Instância (bRO) | rAthena | Script | Nv | Missão |
|---|---|---|---|---|---|
| 1 | Vila dos Porings | Poring Village | `re/instances/PoringVillage.txt` | 30 | C |
| 2 | Batalha dos Orcs | Orc's Memory | `instances/OrcsMemory.txt` | 50 | A |
| 3 | Quarto Crescente | Half Moon In The Daylight | `re/instances/EddaHalfMoonInTheDaylight.txt` | 80 | C |
| 4 | Torneio de Magia | Geffen Magic Tournament | `custom/official/GeffenMagicTournament.txt` | 90 | A |
| 5 | Caverna do Polvo | Octopus Cave | `re/instances/OctopusCave.txt` | 90 | C |
| 6 | Memórias de Sarah | Sara's Memories | `re/instances/SaraMemory.txt` | 99 | A |
| 7 | Hospital Abandonado | Bangungot Hospital 2F | `re/instances/BangungotHospital.txt` | 100 | A |
| 8 | Palácio das Mágoas | Ghost Palace | `re/instances/GhostPalace.txt` | 120 | A |
| 9 | Sonho Sombrio | Nightmarish Jitterbug | `re/instances/NightmarishJitterbug.txt` | 120 | A |
| 10 | Aos Pés do Rei | Charleston in Distress | `re/instances/CharlestonCrisis.txt` | 130 | A |
| 11 | Maldição de Glast Heim | Old Glast Heim | `re/instances/OldGlastHeim.txt` | 130 | C |
| 12 | Torre do Demônio | Devil's Tower | `re/instances/DevilTower.txt` | 130 | B |
| 13 | Fábrica do Terror | Horror Toy Factory | `re/instances/HorrorToyFactory.txt` | 140 | A |
| 14 | Covil de Vermes | Faceworm's Nest | `re/instances/FacewormsNest.txt` | 140 | A |
| 15 | Lago de Bakonawa | Bakonawa Lake | `re/instances/BakonawaLake.txt` | 140 | B |
| 16 | Sarah vs Fenrir | Fenrir and Sarah | `re/instances/SarahAndFenrir.txt` | 145 | B |

**Os 16 têm todos os mapas no GRF deste cliente** — conferido contra o
`data.grf` na varredura do §1d.

### A única que precisa ser ligada

**O Torneio de Magia (#4) está em `npc/custom/official/`, e essa pasta não é
carregada.** O `npc/scripts_custom.conf` tem uma linha só descomentada, a nossa
(`import: npc/guerra/scripts_guerra.conf`). Os três mapas (`1@gef`, `1@gef_in`,
`1@ge_st`) já estão no `maps_athena.conf` e existem no GRF; o gate é nível 90 +
espera (quest 9316).

**Ligar não é descomentar a linha do rAthena** — a lei da §2 do `CLAUDE.md` vale
aqui: cópia nossa em `npc/guerra/` + linha no `scripts_guerra.conf`. Vale
decidir antes se o Torneio entra: ele é `custom/`, não conversão oficial, e o
cabeçalho dele não diz de onde veio.

### Fora de escopo por decisão, em 2026-08-08

- **As Missões D inteiras** — são conversão de item por moeda, não caçada.
- **As instâncias com requisito de quest**, por enquanto: Salão de Ymir
  (Ritual de Coroação), Sala Final (Investigando o Passado), Ninho de Nidhogg
  (Guardiã de Yggdrasil), Caverna de Buwaya (Segredos na Floresta), Glast Heim
  Sombria (Maldição de Glastheim), Ilha Bios (Viagem Dimensional), Templo do
  Demônio Rei (Caverna de Mors), Laboratório Werner e Base Militar (Terra
  Gloria), Missão OS (Ocupação OS), Laboratório de Wolfchev (Rumores Sérios),
  Memorial COR (Ilusión), Caverna de Mors (Ilha Bios).

### O que ficou sem resposta

**"Sussurro Sombrio"** (Missões C, chefes Espírito/Habitante/Convidado
*Imortal*) **não foi identificado** — não aparece na lista de instâncias do
browiki e os chefes parecem variante da Torre do Demônio.

**Deixou de ser bloqueio:** as placas de Missões C foram montadas sem ele, com
as quatro instâncias que se identificaram (Vila dos Porings, Caverna do Polvo,
Quarto Crescente e Maldição de Glastheim). Se o Sussurro Sombrio um dia for
identificado, entra como missão nova — uma linha no `quest_db.yml` e uma na
tabela do `OnInit`.

### Como fechar

Entrar em cada uma das 16 e confirmar que abre, que o chefe nasce e que o mapa
não derruba o cliente. **A conta de teste (grupo 99) serve aqui** — o problema
dela é trava de item (§7 do `CLAUDE.md`), não instância.

### Os nomes já estão em português (2026-08-08)

As 16 têm nome PT no `db/guerra/instance_db.yml`, e os **26 literais** dos
scripts foram trocados na mesma passada — o nome é chave, não rótulo
(`ARQUITETURA.md` §4). O menu da `teletransportadora.txt` acompanhou, com 17
rótulos.

**Três rótulos do menu ficaram em inglês de propósito**, por falta de fonte no
bRO (regra §4.3 — não inventar): `Eclage Interior`, `Endless Tower` e
`Hazy Forest`. Achar o nome PT dos três e fechar.

E o menu **deixou de estar em ordem alfabética**, porque foi traduzido no
lugar. Reordenar é seguro — cada par `"texto",Label` anda junto —, mas não foi
feito.

### A tradução das instâncias — a pré-condição foi cumprida

**Resolvido em 2026-08-09.** O `traduz_npcs.py` ganhou o `nomes_de_instancia()`,
que lê os `Name:` dos dois `instance_db.yml` e os põe em `tokens_intocaveis` —
então o `--aplicar` **recusa** traduzir nome de instância, venha de onde vier.

Era preciso porque o `.@md_name$ = "..."` casa com o `RE_ATRIB` e entra no
catálogo como se fosse fala, e o `RE_TECNICO` não cobre esse caso: ele protege
literal que está *dentro* da chamada (`warp "gef_fild10"`), e ali a chamada
recebe uma variável. Uma segunda tradução divergente quebraria o
`instance_create` — falha calada, e só em jogo.

São **4.910 linhas de `mes`** nos 16, com distribuição muito torta: Sonho
Sombrio (1.261) e Quarto Crescente (973) são 45% do total; Batalha dos Orcs tem
55 e Lago de Bakonawa 62. Por isso a tradução é **um grupo por instância** —
ver §3.

---

## 1g. A Ordem dos Exploradores — falta ver em jogo

**Construída em 2026-08-08.** O briefing que morava aqui saiu: o que ele
mandava fazer está feito, e o *porquê* de cada decisão foi para o
`HISTORICO.md` e para os cabeçalhos de
`npc/guerra/ordem_dos_exploradores.txt` e `db/guerra/quest_db.yml`.

**O que está no ar, e conferido no carregamento:** a moeda (25737) nos dois
lados, as 15 missões de caçada + 3 de espera, as três placas, o
Teleportador, a Máquina de Troca, a **Opheliac com a loja de 28 itens**, os
**dois guardas**, os dois portais e os cinco NPCs do rAthena desligados. O
map-server subiu sem um `Unknown syntax`, sem aviso de quest descartada, sem
erro nos seis `disablenpc` e sem um único aviso de barter — o que prova que
o arquivo parseou, que o `OnInit` rodou e que os 29 AegisNames das três
lojas resolveram (item desconhecido descarta a loja inteira, com aviso).

**Nada disso foi tocado por um jogador ainda.** O que falta é entrar e usar:

1. **O caminho até lá.** Ir a `alberta 116,73`, atravessar o portal, e voltar
   por `auction_02 43,17`. Conferir que o de volta não devolve para dentro de
   si mesmo (a chegada é `43,21`, fora do raio 1,1 — mas só o jogo prova).
> **O primeiro teste em jogo foi feito em 2026-08-08 e achou um bug, já
> corrigido:** pegar as missões derrubava o cliente com dezenas de caixas de
> erro de Lua. Faltava a entrada das quests na tabela do CLIENTE, e a correção
> foi o `ferramentas/monta_missoes_da_ordem.py` — ver `HISTORICO.md`. **Rodar
> o cliente de novo exige fechar e reabrir**, porque aqueles `.lub` só são
> lidos na inicialização. O resto da lista abaixo continua por fazer.

2. **Uma missão inteira, do quadro ao pagamento.** **É o único teste que
   prova a decisão central** — que `HUNTING` conta onde `OnNPCKillEvent` não
   contaria. A **Batalha dos Orcs** é a candidata agora: a porta dela é nossa
   desde 2026-08-09 (`npc/guerra/porta_dos_orcs.txt`, nível 60+, party de 1),
   então um personagem de nível alto entra.

   > **A Vila dos Porings foi destravada em 2026-08-09.** A Emily
   > (`prt_fild05 145,235`) recusa `BaseLevel > 60`, e aqui **não deu para
   > copiar o bRO** como se fez com os Orcs: lá a instância entra por
   > `izlude 46,103`, outro *mapa*. A porta é nossa de verdade — o **Batedor
   > da Ordem**, `prt_fild05 147,235`
   > (`npc/guerra/porta_da_vila_dos_porings.txt`), que abre a mesma memória
   > sem teto. A Emily continua ligada, com a cadeia de história de novato
   > dela.
3. **A trava das 6h.** Entregar duas vezes seguidas e ver a segunda ser
   recusada.
4. **A Máquina de Troca.** Juntar 10 moedas e ver a janela de troca abrir com
   o ícone certo. **Atenção:** o nome do item na janela de barter vem do
   `itemInfo.lua` do cliente, não do servidor — se sair errado, o conserto é
   no cliente (`CLAUDE.md` §4.9). A entrada [25737] já foi posta, mas
   **exige fechar e reabrir o cliente**.
5. **O Teleportador**, nos 14 destinos. Ele **já foi testado e já teve um bug
   corrigido** em 2026-08-08: o menu e a tabela de destinos estavam em ordens
   diferentes e os catorze levavam ao lugar errado, sem erro nenhum. Depois do
   conserto o pareamento foi conferido lendo o arquivo gerado, destino a
   destino, mas **só duas opções foram vistas em jogo**. Falta percorrer as
   outras doze — e mapa que derruba cliente é justamente o que não se vê de
   fora.
6. **A loja da Opheliac.** Falar com ela e ver a janela de troca abrir com os
   28 itens. **Conferir nome e ícone linha a linha** — é aqui que a falta de
   uma entrada de cliente apareceria, e nove dos itens ganharam a entrada
   nesta sessão. Os dois itens criados por nós (Saltos da Rainha Scaraba
   15368, Memorável Anel Rústico 490174) merecem um olhar extra: equipar e
   ver se o bônus próprio pega.
7. **Os dois guardas e a fala da Opheliac**, só para ver a acentuação
   desenhada — é o teste barato que pega erro de cp1252.

**A conta de teste (grupo 99) NÃO serve para o passo 4.** As duas moedas são
`NoDrop`/`NoSell`/`NoTrade`, e o grupo 99 ignora as sete travas — ver
`CLAUDE.md` §4.7.

### As missões que continuam fora — e o que falta para cada uma

**São 15 missões desde 2026-08-09** (8 do grupo A, 3 do B, 4 do C). O Sonho
Sombrio entrou: o "Réquiem de Marfim" é o **`Awakened Ferre` (3073)**, o chefe
final, e estava lá o tempo todo — a varredura anterior o perdeu porque
procurava um padrão de spawn só. Ver `HISTORICO.md`.

Duas continuam **comentadas** em `db/guerra/quest_db.yml`, e as duas por falta
de alvo, não por escopo:

- **Torneio de Magia.** O alvo do bRO é *"1 Muliphen"*, e **`Muliphen` não
  existe no nosso `mob_db` com nome nenhum** — não é questão de achar o Id, o
  monstro não está no vendor. Os únicos mobs do arquivo são Alphonse (2565),
  Alphonse Jr (2566) e os capangas de Geffen; o Torneio é duelo de NPC. E a
  instância nem está carregada: mora em `npc/custom/official/`. **Para
  destravar seria preciso criar o mob**, o que é outra natureza de trabalho.

- **Sussurro Sombrio.** Esta é nova, e está mais perto do que parecia. A
  coordenada que o cliente do bRO dá (`dali02 121,63`) é a
  **`Scientist Doyeon#a2`**, ou seja a **Sky Fortress Invasion** — que já está
  carregada (`npc/re/scripts_athena.conf:101`) e pede só **nível 145**, sem
  teto e sem quest. Serviria.

  **O que falta é o alvo.** O bRO diz *"elimine os Demônios de cada tipo"*, e a
  instância tem **onze** monstros `Immortal_` (3474 a 3483) mais o
  Stefan.J.E.Wolf. Escolher três seria inventar, contra a regra §4.3.
  **Basta a página do browiki dela** — com os três nomes, é uma entrada no
  `quest_db.yml`, uma linha em cada tabela do `OnInit` e uma no
  `monta_missoes_da_ordem.py`.

  Nota: isto corrige o §1f, que listava o Sussurro Sombrio como *"não
  identificado"*.

### Decisões que continuam com o dono

1. **Os valores do bRO ficaram como estão** (5 a 25 moedas, 50k a 1M de EXP,
   troca 10:1), por decisão de 2026-08-08 — entra igual ao bRO e se ajusta
   depois de ver em jogo. Duas coisas a olhar quando isso for revisto: o
   `getexp` **não** passa pela nossa taxa 10x (`CLAUDE.md` §5), então a EXP
   das missões é relativamente menor aqui do que lá; e a taxa 10:1 faz uma
   missão média (7 moedas) valer sete décimos de uma Moeda Nova.
2. **A Ordem não tem loja de serviço.** O bRO tem Slot, Encantamento,
   Fortalecimento e Enriquecimento na mesma página. Nada disso foi levantado
   — se entrar, é trabalho separado. A **loja de itens** da Opheliac entrou
   em 2026-08-08; o que continua fora dela é abaixo.

### Os quatro itens da loja da Opheliac que ficaram de fora

A lista do browiki tem 32 itens e a loja tem 28. Os quatro que faltam não
foram esquecidos:

- **Combinador Heróico (100283), Combinador do Herói (100284) e Combinador de
  Tatuagens (100285).** Os três são pergaminho de **encantamento** — a
  descrição do bRO diz *"Abre a janela de Combinação"* —, e encantamento foi
  o que o pedido de 2026-08-08 excluiu. Mesmo que não fosse: janela de
  encantamento é sistema de UI do cliente, com metade da configuração do lado
  de lá (`CLAUDE.md` §4.9), e nenhuma delas está montada. Vendidos assim, não
  fariam nada.
- **Chapéus Sortidos (103189).** Caixa de chapéu aleatório, e não existe no
  nosso `item_db`. Não é só criar a entrada: precisa de um grupo em
  `item_group_db` com os sete chapéus dentro, e cada um deles precisa existir
  e ter arte. É um trabalho separado, e o único dos quatro que vale a pena
  fazer um dia.

**A transformação de visuais e o encantamento do Robozinho Sabe-Tudo**, que a
Opheliac também faz no bRO, ficaram de fora pela mesma razão — são janela do
cliente, não NPC.

---

## 1h. Resistência a humano — o que sobrou depois do teto

Feito e no ar em 2026-08-10, **falta a prova em tela das duas**:

1. **A Carta Caídos não dá mais resistência a humano.** O conjunto com a Carta
   Guerreiro Orc perdeu o `bonus2 bSubRace,RC_Player_Human,15`; o
   `RC_DemiHuman,15` ficou (vale contra monstro, não vale em PvP). Está em
   `db/guerra/item_combos.yml`, sobrescrevendo o conjunto do `db/re/`.
2. **Teto na redução de carta.** `reducao_dano_teto: 990` (99%) em
   `conf/guerra/battle_guerra.txt` desde 2026-08-14 — por enquanto, sem
   classe 4 no servidor; era `999` (99,9%) antes. Nada é imune.

### A sonda de cada uma

**Da Carta Caídos** — binária, e não depende de calcular dano nenhum: mesmo
Sura, mesmo agressor, mesmo golpe, **com e sem a carta encaixada no Cocar**. Os
dois números têm de ser **iguais**. Se com a carta doer menos, a sobrescrita do
conjunto não pegou e o `db/re/` ainda está valendo. Recarrega com
`@reloaditemdb`.

**Do teto** — o Sura completo agora soma 95%, então já não serve para testar o
teto. Para provar o piso é preciso **passar de 100 de propósito** (a Capa e o
Anel de volta, ou `@item` de uma peça de resistência) e conferir que o dano é
**pequeno mas nunca zero**. Se aparecer zero, o piso não está sendo aplicado.

### O que continua em aberto

- **Levantar os itens à venda com `bAtkRate` alto por refino.** A Lâmina Sagrada
  (`Copy_Gram`, 500009) dá 160 em +16. Não fura mais resistência, mas continua
  sendo ATQ enorme, e vale saber quantos outros existem.
- **A descrição na tela mente em dois lugares**, e nenhum dos dois tem conserto
  pelo servidor — quem escreve é o `itemInfo` do cliente:
  - a **Carta Caídos** continua anunciando "+15% Humano e Humanoide"
  - o **Cocar do Orc Herói** continua anunciando o conjunto com os 15

  Corrigir é trabalho de cliente (`itemInfo`, via `ferramentas/instala_item.py`),
  e exige fechar e reabrir o cliente. Decidir se vale.

  > A **Capa do Comandante** (20925) era o terceiro e **saiu em 2026-08-10**:
  > ali o conserto cabia no servidor, e foi feito — override em
  > `db/guerra/item_db.yml` levando a resistência a 5% para Humano **e** Doram,
  > como a tela sempre prometeu. Ver `HISTORICO.md`. **Falta a prova em tela**,
  > junto com as duas sondas acima: mesmo agressor, mesmo golpe, com e sem a
  > capa, e a diferença tem de ser de **5** pontos de resistência, não 3. O
  > tooltip não serve de prova — ele já dizia 5% quando o servidor dava 3.
  >
  > Os **três conjuntos dela com as botas do Herói** (22035, 22036, 22037)
  > tinham a mesma divergência pela metade — o valor batia, faltava o Doram — e
  > foram junto, em `db/guerra/item_combos.yml`. **Não precisam de prova em
  > tela:** as três botas não estão à venda em loja nossa nenhuma, então
  > ninguém alcança esses conjuntos hoje. Ficam certos para o dia em que
  > entrarem no mercado.
- **Calibrar resistência a elemento sabendo do teto.** Ele vale para a redução
  de carta inteira, não só para a de raça — combinação de elemento que chegasse
  a 100% agora deixa passar 0,1%. Ver `REDUCAO-DE-DANO.md` §1b.

**Ao atualizar o `rathena/`:** conferir se os **dois** enxertos do `battle.cpp`
sobreviveram (o `reducao_alcanca_percentatk` e o `reducao_piso`), e se a lista de
parcelas da linha 5535 ganhou membro novo. Parcela nova que ninguém puser no
bloco de redução repete o bug de 2026-08-09, calada.

## 1i. A redução geral de 80% — falta a medição em tela

No ar em 2026-08-10: dano final × 0,20 na guerra (`gvg_*_attack_damage_rate: 20`,
opções do rAthena) e nos mapas `pvp` (`pvp_dano_*: 20`, nossas, via
`src/custom/reducao_geral.hpp`), mais `reducao_dano_isenta_habilidade: 0` — nenhuma
habilidade escapa. Ver `HISTORICO.md` e `REDUCAO-DE-DANO.md` §1c.

**O número começou em 70% e subiu para 80% no mesmo dia**, por decisão do dono
("70 era como o bRO estava, e me parece alto ainda"). Daqui em diante **o servidor
não segue o bRO neste número** — anotado porque "voltar à referência" viraria uma
mudança sem que ninguém percebesse que é mudança.

**Compilou, subiu limpo e os onze nomes de opção foram provados aceitos** — a sonda
do nome falso está descrita no `HISTORICO.md`. O que falta é o efeito na tela.

### A sonda do valor

**É barata e é binária, e não exige calcular dano nenhum:** mesmo personagem,
mesmo golpe, mesmo alvo, **dentro e fora da arena**. Bater num alvo em Prontera e
no mesmo alvo em `pvp_n_1-5` tem de dar uma razão de **5x**.

Três coisas que enganam nessa medição:

1. **Não comparar habilidade com ataque normal.** São multiplicadores separados
   (`arma`/`magia`/`misc` contra `curta`/`longa`), e hoje estão todos em 20 — mas
   se um dia divergirem, medir um e concluir pelo outro erra.
2. **A conta de teste (grupo 99) serve aqui**, ao contrário do resto — a redução
   não é trava de item. Mas o alvo tem de ser **jogador ou monstro comum**, não
   Emperium: alvo de tipo planta curto-circuita em 1 de dano
   (`battle_calc_attack_plant`) e a razão sai 1x, o que pareceria falha.
3. **A resistência de carta multiplica por cima disto** (`REDUCAO-DE-DANO.md`
   §1c). Alvo com resistência a humano na arena embaralha a leitura — medir com
   alvo **sem equipamento de resistência**, ou aceitar que não vai dar 5x exato.

E **o piso de 1 de dano** passa a aparecer: com 80% de corte, golpe fraco encosta
no `i64max(damage, 1)`. Ver "1" na tela num golpe de raspão é o piso agindo, não
falha.

### A sonda da isenção — é a que ninguém vai pensar em fazer

A parte de "TODOS os danos" não se prova batendo com qualquer habilidade: as duas
que mudaram de comportamento são **`NJ_ZENYNAGE`** (Chuva de Moedas, Ninja) e
**`GN_FIRE_EXPANSION_ACID`** (Genético). Antes desta rodada as duas passavam
inteiras na guerra, por `IgnoreGvgReduction` do rAthena.

**O teste:** Chuva de Moedas na arena e em campo aberto. Tem de dar a **mesma
razão de 5x** que qualquer outra habilidade. Se a Chuva sair 5x mais forte que as
vizinhas, o `reducao_dano_isenta_habilidade` não pegou.

**E é o único teste que pega a morte do enxerto mais frágil do projeto:** o do
`battle_calc_gvg_damage` **substitui** uma linha do rAthena em vez de acrescentar
uma. Um merge do vendor que traga a linha original de volta compila, sobe e não
avisa — só a Chuva de Moedas denuncia.

### O que a medição da guerra tem de próprio

Na guerra o antes **não era 100%**: o rAthena já entregava 60 para habilidade e
80 para ataque normal. Então a razão esperada num castelo é **3x** para
habilidade e **4x** para ataque normal, e não 5x. Quem medir esperando 5x na
guerra vai concluir que a mudança não pegou.

### Três decisões que ficaram com o dono

1. **A Batalha Campal continua nos números do rAthena** (`bg_*` em 60 e 80). O
   pedido falava de guerra e de PvP; campal não é nem um nem outro. Se a ideia é
   "todo combate entre jogadores corta 80%", faltam as cinco linhas de conf **e**
   um sexto enxerto no `battle_calc_bg_damage`, para a isenção de habilidade cair
   lá também — a campal tem a irmã dela (`INF2_IGNOREBGREDUCTION`) de pé. Sem o
   enxerto, a Chuva de Moedas fica dominante na campal.
2. **As outras 83 arenas entraram junto**, mais o `pvp_2vs2` e os três
   `turbo_e_*`. É consequência de ligar pelo mapflag, que é o jeito certo de
   ligar; se algum dia se quiser arena com dano cheio, o caminho é outro mapflag
   ou uma lista de exceção no `reducao_geral.hpp`, e nenhum dos dois foi feito.
3. **O que não é ataque continua fora**, e isto não é ajuste de número: veneno,
   sangramento, queimadura, `bHPVanishRate` e dano de script saem por
   `status_fix_damage`, fora do cálculo de batalha, e nenhuma das cinco chamadas
   os alcança. Com 80% de corte no resto, **o dano de status passa a pesar cinco
   vezes mais em termos relativos** do que pesava antes desta rodada.

   > **A lista fechada foi levantada em 2026-08-10** — `REDUCAO-DE-DANO.md` §1d,
   > com fórmula, intervalo, se mata e quem aplica. **São 13 danos contínuos e 4
   > avulsos**, e a conclusão é que **serve pouco como alavanca**: as três
   > parcelas mais fortes (Veneno, Veneno Mortal, Bite Scar) **param em 25% de HP
   > e não matam**, e o ganho é enviesado por classe — Guilhotina Cruzada em
   > primeiro, depois Cavaleiro Rúnico/Ranger e Ladrão. Nenhum dos números é
   > configurável: são literais no `status.cpp`, e mexer é `src/custom/` mais
   > recompilar. **Nada foi mexido**; a seção existe para a decisão ser tomada
   > com os números na mão.

---

## 1j. A Cotovelada Ascendente escapa da redução de 80% — e é bug

Achado em 2026-08-10, ao levantar o inventário da §1d. **Não foi corrigido**, e
está separado do §1i porque não é decisão de balanceamento: é furo.

**`SR_CRESCENTELBOW` (Cotovelada Ascendente, Sura)** entrega o dano por
`battle_fix_damage` (`battle.cpp:5247`), que chama `battle_damage` direto e
**não passa pelo `battle_calc_damage`** — onde moram três das nossas quatro
chamadas. Então ela sai sem os 80% na arena e sem os 80% na guerra.

**Metade dela é agravante e metade é atenuante:**

```
rdamage = battle_calc_base_damage(...) * ratio / 100      <- nasce aqui, NUNCA reduzido
        + wd->damage * (10 + val1 * 20 / 10) / 10          <- vem do dano ja reduzido
```

A segunda parcela é proporcional a um dano que já levou o corte; a **primeira
não**, e o `ratio` dela vai a **5000%** (o teto do próprio rAthena, `HP do alvo /
100 × nível da habilidade × nível base / 125`).

**As vizinhas de seção estão certas e não devem ser "corrigidas" junto:**
Instinto de Defesa (`ST_REJECTSWORD`) devolve 50% de um dano já reduzido;
Reflect Damage, Devoção e Water Screen **redirecionam** o número já reduzido para
outro alvo. Só a Cotovelada cria valor novo.

**O conserto provável** é uma quinta chamada de `reducao_pvp` sobre o `rdamage`
antes do `battle_fix_damage` da linha 5247, mais o equivalente para a guerra —
mas isso precisa ser pensado com a §4d na mão, porque o bloco inteiro é
contra-ataque e a conta de "de quem é este dano" não é óbvia. **Não fazer no
susto.**

Enquanto não for feito: Sura com Cotovelada é o furo conhecido da arena, e é a
primeira explicação a testar quando alguém disser que um Sura mata rápido demais.

---

## 1k. Duas peças foram para a vitrine que o pedido não pediu

Da rodada de 2026-08-12. **Não é bug e não trava nada** — as duas estão à venda,
equipam e desenham. É uma decisão de gosto que ficou com o dono do projeto,
registrada aqui para não morrer no comentário da loja.

O pedido agrupou os itens por slot, e em quatro deles o grupo não batia com o
`Locations:` do `item_db`. Em **dois** o nosso vendor é que estava errado (o bRO
concordava com o pedido) e a correção foi um override — Cachecol Glorioso e
Coleira do Vassalo foram para o Camareiro, e não há nada em aberto neles.

Nos **outros dois**, `item_db` e bRO concordam entre si e é o pedido que destoa:

| item | pedido em | `item_db` e bRO dizem | foi para |
|---|---|---|---|
| Gata Branca (31452) | visual cabeça baixo | `Costume_Head_Mid` | **Adereceiro** (meio) |
| Manto do Herói (420112) | cabeça meio | `Head_Low` | **Retoqueiro** (baixo) |

Foram para a loja do `Locations:` porque na outra elas não equipariam no slot da
placa — `CLAUDE.md` §4.14, o mesmo caminho da Máscara de Minorous em 2026-08-09.
O Manto do Herói ainda é **equipamento** e não visual (DEF 2, peso 10, nível
100), o que o tira de vez das lojas de 1 zeny da fileira de visual.

**Se o dono quiser as peças nas vitrines do pedido**, o que muda de lugar é o
`Locations:` num override em `db/guerra/item_db.yml` — com o `false` explícito
no slot velho, porque `Locations` é OR e não atribuição —, e só depois a linha
da loja. Mexer só na linha da loja põe a peça numa vitrine em que ela não
equipa, que é o defeito que a regra existe para evitar.

---

## 1l. O Túmulo do Monarca — falta ver no jogo

Feito em 2026-08-12 (`HISTORICO.md`, "O Túmulo do Monarca abre todo dia").
**Nada disto subiu.** Tudo conferido em disco; o que só a tela decide está
embaixo.

### Os comandos, nesta ordem

```
@reloadinstancedb   # o Id 46 vira "Túmulo do Monarca" (existe, não precisa reiniciar)
@reloadscript       # os NPCs nossos e a tradução do miolo
```

O `@reloadinstancedb` **antes** do `@reloadscript`: o nome da instância é chave,
e o `instance_create` resolve por string contra o que estiver carregado.

Não há mais `@reloadquestdb` a dar: a instância deixou de usar quest, e o
override da 12379 saiu do `db/guerra/quest_db.yml`.

### O que só a tela decide

1. **Os três NPCs aparecem, e os três do rAthena sumiram.** Mariaju em
   `gef_tower 56,170`, Colecionadora em `57,167`. A porteira velha ficava em
   `57,170` — uma célula ao lado da nossa —, então **duas mulheres de avental
   lado a lado quer dizer que o `disablenpc` não pegou**.

2. **A prova da armadilha, e é a mais importante:** entrar na instância e olhar
   `1@md_gef 110,129`. Tem de haver **uma** Mariaju, não duas. Duas quer dizer
   que o `disablenpc instance_npcname("Marry Jay#0_1")` do `OnInstanceInit` não
   rodou — e aí o seletor velho volta a recusar quem tem menos de nível 130,
   que é exatamente o que este trabalho existiu para tirar. Ver `CLAUDE.md` §5.

3. **Entrar com personagem abaixo de 130**, que era o ponto do "sem trava":
   tem de passar pela porta **e** conseguir escolher a dificuldade.

4. **Entrar duas vezes seguidas com o mesmo personagem** — é o que a
   remoção da espera comprou, e o teste é imediato: terminar (ou deixar
   fechar) a memória e abrir outra na hora, sem recusa. Se a Mariaju disser
   que já há uma tumba aberta, é o limite do sistema de instância, não a
   espera: a memória anterior ainda está de pé.

5. **A Colecionadora encanta.** Com 10 Pedra Bruta e 100.000z, num acessório
   equipado. É o motivo de a instância ter sido pedida, então é o teste que
   mais importa. Ela se chama **Colecionadora** e fala português; se aparecer
   "Amateur Collector", o `disablenpc` do `OnInit` dela não pegou e há duas
   NPCs empilhadas em `gef_tower 57,167`.

5b. **Um acessório ESPECIAL encanta**, e não só um comum — é o que mudou o
   desenho da NPC. Um anel zodiacal serve (Anel de Câncer, de Touro, de
   Virgem…), ou o Anel de Iansã, ou as Luvas Imperiais. Se recusar com "Eu não
   consigo encantar este…", o `.aceitos` do `OnInit` não carregou.

5c. **O Anel do Monarca ainda encanta DOIS slots**, um de cada vez, com escolha
   de categoria — é o único item com regra própria, e a troca do `switch` por
   `inarray` passou perto dele. Reset dele é 80%; dos outros, 20%.

5d. **Falhar um reset NÃO pode mais comer o acessório** — é a única mudança de
   regra da NPC, e a que mais dói se estiver errada. Num acessório comum a
   falha vem em 4 de 5 tentativas, então o teste é barato: resetar até falhar e
   conferir que a peça **volta para a bolsa com o encanto intacto**. O que se
   perde é só o custo. Conferir também que o aviso vermelho antes de confirmar
   já não promete destruição.

6. **O cadáver do Estranho** (`1@md_gef 183,222`) larga Pedra Bruta, e **os
   baús** largam também depois de 100 mortes. Os baús são o teste do
   `strnpcinfo(2)`: os quatro `fd_box1`..`4` ficaram sem traduzir de propósito,
   e se algum tiver escapado o baú aparece e **não larga nada**.

### Oito acessórios do bRO ficaram de fora, e não por escolha

A lista de "Acessórios Especiais" da bROWiki tem 101 nomes. **93 entraram**
(mais o Anel Imperial em duas versões, dando 94 IDs). Estes oito **não existem
no `item_db` deste rAthena** — não é falta de tradução, é ausência do vendor:

| item do bRO | procurado por |
|---|---|
| Anel de Carnium | `carnium` — só existe o minério 6223 |
| Brincos de Carnium | idem |
| Colar de Juperos | `juperos` — nada no `item_db` inteiro |
| Luvas de H. Motto | `motto` — nada |
| Luvas de Thor | `thor` — só katar e cajado sem relação |
| Anel de Capricórnio | `capricorn` — os outros onze zodiacais existem |
| Amuleto Caolho | `oneeye`, `cyclop`, `charm` — nada que sirva |
| Broche do Reino | `kingdom`, `brooch` — nada que sirva |

**Como entrar com eles, se o dono quiser:** cada um é uma entrada nova em
`db/guerra/item_db.yml` (nome PT, `Locations: Accessory`, bônus) mais arte, mais
uma linha no `.aceitos` do `OnInit` da Colecionadora. É o fluxo normal de item
novo — `ARQUITETURA.md` §4, "Um item novo vive em até 6 lugares". Sem isso, o
jogador que vier do bRO procurando encantar um Colar de Juperos não vai achar
o item no servidor, quanto mais o encanto.

### Uma suposição para conferir: o "Anel da Colheita"

Virou o **490272**, que o nosso vendor chama de "Harvest Festival". É o único
acessório de colheita do `item_db`, mas **o nome não bate** — é o único dos 94
IDs que não foi provado, os outros 93 saíram de nome exato ou de `AegisName`
conferido um a um.

Se estiver errado, o estrago é pequeno e do tipo certo: um acessório a mais
aceito para encanto. A conferência é olhar o 490272 em jogo e ver se é o anel
que o bRO chama de Anel da Colheita. Se não for, sai uma linha do `.aceitos`.

### O que ficou de fora, de propósito

- **O Túmulo não entrou no Teleportador da Ordem** (`auction_02 37,39`), que
  hoje leva às catorze portas. Seria uma linha em cada array — mas a §4.11 do
  `CLAUDE.md` existe porque mexer naqueles arrays já errou os catorze destinos
  de uma vez. Se for entrar, entra pelo laço que monta o menu a partir do
  array, nunca pela string do menu.
- **O Homem Suspeito do bRO** (`gef_tower 36,177`), a segunda NPC de encanto.
  O NPC do rAthena já faz os dois papéis com as mesmas tabelas; separar seria
  duas NPCs idênticas a nove células uma da outra.
- **A lista de "Acessórios Comuns" da bROWiki não foi cruzada com a nossa.** O
  print que chegou era o dos Especiais; a metade dos Comuns ficou cortada acima.
  Os 122 do rAthena estão sendo tomados como equivalentes a ela, e é bem
  possível que sejam — mas não foi provado. Um print daquela metade fecha.
- **A dificuldade "Nv 200 +" não pede mais nível 200**, porque "sem trava" foi
  a decisão. Se na prática isso virar problema (grupo de nível baixo abrindo a
  fila difícil e travando a corrida), a volta é uma linha no `case 3` do
  seletor em `npc/guerra/tumulo_do_monarca.txt`.

---

## 1m. O Cassino de Comodo — falta ver no jogo (escrito em 2026-08-12)

`npc/guerra/cassino_de_comodo.txt`, ligado no `scripts_guerra.conf`. Dezesseis
NPCs em `cmd_in02`: três recepcionistas, quatro garçonetes e sete mesas de
blackjack que cobram e pagam em Moeda Nova (30998). O histórico da rodada está
no `HISTORICO.md`.

**Nada disto foi visto em jogo ainda — o servidor não foi recarregado.** O
primeiro passo é `@reloadscript` e ler o log procurando por `Unknown syntax`
(§5: uma linha ruim mata o arquivo inteiro, e a mensagem fica soterrada sob
avisos inofensivos dos mercados).

O que conferir, em ordem de risco:

- **A mão inteira de blackjack, das duas mesas.** É o único script do projeto
  com laço, subrotina e baralho — e o que mais tem como quebrar em silêncio.
  Jogar até ver: um 21 natural, um estouro do jogador, um estouro do crupiê e
  um empate. O texto das cartas ("A de Copas, 7 de Paus") sai do `S_Mao`; carta
  repetida na mesma mão quer dizer que o sorteio de naipe furou.
- **O `rand(1)` já mordeu uma vez** (§5). Se a mão morrer no meio com o diálogo
  aberto e a aposta cobrada, é isso — procurar `range is too small` no log.
- **Se o vies está agindo.** Não se prova numa sessão: 5% e 10% só aparecem em
  algumas centenas de mãos. O que dá para conferir barato é o extremo — jogar
  vinte mãos em cada andar e ver se a de cima *parece* pior. Divergência séria
  entre os dois andares é o sinal de que está funcionando; igualdade é o sinal
  de que o argumento do `callfunc` não chegou.
- **Os sete crupiês soltando `/$` de 3 em 3s e as quatro garçonetes soltando
  `/bj2` de 4 em 4s.** O `ET_CHUPCHUP` foi deduzido da ordem do enum, não visto
  em tela — se sair o emote errado é trocar um nome no `OnTimer4000`.
- **O drink.** Aceitar deve virar Deviruchi ou Poring por 20 minutos, e beber de
  novo deve trocar o disfarce (a trava é do próprio `transform`).
- **O `Shalone#cmd` sumiu de 178,92** e a mesa nasceu no lugar dele, sozinha.
  Dois NPCs empilhados ali querem dizer que o `disablenpc` não pegou — e nesse
  caso há um `debugmes` no log dizendo isso.
- **As três recepcionistas**, uma por porta: 211,100 (leste), 174,131
  (principal) e 144,100 (oeste). As de 211,100 e 144,100 ficam três células ao
  norte da chegada da sua porta, no fundo de um nicho; a de 174,131 fica num
  bolsão fechado a leste por parede, e **quem chega pelo warp de 178,132 está
  do outro lado dessa parede**. Vale olhar se ela é vista de fato.
- **A animação de vitória** — `EF_THROW_MULTIPLE_COIN` (982) na vitória comum e
  `EF_LEVEL99_4` (362) no 21 natural. Os dois números são palpite informado, não
  foram vistos em tela: se algum não desenhar nada neste cliente, sai uma linha
  de erro no log e a mão segue normal. Ver o item logo abaixo.

### A animação que o pedido queria, e por que ela não entrou

O pedido apontou o efeito de sucesso da janela de encantamento
(`data\texture\effect\ui_enchant\ui_enchant_success\ui_success_y.tga`). O que
se apurou, e vale para qualquer efeito futuro:

- **Ele é alcançável em princípio.** Há um `ui_enchant_success.str` na mesma
  pasta, e o caminho dele está na tabela de efeitos do exe, encostado em
  entradas de efeito de mundo comuns. `.str` é o formato que o `specialeffect`
  desenha.
- **O número dele não sai offline.** A tabela é preenchida por uma corrida de
  517 instruções de 30 bytes no `.text`, cada uma um `push offset "<caminho>"`
  seguido de `mov [ebp-4], N`. O `N` é consecutivo (1100 para o nosso), mas é o
  contador de desmontagem de exceção do compilador, **não** o número do efeito:
  cruzando os 517 nomes da corrida com os `EF_` do rAthena naquele mesmo
  número, batem **zero**.
- **Como achar, em uma rodada:** `@effect <n>` in-game. Achou o clarão dourado,
  é trocar os dois números no topo da `F_CassinoBlackjack`.
- **E há um teto:** o servidor não manda efeito acima de **1126**. O
  `buildin_specialeffect` (`script.cpp:15605`) e o `@effect`
  (`atcommand.cpp:6027`) recusam `>= EF_MAX`, e o `EF_MAX` do nosso rAthena é
  1127 — enquanto o cliente tem ~1460 efeitos `.str`. Se o do encantamento
  estiver acima do teto, alcançá-lo custa levantar o `EF_MAX` em
  `src/map/script.hpp` e recompilar, o que é enxerto em arquivo do rAthena e
  precisa ser decidido.

### O que ficou de fora, e foi decisão

- **Treze falas curtas dos cinco NPCs de missão continuam em inglês** — `Wha...?`,
  `Hmm...`, `Excuse me.`, `Fine, fine.` e irmãs. Não é descuido: tradução vale
  por **texto** e não por ocorrência, e essas treze são compartilhadas com o
  resto das quatro cadeias de missão. Traduzi-las poria português no meio de
  18 mil falas em inglês. A lista fecha em `Man#megin` com `Wha...?` na segunda
  linha dele, que é a mais visível das treze.

---

## 1n. Quatro pedidos de 2026-08-12 — falta ver no jogo

### O CTRL+1 está gravado no exe — falta apertar a tecla

`ferramentas/ordena_bandeiras_ctrl.py` **foi aplicado em 2026-08-12 23:51**,
com o cliente fechado (o exe fica travado enquanto ele roda). Backup em
`GuerraDoEmperium.exe.BACKUP-bandeiras-20260812-2351`; reler a tabela do disco
devolve as nove entradas novas.

**Isso não prova nada.** Patch de exe "aplicado e confirmado" não é patch com
efeito, e script que confere o próprio trabalho não prova nada (`CLAUDE.md`
§5) — o `ajusta_tamanho_fonte.py` respondia *"8 ja desviadas"* e era inócuo. O
que falta é **abrir o jogo e apertar CTRL+1**. A ordem esperada, das nove
teclas:

| tecla | bandeira | | tecla | bandeira |
|---|---|---|---|---|
| CTRL+1 | **Brasil** | | CTRL+6 | Coreia |
| CTRL+2 | Indonésia | | CTRL+7 | Índia |
| CTRL+3 | Filipinas | | CTRL+8 | Bandeira 8 |
| CTRL+4 | Malásia | | CTRL+9 | Bandeira 9 |
| CTRL+5 | Cingapura | | | |

Se CTRL+1 sair certo e as outras não, o patch pegou e o que falhou é outra
coisa; se **nenhuma** mudar, o handler encontrado não é o que a tecla usa — e
aí vale a lição do `ajusta_tamanho_fonte.py`: pôr uma marca que não dependa do
efeito procurado (apontar um caso para uma emoção óbvia, um dado ou um coração)
antes de gastar rodada calibrando.

**E fica uma pergunta em aberto que não foi atrás:** o `data\clientinfo.xml`
diz `<servicetype>brazil</servicetype>` e o jogo se comporta como `korea`. O
patch é imune a isso de propósito, mas o servicetype gateia mais coisa no
cliente do que bandeira. Se algum dia aparecer outro recurso "que existe e não
liga", é o primeiro lugar para olhar — o `clientinfo.xml` do GRF vem com DES e
não se leu.

### A Máquina — duas linhas novas e uma arte trocada

`@reloadbarterdb` (**não** `@reloadscript`) e o jogo **fechado e reaberto**,
porque a arte e o nome vêm do `itemInfo.lua`. O que conferir na janela de troca
das duas Máquinas (prontera 167,199 e comodo 214,185):

- **Amuleto de Ziegfried (5 Moedas) e Goma de Mascar (5 Moedas)** aparecem no
  fim do grupo de consumíveis, com nome em português e ícone — o nome sai do
  cliente, não do servidor (§4.9).
- **Os dois permanentes continuam nos dois últimos lugares.** Eles desceram de
  `Index` 18/19 para 20/21; se aparecerem fora de ordem, foi a renumeração.
- **O Amuleto de verdade funciona:** morrer com um na bolsa e levantar no
  lugar, com HP e SP cheios. Quem o consome é o `pc_dead` no C++, então isto
  não se testa lendo script nenhum. **Na conta de teste o resultado não vale
  para restrição de item** (§4.7), mas para este efeito vale.
- **A Cx. Poção de Guyak (30996) agora tem a cara da Poção**, e não mais a da
  caixa genérica. Se vier caixa de erro no lugar do ícone, o `resourceName`
  copiado não resolveu — `estado_item.py --id 12710` dizia "4 de 4 ok".

### O Guia de Prontera — dois bugs consertados, falta o segundo teste

`npc/guerra/guia_de_prontera.txt`, ligado no `scripts_guerra.conf`. Cinco NPCs,
três categorias, 26 lugares e 30 marcas de mini-mapa.

**O primeiro teste em jogo derrubou dois defeitos, e os dois já estão
consertados** (o porquê de cada um está no `HISTORICO.md` e a regra geral subiu
para o `CLAUDE.md` §5):

1. `disablenpc "Guide#01prontera"` errava o nome — o nome único é o de **depois
   do `::`**, `GuideProntera`. Um Guia em inglês ficava de pé empilhado no
   nosso, na célula da praça.
2. `if (.@i == 0 || .dono[.@i - 1] != .@g)` estourava em `.dono[-1]`, porque o
   `||` do script do rAthena **não faz curto-circuito**. O `OnInit` morria ali
   e a janela de menu abria em branco.

**Falta rodar `@reloadscript` de novo e conferir**, começando por procurar
`Unknown syntax`, `index out of range` e `non-existing NPC` no log — o arquivo
usa construções que nenhum outro NPC nosso usa (`explode`, `atoi`,
`deletearray`, `select` de string montada em laço), então é o de maior risco da
leva.

Em ordem de risco:

- **Se o menu de cima abre com cinco linhas** — as três categorias, "Limpar as
  marcas" e "Sair". Caixa em branco quer dizer `OnInit` morto de novo, e a
  causa vai estar no log, longe da caixa.
- **Se os cinco Guides do rAthena sumiram.** Se sobrar um em inglês empilhado
  no nosso, é nome errado outra vez — são `GuideProntera` mais
  `Guide#02prontera` a `Guide#05prontera`.
- **Se cada linha do menu leva ao lugar que promete.** É o risco que a regra
  §4.11 existe para cobrir, e o `debugmes` do `OnInit` só pega desalinhamento
  de tamanho, não de conteúdo. Os três de "Serviços Principais" são os que
  ninguém mais conferiu: Centro da Ordem 165,168, Arena 145,179, Máquina
  167,199.
- **Se as trinta marcas cabem.** Trinta é o que o Guia do rAthena já usava,
  mas ele nunca marcou trinta *de uma vez* numa sessão. Abrir tudo, categoria
  por categoria, e ver se as últimas ainda pintam — e se "Limpar as marcas"
  apaga todas.
- **Se os links de navegação clicam.** O `F_Navi` só devolve link com
  `PACKETVER >= 20111010`; o nosso é 20211103, então deveria. Os dois `.nav$`
  (a segunda Biblioteca e o Criador de Pecopeco de Cruzados) são link **sem**
  marca, de propósito.
- **Se algum `mes` colou na linha anterior.** Nenhum começa com espaço, mas as
  notas são longas e quebram sozinhas pela largura da caixa (§5).

**Uma escolha de rótulo ficou por minha conta e pode ser trocada numa linha:**
o pedido dizia *"Stuffs (Máquina)"* e o menu diz **"Máquina"**, que é o nome que
o jogador lê sobre a cabeça da NPC. Se a intenção era o rótulo "Stuffs", é
trocar a terceira entrada do `.nome$` no `OnInit`.

---

## 1o. Os guardiões que crescem com a defesa — falta ver no jogo (2026-08-13)

**Está compilado, linkado e no ar.** O map-server foi reconstruído e os quatro
servidores subiram; o log da subida já confirma o que dá para confirmar de fora
do jogo:

```
avisos de mob_spawn_guardian: 152    mapas: 19    todos com 8: True
kriemhild presente? False            Unknown syntax: 0
```

Ou seja: os 152 guardiões nasceram, oito em cada um dos dezenove castelos, o
Kriemhild ficou intocado, o arquivo de NPC foi lido inteiro e as quatro colunas
de posição batem (nenhum `debugmes` da conferência da regra §4.11).

**O que isso NÃO prova:** que a escala pegou, que o sprite do Zelador desenha, e
quanto dano um golpe tira. É o que falta, e só se vê em jogo.

**O que entrou:**

| Peça | Onde |
|---|---|
| A escala em si | `rathena/src/custom/guardiao_do_castelo.hpp` |
| Os quinze números | `rathena/conf/guerra/battle_guerra.txt`, bloco final |
| Os dois enxertos | `rathena/src/map/status.cpp` (`CLAUDE.md` §2) |
| Os dezenove museus | `rathena/npc/guerra/guardioes_dos_castelos.txt` |
| Os castelos desligados | `rathena/npc/scripts_guild.conf`, 19 linhas comentadas |

**O que conferir em jogo, e por que cada um:**

- **Se o Zelador aparece em `prt_gld 153,133`, e desenhado por inteiro**
  (movido de 136,66 em 2026-08-14, a pedido do dono). O
  sprite `EP17_2_GUARDIAN_PARTS` (20679) foi conferido offline pelas três
  tabelas — `npcidentity.lub`, `jobname.lub` e o `.spr`/`.act` no GRF —, e
  `CLAUDE.md` §5 é explícito em que **as três darem OK não é prova de que
  desenha**. Vale olhar também se ele está **enterrado no chão**: é sprite de
  monstro usado como NPC, e a armadilha do `.act` com `y = 0` mora exatamente
  aí (`ferramentas/levanta_sprite_npc.py` conserta, e o override é do cliente,
  fora do git).
- **Se os 152 guardiões nasceram.** Falar com o Zelador: ele lista os dezenove
  castelos com a defesa de cada um e quantos guardiões estão de pé. **Se algum
  aparecer com defesa diferente de 100, o `SetCastleData` não pegou** e a escala
  saiu no patamar errado sem nada denunciar — é a sonda principal deste NPC.
- **Se a escala pegou de verdade.** `@mobinfo` num guardião de museu tem de
  mostrar 15 milhões de HP. Se mostrar 15.670, o enxerto do `status.cpp` não
  está rodando ou o `guardiao_escala` ficou em 0.
- **Quanto dano um golpe tira.** Com defesa 100 devem passar **10% do dano
  bruto** (50% do guardião × os 20% da guerra). Um golpe de 500.000 brutos tem
  de tirar cerca de **50.000**. É o número que fecha as duas contas de uma vez —
  se der 250.000, a redução do guardião não está sendo aplicada; se der 500.000,
  nem ela nem a da guerra. No total, **150 milhões de dano bruto derrubam um
  guardião do topo** — vezes oito por castelo.
- **A velocidade de ataque.** ASPD 178 é um golpe a cada 440 ms — pouco mais de
  dois por segundo.
- **Se eles acertam agora.** Era o problema da primeira rodada: dois dos três
  guardiões batiam no piso de 5% do emulador. A precisão passou a ser absoluta,
  630 no patamar 10. **Este é o número que mais provavelmente vai precisar de
  ajuste**, porque a esquiva real dos jogadores daqui nunca foi medida — e a
  fórmula do renewal é uma subtração travada em 5 e 100, então cem pontos cobrem
  de "nunca acerta" a "nunca erra". Para calibrar: olhar a **Esquiva** na janela
  de status do personagem e pôr `guardiao_hit_base` em `esquiva + a chance
  desejada`. Pega com `@reloadbattleconf`, mas só no próximo spawn — matar o
  guardião ou esperar o Zelador repor.
- **Se o Kriemhild continua intocado** — com Emperium, Kafra, Gerente e
  bandeiras, e com a defesa que estiver investida. Ele é a única linha de
  castelo que ficou de pé no `scripts_guild.conf`.
- **Se os dezenove mapas estão de fato vazios** de Evil Druid, Khalitzburg e
  companhia. Aqueles nascem no ramo de "castelo sem dono" do `agit_main.txt`,
  que deixou de rodar junto com os arquivos desligados.

**As duas linhas do log que já foram conferidas** (ficam registradas para a
próxima subida, porque é assim que se repete a checagem):

- `Zelador dos Guardioes: .tipo tem N e devia ter 152` (ou `.px`/`.py`) — a
  conferência de colunas paralelas da regra §4.11. **Não saiu**, que é o certo.
  Se um dia sair, uma das dezenove tabelas de posição foi digitada errada e
  **algum guardião está no lugar errado**, sem outro sintoma.
- `mob_spawn_guardian: Spawning guardian ... on a castle with no guild` — este é
  **esperado**, e o número dele é a prova: **152, oito por mapa**. Se der 304 /
  16 por mapa, o `OnInit` voltou a invocar (ele só limpa, de propósito); se der
  menos de 152, algum `guardian` falhou e aquele posto está vazio até o
  temporizador passar.

**Uma decisão que fica em aberto para depois do teste:** os três guardiões
continuam com **nome em inglês** ("Soldier Guardian" e irmãos), porque o
`db/guerra/mob_db.yml` não os traduz e este NPC lê o mesmo `getmonsterinfo` que
o `agit_main.txt` — de propósito, para os museus e o Kriemhild não divergirem.
Traduzir é uma entrada em `db/guerra/mob_db.yml`, que conserta **os dois lados
de uma vez** (`CLAUDE.md` §4.12).

**E a Guerra do Emperium 2 ficou fora**: os dez castelos de `guild2`
(Arunafeltz e Schwarzwald) continuam ligados, com Emperium e conquistáveis. Foi
escolha do dono — *"vamos começar com a 1.0 primeiro"*. Se um dia entrarem, são
mais dez linhas comentadas no `scripts_guild.conf` e mais dez blocos no NPC.

---

## 1p. O Rolinho de Arroz — ganhou fonte, e ela é uma máquina (2026-08-13)

O item **30994 `Rolinho_De_Arroz`** está de pé nas duas metades — servidor
(`db/guerra/item_db.yml`) e cliente (`itemInfo.lua`, com a arte do 555, "4 de 4
ok" no `estado_item.py`). Ele cura **100% de HP e SP**, não tem recarga, e não
se perde: `NoDrop`, `NoTrade`, `NoSell`, `NoGuildStorage`, `NoMail`,
`NoAuction`, `NoCart` — as sete travas do consumível de guerra do bRO (14524).
O histórico do porquê de cada número está em `HISTORICO.md`, "O Rolinho de
Arroz".

**A fonte apareceu no fim do mesmo dia, e não é a que este texto previa.** A
**Máquina Especial** da Sala Secreta da Ordem (`prt_in 137,108`,
`npc/guerra/sala_secreta_da_ordem.txt`) o **vende a 1 Moeda Nova**, ao lado dos
seis pratos comuns do bRO. Não é o `OnAgitEnd` do fim da guerra que o parágrafo
das decisões apontava como gancho natural: é vitrine.

Isso **responde a decisão 2 abaixo** e a responde no sentido oposto ao que a
frase "prêmio à venda deixa de ser prêmio" antecipava — o dono pediu assim, e o
registro fica dos dois lados (aqui e no cabeçalho da loja em
`barters_guerra.yml`). **As decisões 1 e 3 continuam abertas**, e a 1 mudou de
natureza: com o item comprável, "quem ganha no fim da guerra" deixou de ser a
única forma de tê-lo e passou a ser uma segunda.

Continua valendo que **nenhum monstro o dropa e nenhum NPC o paga** — a máquina
é a única saída, e ela cobra.

### Para ver em jogo, agora

```
@reloaditemdb          # o servidor
                       # e FECHAR E REABRIR O CLIENTE - o itemInfo.lua
                       # so e lido na inicializacao
@item 30994
```

O teste tem de ser numa conta **fora do grupo 99**: a de teste ignora as sete
travas (`CLAUDE.md` §4.7), então conferir "não dá para trocar" nela dá falso
negativo. O que se olha na tela: nome **Rolinho de Arroz** (não "Bolinho"),
ícone de bolinho de arroz, peso 1,0, e usar dois seguidos sem esperar — se
houver espera de 5s, o bloco `Delay:` voltou de algum lugar.

### As três decisões que ficaram com o dono

1. **Quem ganha, e quanto.** O gancho natural é o fim da guerra —
   `npc/guerra/horario_da_guerra.txt` já tem o `OnAgitEnd`. Dono do castelo?
   Todo mundo que estava no mapa? Quantos por guerra?
2. ~~**Se entra em loja.**~~ **Respondida em 2026-08-13: entra, a 1 Moeda
   Nova**, na Máquina Especial. A regra §4.16 do `CLAUDE.md` de fato não o
   alcança (ele não tem `Buy`), então o preço foi decisão nova — e a decisão
   foi 1 Moeda, o mesmo dos seis pratos ao lado.
3. **Se a ausência de recarga sobrevive ao primeiro teste de PvP.** Foi pedida
   explicitamente, e é o que separa este item dos outros três 100/100 do
   servidor — que se travam entre si pelo grupo `Reuse_Limit_F`. Pôr recarga
   depois é uma linha; tirar de quem já se acostumou, não.

### E há uma cura 100/100 a 1 zeny na loja, hoje

O **`[MEGA] Elmo de Fafnir` (400177)**, no Chapeleiro do Mercado Contemporâneo
(`npc/guerra/mercado_contemporaneo.txt:384`), traz
`autobonus3 { percentheal 100,100; … },1000,1000,"RK_REFRESH"`: cura total a
cada Refresh, para Cavaleiro Rúnico, recarga de 1s. Não foi mexido — a §4.14
manda levantar por escrito e deixar a decisão com o dono. Se o Rolinho for
calibrado sem contar com isto, a conta sai errada para uma classe.

---

## 1r. O Álbum de Cartas de Tarô — o que continua com o dono (2026-08-13)

O item **600 `Zilant_Tarot_Deck`** foi criado, a arte veio do GRF do bRO, e a
regra que ele conjura está em `npc/guerra/album_de_cartas_de_taro.txt`. **Visto
em jogo no mesmo dia**, com a sala inteira. O que sobra aqui não é bug nem
conferência que falte — são leituras que podem ser revistas.

1. **O `AegisName` é palpite.** `Zilant_Tarot_Deck` foi derivado do
   `identifiedResourceName` do cliente, porque o AegisName oficial não está em
   tabela nenhuma que alcançamos. É o **único** campo da entrada que não vem da
   descrição do bRO.
2. **Os 5% de SP saem da DESCRIÇÃO, não da página do browiki**, que não os
   cita. As duas não se contradizem — o dreno é custo do Álbum, os requisitos
   são da habilidade —, mas entrou por leitura. Tirar é apagar uma linha
   (`percentheal 0, -5;` na função).
3. **O empate entre atributos segue a ordem da página** (SOR, VIT, FOR, INT,
   DES, AGI), e a página não diz qual vence quando dois passam de 125 com soma
   prima. É leitura, não medição.
4. **As catorze cartas nunca foram percorridas uma a uma.** O algoritmo foi
   simulado sobre as 775 somas possíveis e bate com o exemplo da própria página
   (374 → 17 → Chamas de Hela), mas em jogo só se viu a carta da soma que o
   personagem de teste tinha. Se um dia houver dúvida, o teste barato é
   distribuir para uma soma conhecida: **38** tem de dar Dedicação, **25** tem
   de dar Curar (o 5 não tem linha na tabela).

### E uma armadilha para quem for mexer na função

**Nenhum `mes` ali dentro.** Se alguém acrescentar um para dizer qual carta
saiu — que é a primeira coisa que dá vontade de fazer —, o `itemskill` **para de
funcionar**: está no `doc/script_commands.txt`, *"will not work properly if
there is a visible dialog window or menu"*. O caminho, se a vontade voltar, é
`showscript` ou `specialeffect`.

**E a arte mora em `cliente\data\`, fora do git** — cliente novo perde os quatro
arquivos, calado, e a caixa de erro aparece ao **abrir a lista**, não ao usar.
Repor: `python ferramentas/instala_visual.py --id 600 --grf "<grf do bRO>"`.

---

## 1s. A missão do Amuleto — a entrada da Sala Secreta, quase pronta (2026-08-15)

`npc/guerra/menino_do_amuleto.txt` e `npc/guerra/senha_da_sala_secreta.txt`,
ligados no `scripts_guerra.conf`, mais a mudança em
`npc/guerra/guardas_do_centro.txt` (o Guarda de `auction_01 194,87` deixou de
ser `duplicate` e passou a aceitar a senha). Fecha a pendência da seção 1q
antiga: a Sala Secreta da Ordem tinha saída e não tinha entrada — agora tem,
por uma missão inteiramente narrativa (história 100% inventada, pedida pelo
dono em 2026-08-14), sete NPCs em três mapas e um teste de guardião.

**O dono já jogou a cadeia inteira uma vez** (2026-08-14/15) e trouxe seis
correções de texto/posição/facing (ver `HISTORICO.md`, "O que o teste em jogo
corrigiu") mais um achado sério: **o guardião de teste batia com menos de
2.000 de dano**, apesar do script pedir 40.000-60.000 por `setunitdata`. Não
era calibragem — era um bug do engine (`setunitdata` de ATK/HIT/AMOTION/
ADELAY escreve em `base_status`, o combate lê `status`, e o recálculo que o
próprio `setunitdata` dispara **exclui de propósito** o flag que copiaria um
no outro). Corrigido movendo o ATQ para `db/guerra/mob_db_guerra.yml` (novo -
ver CLAUDE.md §2), que é lido certo no spawn.

**Revisado em 2026-08-14, contra a tabela real de `guardiao_do_castelo.hpp`**
(o pedido original de HP era de memória e não batia com o patamar 100 real).
Números de hoje: HP 15 milhões (não 50), redução 90%, ATQ ~5.000 de média,
ASPD 178 (AttackDelay 440/AttackMotion 220) e precisão ~575 (Dex 369) — os
dois últimos deixaram de ser "decisão de escopo": foram consertados na mesma
rodada, pelo mesmo caminho do ATQ (mover pro `mob_db_guerra.yml`, ver o
cabeçalho de lá). Os detalhes completos estão no cabeçalho do
`senha_da_sala_secreta.txt`.

**O que ainda falta conferir:**

- **O teste do guardião, de novo** — é a parte que mudou por último e a
  única ainda não vista em jogo com os números novos. Descer o
  `@reloadscript` (que também recarrega o `mob_db_guerra.yml` por ele estar
  no import do `mob_db.yml` — conferir se pega sem reiniciar, ou se precisa
  de `@reloadmobdb`/reinício) e medir o dano que o guardião dá: deve rondar
  5.000 por golpe, não os menos-de-2.000 de antes; que ele bate uns dois
  golpes por segundo (ASPD 178); que ele acerta com folga (precisão ~575);
  e que os 15 milhões de HP com 90% de redução dão um combate longo, não
  instantâneo nem impossível.
- **O balão sobre a Criança** — nunca visto em jogo, e mudou de natureza em
  2026-08-16: era `npctalk "Quest"` a cada 5s (a palavra escrita num balão de
  fala, para todo mundo) e virou o ícone "!" nativo, por `questinfo`, só para
  quem ainda não aceitou. Conferir que aparece, que **some ao aceitar** e que
  quem já concluiu não vê nada. Depois de `@reloadscript` é preciso sair e
  voltar ao mapa — ver o `OnInit` do arquivo.
- **As quatro coordenadas do Cassino de Comodo (Suad, Assessor, Bolãozão,
  Maram) continuam sem conferência célula a célula** — o `cmd_in02.gat` tem
  o bit DES e o `ferramentas/grf.py` não lê esse tipo de entrada (CLAUDE.md
  §5). O dono já andou por ali no teste e não reportou problema, o que é
  evidência forte de que estão andáveis, mas não é a mesma coisa que medir.

---

## 1t. Os quatro pedidos de 2026-08-16 — três esperam o deploy

O que foi feito e por quê está no `HISTORICO.md`, "Quatro pedidos da primeira
semana com gente do outro lado". Aqui fica **só o que falta**.

**Um dos quatro já está no ar:** a censura foi publicada como patch `0002` e
chega ao jogador na próxima abertura do `Jogar.exe`. Os outros três são
servidor e o dono quis subi-los junto com um anúncio.

### O que falta, na ordem

1. **`ferramentas/implanta.sh`** (do Mac) — leva os três: o NPC da Criança, o
   `conf/guerra/groups_guerra.yml` e a linha nova no rodapé do
   `conf/groups.yml`.
2. **O fuso, que o deploy NÃO faz** — é do sistema, não do repositório:

   ```bash
   ssh libraro timedatectl set-timezone America/Sao_Paulo
   ssh libraro date          # tem de bater com o relógio de Brasília
   ```

   Ou, do jeito idempotente e que deixa rastro,
   `ssh libraro 'bash -s' < ferramentas/provisiona.sh` — o fuso virou o passo
   0 de lá, e os outros passos pulam sozinhos o que já está feito.
3. **Reiniciar os quatro servidores** — processo já no ar mantém o fuso
   antigo, e sem isso a mudança do item 2 não vale para o jogo.
4. `@reloadatcommand` **não é necessário** se os servidores forem reiniciados
   no item 3; se um dia o autoloot for mexido sem reinício, é esse o comando
   (e não `@reloadscript`).

### O que só a tela decide

- **`@autoloot 100` funciona numa conta de jogador comum?** A conta de teste
  é grupo 99 e responde por outro caminho — testar nela dá falso positivo,
  pelo mesmo motivo da §4.7 do `CLAUDE.md` valer para `NoDrop`. O teste
  honesto é numa conta nova.
- **A censura sumiu mesmo?** Digitar em jogo uma das 25 palavras da lista
  (`damn`, `ass`, `sex`) **depois** de o Atualizador ter baixado o patch
  `0002`. Antes do patch, o cliente desta máquina já responde certo — o que
  não prova nada sobre o do jogador.
  **A pré-condição só foi cumprida em 2026-08-17**: o patch `0002` estava
  publicado desde 16/08 e **nunca chegava** — o Atualizador o pulava por causa
  do registro (`HISTORICO.md`, "O 'Unknown Item' que não era do servidor").
  O `data\manner.txt` só apareceu no cliente instalado às 11:54 daquele dia.
  Ou seja: até ali, qualquer teste desta linha teria reprovado pelo motivo
  errado.
- **O horário da guerra em si.** Com o fuso certo, a próxima quinta 20:00 e o
  próximo domingo 18:00 são a conferência de verdade do
  `npc/guerra/horario_da_guerra.txt`, que nunca rodou numa quinta com o
  relógio certo.

---

## 1u. O Atualizador 3 no ar — falta a conferência na TELA

**Publicado nos dois destinos em 2026-08-17**, e os três lugares servem o mesmo
byte (sha256 `0106ae7f90e1…`): o canal
(`libraro:/var/www/patch/patcher.txt` → `Jogar-3.exe`), o bucket/CDN
(`cdn.filiponegrao.com.br/Jogar.exe`) e o exe que está na instalação de
produção desta máquina. O 3 é o que conserta o registro de patches
(`HISTORICO.md`, "O 'Unknown Item' que não era do servidor").

**O binário que subiu ao bucket foi o do canal, e não um build novo** — é o
mesmo que já se auto-atualizou e aplicou os patches 0002 e 0003 numa
instalação de verdade, ou seja está provado em campo. Recompilar daria outro
sha para o mesmo código-fonte e deixaria os dois destinos divergentes sem
motivo.

Uma nota para a próxima vez: o `Jogar.exe` do bucket tem **nome fixo**, e a
`RECEITAS.md` §12 avisa que nome fixo no CDN pode exigir **purgar o cache** no
painel do Spaces (é o caso do `data.grf`). Desta vez não foi preciso — o CDN
devolveu o sha novo na primeira consulta —, mas se um dia a conferência do
passo 4 insistir no sha antigo, é aí que se olha.

**O que sobra é o pedaço que sonda nenhuma responde:** baixar do
site numa pasta que já tenha um `data.grf` dentro (uma instalação de RO antiga
serve) e abrir. Tem de aparecer a tela de escolher onde instalar, e não o botão
JOGAR.

O `TestPrecisaInstalar` cobre as quatro combinações e passa — mas ele testa a
função, não o caminho até a tela, e a lição desta casa é que **verificação
offline que passa não é prova de efeito** (`CLAUDE.md` §5).

**A saída para quem estiver travado enquanto isso:** mover o `Jogar.exe` para
uma pasta **vazia** (a de Downloads serve) e abrir de lá.

**Como se publica um Atualizador** — os dois destinos, os comandos e a
conferência de sha256 — virou receita: `RECEITAS.md` §11b.

E falta rodar **`go test ./...` no Windows** — os três testes do
`patch_test.go`, um deles com o conteúdo literal do registro quebrado. Do Mac
só se prova que compilam (`GOOS=windows go vet` e `go test -c`).

---

## 1v. Duas ferramentas ainda leem o `item_db` errado (2026-08-16)

O `vv.le_item_db` devolve o item **duas vezes** — uma por arquivo —, e nem a
primeira nem a última entrada é a resposta certa: a primeira é a do `db/re/`
(campos completos, `View` antigo) e a última é o nosso override (bloco parcial,
só o que declaramos). A leitura correta é mesclar. Está no `CLAUDE.md` §5, com
a medição.

O `instala_manto.py` foi corrigido na rodada de 2026-08-16 (`item_de`, mescla
campo a campo) porque era ele que bloqueava o trabalho. **Faltam dois**, e os
dois montam um `dict` por compreensão, que fica com a última:

| arquivo | linha | o que perde |
|---|---|---|
| `instala_visual.py` | 180 | `Type` e `View` de item que tenha override |
| `estende_accessoryid.py` | 207 | idem |

**Sintoma medido**, e é calado: com o `dict`, o Cachecol Glorioso (15854) fica
sem `Type` e sem o `View: 2079` do `db/re/` — ou seja deixa de parecer chapéu, e
os 4 arquivos de arte de cabeça dele seriam **pulados sem aviso**. Hoje isso não
machuca ninguém porque a arte dele já está no lugar; machuca no dia em que
alguém repuser arte num cliente novo, que é exatamente quando ninguém está
olhando.

Alcança **16 itens** hoje, medidos: todos os que têm override no
`db/guerra/item_db.yml` e também entrada no `db/re/`. Treze perdem `Locations`
(os doze mantos de slot reaproveitado mais a Capa do Comandante, 20925) e
**três perdem o `View` de cabeça** — Cachecol Glorioso (15854), Coleira do
Vassalo (31954) e Piscadela de Freya (410320). São esses três que o
`instala_visual.py` deixaria de tratar como chapéu.

Consertar é copiar o `item_de` do `instala_manto.py`.

---

## 1w. O visual de GM da produção — publicado, falta ver na tela (2026-08-17)

Diagnóstico fechado, patch **0004 publicado** em 2026-08-17. Falta só a
conferência do outro lado.

**A causa era o `<aid>`, e ele é do CLIENTE.** O `group_id 99` do banco dá os
*comandos*; quem dá o *visual* é a lista de contas administradoras dentro dos
dois `clientinfo`. Lá estava só o `2000000` — a conta de DEV desta máquina —, e
na produção esse `account_id` **nem existe**: conferido no banco de lá, a única
conta com `group_id 99` é a **2000004** (`librasupremo`), e a numeração começa
em 2000001. Por isso o sintoma era exatamente "funciona aqui, não funciona lá",
sem nada no log dos dois lados.

O patch leva `data/clientinfo.xml` e `data/sclientinfo.xml` com o endereço de
produção e `<admin>2000004</admin>`. Conferido depois de publicado: baixado da
CDN, 850 bytes, sha256 batendo com o `patcher/patches.txt`, e os dois xml com o
endereço e a conta certos.

**O que falta:** abrir o `Jogar.exe` da instalação de produção
(`C:\Program Files (x86)\GuerraDoEmperium`), deixar o Atualizador aplicar, e
entrar com a `librasupremo` para ver o visual.

### Duas coisas anotadas, para não serem redescobertas

- **O `2000000` ficou fora da lista publicada, de propósito.** Ele é o GM
  daqui, não o de lá. O cliente de DEV desta máquina continua com o 2000000 e
  segue funcionando.
- **Conta de GM nova exige patch novo.** A lista é estática dentro do cliente:
  não há como o servidor promover ninguém ao visual. A tag aceita vários
  `<admin>`, um por linha.

---

## 1x. A separação de cartas nova — escrita, nada visto em jogo (2026-08-18)

Tudo do lado do servidor, nada do cliente: os cinco itens envolvidos já têm nome
em português e arte 4 de 4 neste cliente, então **não há patch a publicar**. O
que foi feito está no `HISTORICO.md`, "A separação de cartas passa ao modelo
novo".

### Já provado: o arquivo carrega

Feito em 2026-08-18, no servidor **local**, com ninguém online. Um A/B com o
arquivo escondido e devolvido:

| | scripts | `OnInit` |
|---|---|---|
| sem `separacao_de_cartas.txt` | 19623 | 3252 |
| com ele | 19625 | 3254 |

**+2 e +2** — os dois NPCs. E, com o arquivo escondido, o log trouxe
`npc_addsrcfile: Can't find source file "npc/guerra/separacao_de_cartas.txt"`,
que é a prova de que a linha do `scripts_guerra.conf` está viva. Nenhum erro,
nenhum aviso citando Richard, Jeremy, Máquina, Malangdo ou o barter — ou seja
os três `disablenpc` acharam o alvo e não houve colisão de nome único.

Isso prova que **carrega**, e só isso. O comportamento das dez regras continua
sem nenhuma prova em tela — é o que o roteiro abaixo cobre.

### A ordem de recarregamento, e ela importa

```
@reloadbarterdb     # a Fruta dos Gatos na Máquina de Prontera
@reloadscript       # o Richard novo e a Máquina Especial de Malangdo
```

**Nessa ordem.** Invertida, o primeiro clique no Richard já funciona mas a fruta
não existe na Máquina, e o serviço parece travado por outro motivo.

### A produção ainda NÃO recebeu — e o deploy é do Mac

Em 2026-08-18 a produção estava em **`a017b5d`**, quatro commits atrás:

```
cbfa51e  O Atualizador 3 tambem no bucket
f96d6f0  O brilho da carta, tres acessorios de lado trocado e o visual de GM
b2907a0  O Cupom de Roupa que sumia sem trocar o visual
be338bd  A separacao de cartas passa ao modelo novo
```

**O deploy vai RECOMPILAR**, e não é por causa deste trabalho: os dois commits
do meio mexem em `src/map/clif.cpp` e `src/map/pc.cpp` (o brilho da carta e o
estilo de corpo). São ~67 minutos de build com o jogo no ar, mais os ~28
segundos de restart do fim. A separação de cartas sozinha não precisaria de
nada disso — é só `npc/`.

```
ferramentas/implanta.sh      # NO MAC
```

**Não dá para rodar do Windows:** a chave desta máquina entra como `ragnarok`
sem sudo, de propósito (`~/.ssh/config` — ela existe só para o
`publica_patch.sh`), e o `atualiza_servidor.sh` precisa de root para o
`systemctl`. Um `git pull` feito à mão daqui seria pior que não fazer nada:
deixaria `src/` novo em disco sem compilar **e** desarmaria o gatilho de
restart do próximo deploy, que compara o commit de antes com o de depois
(`CLAUDE.md` §5).

**Nada a publicar no canal de patch.** Este trabalho é 100% servidor: os cinco
itens (25238, 25239, 6443, 6440, 6417) já têm nome em português e arte 4 de 4
neste cliente, e a descrição dos três novos já traz os números do modelo novo.
Conferido em 2026-08-18 que a `lista.txt` servida pela produção é idêntica ao
`patcher/patches.txt` — os quatro patches no ar, nenhum pendente.

### O roteiro de teste

Todo item de teste é barato: com `@item` dá para montar cada caso em segundos.
**Cuidado com a conta de grupo 99** (`CLAUDE.md` §4.7) — aqui ela não atrapalha,
porque nenhuma trava de item está no caminho, mas o `@item` de carta de MVP é o
jeito de chegar ao caso 4 sem caçar.

1. **Os dois velhos sumiram.** Em malangdo, conferir que não há mais ninguém em
   208,166 e 215,166 além do Richard novo — se aparecerem **dois** NPCs
   empilhados, o `disablenpc` do `OnInit` não pegou, e aí a causa é ordem de
   carga (o `scripts_custom.conf` tem de vir depois do `re/scripts_athena.conf`).
2. **Os dez slots aparecem.** Abrir o Richard com peças em vários slots e
   conferir que o menu mostra as dez linhas, com o nome da peça nas vestidas e
   "(vazio)" em cinza nas outras.
3. **Falha não tira nada.** Com uma peça **refinada e encantada** (Essência de
   Morroc numa cova), pagar 1.000.000 de zeny e falhar — a 2% isso acontece
   sozinho. Conferir que sobrou tudo: peça, carta, refino, encantamento. Só o
   zeny some.
4. **Sucesso devolve inteiro, menos o bônus aleatório.** Com um Lubrificante
   Refinado (20%), tirar uma carta comum e conferir na janela do item: refino
   igual, encantamento no lugar, **bônus aleatório some**. A carta volta à
   mochila.
5. **Carta de MVP só com Óleo.** Encaixar uma carta de MVP e conferir que o
   Richard **não oferece** zeny nem lubrificante — só o Óleo, e que ele nunca
   falha.
6. **Carta selada de MVP cai no caminho comum.** É a regra 7, e ela vale
   sozinha porque nenhuma selada está na lista de MVP — conferir mesmo assim.
7. **Essência de Morroc não entra no menu de cova.** Numa peça **só** com
   Essência, o Richard tem de dizer que não vê carta nenhuma.
8. **A Máquina Especial vende os nove.** Conferir os seis itens de instância
   (Proteção do Deus do Mar e Caixa de Arpões) — são eles que abrem o Esgoto e a
   Caverna do Polvo, e desligar a máquina do rAthena sem eles fecharia as duas.
9. **A troca dos velhos.** Com `@item 6440` e `@item 6441`, trocar e conferir 36
   e 56 Frutas por unidade.
10. **A Fruta na Máquina de Prontera.** Abrir a Máquina (prontera 167,199) e
    conferir que a Fruta dos Gatos aparece na janela **com o nome em
    português** — quem desenha o nome na janela de troca é o `itemInfo.lua` do
    cliente (`CLAUDE.md` §4.9), e este cliente tem "Fruta dos Gatos".

### Duas coisas que dependem do dono, e não de teste

- **A coordenada já foi decidida: 220,160**, a do print. A primeira versão ficou
  em 208,166 (onde o rAthena punha o Richard) por um argumento que não era do
  dono, e foi corrigida em 2026-08-18 a pedido. **Fica uma ponta solta, e ela é
  do cliente:** o `<NAVI>` da descrição dos três lubrificantes continua mandando
  o jogador para 208,166, treze células ao lado. Não dá erro e não impede nada,
  mas só se conserta reescrevendo a descrição dos três itens e publicando patch
  (`CLAUDE.md` §4.18). **Decisão do dono se vale o patch.**
- **O preço da Fruta.** 1 Moeda Nova cada, o que faz o Óleo custar 192 Moedas —
  a coisa mais cara da Máquina hoje (o Passe e a Rédea custam 100). O número
  mantém a proporção do bRO legível, e é o único botão da economia inteira:
  mexer nele mexe nos três pagamentos de uma vez. Está em
  `npc/guerra/barters_guerra.yml`, `Maquina#loja`, `Index: 22`.

### E uma que é do bRO, não nossa

As chances **2% / 10% / 20% / 100%** são as da imagem, sem calibragem para este
servidor. Na prática, uma carta comum sai por ~5 Lubrificantes Refinados (35
Frutas) ou ~10 Básicos (40 Frutas) em média; o caminho de zeny custa 50 milhões
em média e existe mais como último recurso do que como opção. Os quatro números
estão em `.chance_*` no `OnInit` do Richard, num lugar só.

---

## 1y. Os 33 itens de 2026-08-18 nas lojas de Prontera — falta ver em jogo

O que foi feito e por quê está no `HISTORICO.md`, "Trinta e três itens em oito
vitrines". Aqui fica **só o que falta**.

### O que falta, na ordem

1. **Recarregar, e a ordem importa** — `@reloaditemdb` **antes** do
   `@reloadscript`. Invertido, o `npc_parse_shop` descarta os quatro itens
   novos por não existirem ainda no `item_db` em memória e publica as vitrines
   sem eles, com o aviso soterrado sob centenas de `[Warning]` (`CLAUDE.md`
   §5). Os quatro são 470004, 22224, 700102 e 700080.
2. **Fechar e reabrir o cliente.** O `itemInfo.lua` só é lido na inicialização,
   e 17 das entradas mudaram — sem isso os itens novos aparecem como
   *Unknown Item* com sprite de maçã, que é o sintoma da tabela velha e **não**
   de falta de carga no servidor.
3. **Ver as oito vitrines em jogo**, item a item: nome em português, ícone
   presente, e equipar sem caixa modal. O `valida_visual.py` deu 8/8 e 4/4 nos
   34, mas verificação offline que passa não é prova de efeito (`CLAUDE.md`
   §5).
4. **Só depois: o patch.** Metade disto é cliente e não vai pelo deploy (regra
   4.18) — 25 arquivos, o `itemInfo.lua` mais 24 de arte. A receita manda
   testar em jogo primeiro, porque número de patch não se reaproveita:

   ```
   python ferramentas/monta_patch.py --nome "Trinta e tres itens nas lojas" \
       SystemEN/LuaFiles514/itemInfo.lua \
       "data/sprite/<pasta de item>" "data/texture/<ui>/item" \
       "data/texture/<ui>/collection"
   ferramentas/publica_patch.sh
   ```

   Os três caminhos com `<...>` têm nome **coreano** — copiar da saída de
   `valida_visual.py --id 450252`, não digitar.
5. **`ferramentas/implanta.sh`, E TEM DE SER DO MAC** — é o único passo que
   falta, e é o que está bloqueando. Leva a metade de servidor: as duas linhas
   de `shop`, o `db/guerra/item_db.yml`, o `db/guerra/item_db_lojas.yml` e os
   três `db/re/item_db_*.yml` que o `nomes_pt_item_db.py` reescreveu.

### Estado em 2026-08-18, depois do teste em jogo

| | |
|---|---|
| patch **0005** | **no ar** — publicado e conferido por HTTP, sha `90ca76d5…` |
| commit `7b27280` | **no GitHub** |
| deploy | **FALTA** — servidor parado em `7cecebf` |

O deploy não saiu porque **não sai desta máquina**: a chave do Windows é
`ragnarok` e o `atualiza_servidor.sh` exige root (`CLAUDE.md` §5). É um comando
no Mac, sem nada a preparar:

```
ferramentas/implanta.sh
```

**A ordem em que ficou é a segura, e não por acaso.** O cliente tem as 17
entradas novas de `itemInfo.lua` e o servidor ainda não vende os itens — ou
seja o jogador tem nome e ícone para peças que ainda não existem na vitrine, o
que não aparece em lugar nenhum. A ordem inversa é que machuca: loja
entregando item que o cliente não conhece dá *Unknown Item* com sprite de maçã
(`CLAUDE.md` §5).

**Um detalhe do `prevoo.sh` para quem for rodar:** ele reprova no Windows por
fim de linha, e é falso positivo — o índice é LF nos 98 arquivos nossos. No Mac
a conferência passa. Não "consertar" os CRLF do diretório de trabalho.

### O que só a tela decide

- **O Chapéu do Éden (19272) desenha na cabeça?** É o único da leva cuja
  entrada de cliente foi **escrita por nós** e não importada do bRO, e é
  também o único com `ClassNum` diferente de zero — o campo acabou de deixar
  de ser zero fixo no `instala_item.py`, e nada offline prova que o cliente o
  usa como esperado. O sinal de que deu errado é a peça sumir da cabeça
  mantendo o nome certo.
- **O nome sai com o `[1]`?** Mesma entrada, mesmo motivo: o `slotCount`
  também acabou de virar campo. E a janela de encaixe de carta tem de abrir
  com ele — se não abrir, ver a armadilha do `clif_use_card` no `CLAUDE.md`
  §5 antes de suspeitar da tabela (equipamento já **vestido** não entra na
  lista).
- **Os dois arcos placeholder acertaram a classe?** O Arco Experimental
  (700102) ficou `Hunter` + `All_Third` a partir de *"Classes: Sentinelas"*, e
  o Arco Mágico (700080) ficou `Rogue` a partir de *"Renegados e evoluções"*.
  As duas leituras são de nome de classe em português para a tabela do
  rAthena, e nenhuma tem conferência offline. Errar aqui não dá erro: o arco
  simplesmente recusa quem deveria aceitar.
- **O Sobretudo do Senhor do Tempo (15383) é vinculado.** `NoDrop`, `NoTrade`,
  `NoStorage`, `NoCart`, `NoGuildStorage`, `NoMail` e `NoAuction`, tudo do
  vendor. Vende e equipa normalmente, mas não sai do personagem que comprou.
  **Não testar na conta de teste**: grupo 99 ignora as sete travas (regra
  4.7), então lá o comportamento é o oposto do que o jogador vê. Foi deixado
  como está de propósito — afrouxar trava de item do rAthena é decisão do
  dono.

### Uma decisão que ficou com o dono

**A Caixa do ArchAngeling (23073) não entrou.** Ela é `Type: Usable` /
`Container` e não tem `Locations:` nenhum; as treze lojas do quarteirão são
todas por slot, então nenhuma serve. Decisão de 2026-08-18 foi deixá-la de
fora e decidir depois.

Duas coisas para quando a decisão vier, as duas medidas:

- **O que ela entrega** é 1x Botas do ArchAngeling (22101) **garantido**, mais
  um visual sorteado entre seis (`IG_ANGELPORING_BOX`,
  `db/re/item_group_db.yml`). A 1 zeny numa vitrine, isso é fonte infinita das
  botas.
- **As botas existem inteiras e caberiam hoje**: 22101, `Shoes`, uma cova,
  nome em português no cliente, arte 4/4. Elas são o par de conjunto do Super
  Óculos Poring (19118), que entrou nesta mesma leva no Ocleiro — ou seja o
  conjunto Poring está a meio caminho, e é a caixa (ou as botas) que o fecha.

**Em 2026-08-18 (tarde) a mesma decisão apareceu de novo, e com mais dois.** O
segundo pedido do dia trouxe o **Cubo Sombrio de Classe (23115)** e a **Caixa
de Cubos Refinadores (102592)**, os dois `Usable`/`Container` e sem
`Locations:`. O dono decidiu deixá-los de fora também, pelo mesmo motivo — e
agora são **três** caixas esperando a mesma decisão, que é a mesma para as
três: *onde vende consumível?*

- **23115 Cubo Sombrio de Classe** — existe inteiro no vendor
  (`Class_Shadow_Cube`, `db/re/item_db_usable.yml`), com nome em português e
  arte 4/4. Entrega **um** equipamento sombrio sorteado de uma lista de
  algumas dezenas (`IG_CLASS_SHADOW_CUBE`, `db/re/item_group_db.yml`).
- **102592 Caixa de Cubos Refinadores** — **não existe no servidor**; entraria
  como placeholder. Entrega 1 Cubo de Refino sorteado entre sete (Temporal,
  Memorável, OS, Geffen, Mora, Brasilis e Wolfchev), segundo a descrição do
  bRO.

As três a 1 zeny numa vitrine são fonte infinita do que entregam. As saídas
que já apareceram, para quando a decisão vier: a **Tranqueiras** é a única loja
do quarteirão que não é por slot (e cobra o `Buy` do `item_db`, não 1 zeny), ou
uma barraca nova só de caixas.

---

## 1y2. Os 29 itens da TARDE de 2026-08-18 nas lojas de Prontera — falta o deploy

O que foi feito e por quê está no `HISTORICO.md`, "Vinte e nove itens em sete
vitrines, e o número que existia dos dois lados". Aqui fica **só o que falta**.

**Isto é uma segunda leva, não a mesma da §1y.** As duas são do mesmo dia e
mexem nos mesmos arquivos, e as duas estão no mesmo ponto: testadas em jogo,
com o patch no ar, esperando o mesmo `implanta.sh`.

### Estado em 2026-08-18, depois do teste em jogo

O dono conferiu as sete vitrines em jogo e deu por bom.

| | |
|---|---|
| `@reloaditemdb` + `@reloadscript` | **feitos** |
| as sete vitrines em jogo | **conferidas pelo dono** |
| patch **0007** | **no ar** — 13 arquivos, 2,48 MB, sha `bee86d16…`, conferido por HTTP |
| commit | **feito** |
| deploy | **FALTA** — é o único passo que sobra |

### O que falta: uma linha, e ela sai do Mac

```
ferramentas/implanta.sh
```

**Não sai desta máquina:** a chave do Windows é `ragnarok` e o
`atualiza_servidor.sh` exige root (`CLAUDE.md` §5). Não há nada a preparar — o
que ele leva já está no GitHub:

- `npc/guerra/mercado_contemporaneo.txt` — as sete linhas de `shop`;
- `db/guerra/item_db.yml` — a sexta leva de placeholders (28025 e 16074);
- `db/guerra/item_db_lojas.yml` — regerado, 1665 itens a `Buy: 1`;
- `db/re/item_db_equip.yml` — os cinco `Name` que estavam em inglês.

**Enquanto o deploy não sai, a produção não tem nenhum dos 29** — e o patch
0007, que já está no ar, só resolve a metade de cliente: quem baixá-lo hoje
recebe o nome e o ícone dos sete itens novos, mas as vitrines de lá continuam
sem eles. As duas metades só ficam de acordo depois do `implanta.sh`.

**E cuidado com o gatilho de restart:** se alguém der `git pull` na produção por
fora para publicar outra coisa, o `implanta.sh` seguinte acha `rathena/` sem
mudança e **não reinicia** — o disco atualiza e o processo vivo fica com a
configuração velha, sem nada no log (`CLAUDE.md` §5).

**A §1y (a leva da manhã) precisa do mesmo deploy.** Um `implanta.sh` fecha as
duas.

### Uma divergência que fica registrada, e não se conserta pelo servidor

A **Cauda Arco-Íris (26163)** é `Slots: 1` no nosso `item_db` **e** no bRO, e o
`itemInfo.lua` deste cliente de 2021 diz **2**. Na tela o nome sai com `[2]` e
a janela de encaixe de carta abre com uma cova só. Não veio desta leva; quem
desenha o nome é o cliente (regra 4.9). Fica assim até alguém decidir mexer na
entrada de cliente — e aí é `instala_item.py`, com patch atrás.

---

## 1z. Os cinco martelos, o drop de mapa e o encantamento (2026-08-18)

O que foi feito e por quê está no `HISTORICO.md`, "Cinco martelos por giro, e o
drop de mapa que rodava a 1x". Aqui fica **só o que falta**.

### Já visto em jogo em 2026-08-18

**O drop de mapa está provado.** O dono confirmou a queda no chefe (`3804`,
Ominoso General Tartaruga, agora a 100%) **e** no Congelador Ominoso (`3801`, a
1,25%) — ou seja o `@reloadmobdb` pegou, o `map_drop_db` recarregou e as duas
pontas da tabela funcionam, a de chefe e a normal.

### O que falta, na ordem

1. **`@reloadscript`** — a Sombrios Totais (`auction_01 189,58`). Girar e
   conferir três coisas na tela: a lista de prêmios agora diz
   `Martelo de Refino Sombrio x5`, o giro que sai martelo entrega **5**, e os
   outros três prêmios continuam entregando 1.
2. **Fechar e reabrir o cliente**, e ver o **encantamento em português** na
   janela de uma arma ilusional (as duas linhas abaixo da descrição). O
   `data\luafiles514\lua files\datainfo\addrandomoptionnametable.lub` foi
   gerado em `C:\GuerraDoEmperium\cliente\` por
   `traduz_ptbr.py encantamentos`; ele só é lido na **inicialização**, e nenhum
   `@reload` do servidor o alcança.

   Se continuar em coreano, a sonda que decide **não** é reler o arquivo: é o
   `LastAccessTime` dele comparado com a hora em que o cliente subiu — e só
   vale se o último acesso for anterior em **mais de uma hora** (`CLAUDE.md`
   §5, o carimbo que só anda de hora em hora).
3. ~~O patch~~ — **feito: patch 0006 publicado em 2026-08-18**, um arquivo só
   (`addrandomoptionnametable.lub`, 3.454 bytes no zip, sha256
   `a9ac2ef5…`). Quem já tem o jogo recebe na próxima vez que abrir o
   `Jogar.exe`. O que **falta** é a confirmação na tela de uma máquina que
   não seja esta.
4. **A mochila.** Cinco martelos pesam 50: o `checkweight` já recebe a
   quantidade, mas vale ver com a mochila quase cheia que a máquina **recusa e
   não cobra**, em vez de largar os martelos no chão do salão (o 23436 não tem
   `NoDrop`).
5. **`ferramentas/implanta.sh`, E TEM DE SER DO MAC.** A metade de servidor —
   `npc/guerra/maquina_de_sombrios.txt`, `db/guerra/map_drops.yml` e o rodapé de
   `db/re/map_drops.yml`. O encantamento **não** vai por aqui: é cliente, e vai
   pelo patch do item 3.

### Duas decisões do dono, para não serem redescobertas

- **Fator 50 e não outro** — o mesmo `item_rate_equip: 5000`. Os **117 drops de
  chefe** que batem no teto ficam em 100%, o que é o mesmo que já acontece com
  todo drop normal de 2% ou mais neste servidor.
- **Os 18 mapas do arquivo, e não só os dez ilusionais.** Amicitia, Niflheim,
  Rudus, Fazenda Perdida, `1@advs` e `1@xm_d` sofriam do mesmo problema e
  entraram junto.

### E uma que fica em aberto

**A troca oficial continua cara.** O `barter_ill_turtle` pede **100 Pedras da
Ilusão** mais uma Immaterial_Sword +9 e 50 Diários de Bordo. A 0,5% por morte,
é **uma pedra a cada 200 mortes**, ou seja ~20.000 mortes de Congelador
Ominoso só para juntar as cem. Se o dono quiser o caminho
da troca viável, o que muda não é este arquivo: é a própria receita do barter
(`npc/re/merchants/barters/enchan_illusion_dungeons.yml`), que é do rAthena e
exigiria duplicata nossa.

---

## 1y4. O "Indestrutível" que não valia — falta o deploy (2026-08-18)

O que foi feito e por quê está no `HISTORICO.md`, "O 'Indestrutível' que a
descrição prometia e o servidor não entregava". Aqui fica **só o que falta**.

### Estado em 2026-08-18

| | |
|---|---|
| `db/guerra/item_db_indestrutivel.yml` (27 itens) | **gerado e conferido** — em cada bloco só a primeira linha difere do vendor |
| `- Path:` novo no rodapé de `db/re/item_db.yml` | **feito** |
| commit e push | **feitos** (`41791cf`) |
| **`@reloaditemdb` em DEV** | **FALTA** — é o comando do dono |
| **conferir em jogo** | **FALTA** — bater numa das quatro habilidades de quebra com a Lâmina Sagrada (500009) ou um dos escudos equipado |
| patch | **não há** — nada disto é cliente |
| deploy | **FALTA** |

**Não precisa relogar depois do `@reloaditemdb`**: o `itemdb_reload` termina
com `status_calc_pc(sd, SCO_FORCE)` por jogador online, e é ele que refaz os
bônus. É o oposto do `Locations:`, que exige login ou troca de mapa
(`CLAUDE.md` §5).

### O que falta do lado da produção: a mesma linha de sempre

```
ferramentas/implanta.sh      # NO MAC
```

**Não sai desta máquina** (`CLAUDE.md` §5). Não há nada a preparar — o que ele
leva já está no GitHub: `db/guerra/item_db_indestrutivel.yml` (novo) e a linha
de import em `db/re/item_db.yml`.

**Um `implanta.sh` fecha esta, a §1y, a §1y2 e a §1z.**

### O que fica em aberto, e não se conserta por `db/`

Os **quatro equipamentos sombrios** que prometem indestrutível e não podem
recebê-lo: 24152 (`S_Solid_Weapon`), 24153 (`S_Solid_Earring`), 24154
(`S_Immortal_Armor` — a *Malha Sombria Indestrutível*) e 24155
(`S_Immortal_Pendant`). Não existe `bUnbreakableShadow`: o `unbreakable_equip`
só tem bit para os seis slots normais, e equipamento sombrio cai no
`EQP_SHADOW_GEAR`. **Na prática eles não quebram** — nenhuma habilidade de
monstro pede aquele slot —, então isto é registro, não risco. Se um dia
quebrarem, o conserto é C++ em `src/custom/`, não `db/`.

---

## 1z2. A Caixa de Cubos Refinadores (102592) — pedida e não entregue (2026-08-20)

O pedido de 2026-08-20 que criou o **Zé do Caixão** (`prontera 159,131`) tinha
**nove** itens. Oito entraram; a **Caixa de Cubos Refinadores (102592)** não —
e ela veio pedida **duas vezes na mesma lista**, a segunda como *"Cubo de cubos
refinadores"*, o que sugere que o dono a quer mesmo.

### Por que não entrou

Ela não existe **nem no nosso vendor nem no `itemInfo.lua` deste cliente**: só
no bRO. E não é caso de trazer uma entrada e pronto — pela descrição do bRO ela
sorteia **um de sete Cubos de Refino**, e **três deles também faltam aqui**:

| id | item | estado |
|---|---|---|
| 100268 | Cubo de Refino Temporal | ok, servidor + cliente |
| 100269 | Cubo de Refino de Geffen | ok |
| 100270 | Cubo de Refino Memorável | ok |
| 100321 | Cubo de Refino OS | ok |
| **102589** | Cubo de Refino de Mora | **falta nos dois lados** |
| **102590** | Cubo de Refino de Brasilis | **falta nos dois lados** |
| **102591** | Cubo de Refino de Wolfchev | **falta nos dois lados** |

### O que custa fechar

Os quatro que existem são `DelayConsume` com **`laphine_upgrade()`** — ou seja
o efeito não mora no item, mora em **`db/re/laphine_upgrade.yml`**, uma tabela
por conjunto de equipamento. Repor os três que faltam é escrever três tabelas
dessas à mão, cada uma com dezenas de itens, a partir da descrição do bRO:

- **102589**, Relíquias de Mora ao **+12** — Ur, Nab, Peuz, Manuks, Afeição,
  Aquático, Vermelho, Asas da Luz, Asas das Sombras, Florestal, Julgamento,
  Açoite de Ouro, Bíblia da Promessa (Vol. 1) e Cajados Fortalecidos;
- **102590**, Equipamentos do Festival de Brasilis ao **+9** — 17 itens
  nomeados na descrição;
- **102591**, Equipamentos do Laboratório de Wolfchev ao **+12** — 20 itens
  nomeados na descrição.

Mais **quatro entradas de `item_db`** (a caixa e os três cubos), mais **quatro
entradas de cliente** pelo `completa_iteminfo.py`. E entrada de cliente só
chega ao jogador por **patch** (`CLAUDE.md` §4.18) — o que a entrega de
2026-08-20 não precisou, porque os oito que entraram já estavam nos dois lados.

### O caminho, quando for a vez

```
1. python estado_item.py --id 102589,102590,102591,102592 --descricao
2. escrever os 3 grupos em db/guerra/laphine_upgrade.yml (arquivo NOVO) e
   ligar o import no rodapé de db/re/laphine_upgrade.yml
3. escrever as 4 entradas em db/guerra/item_db.yml (cp1252, por script)
4. python completa_iteminfo.py --id 102589,102590,102591,102592
5. python valida_visual.py --id 102589,102590,102591,102592   # tem que dar 0
6. pôr 102592 na linha do shop de npc/guerra/ze_do_caixao.txt
7. python zera_revenda_das_lojas.py  (e --conferir)
8. patch de cliente (RECEITAS.md §11) + deploy
```

**A decisão que falta é do dono:** se vale o preço, ou se a loja fica com oito.

---

## 1z3. Os 41 itens de 2026-08-20 — patch no ar, falta o deploy e ver em jogo (2026-08-20)

A lista de 43 itens do dono foi entregue em **41**, em cinco destinos. Nada
disto foi visto em jogo: **o servidor estava fora do ar durante a sessão
inteira**, e nenhum comando de recarga foi dado.

O que foi feito está no `HISTORICO.md`, seção *"Quarenta e três itens em cinco
destinos"*. O que falta é isto.

**Já commitado e empurrado** (`831b62f` na `main`) — o lado servidor está no
git e entra na próxima passada do `implanta.sh`, que sai do Mac.

Em uma linha, o que falta:

| passo | onde roda | estado |
|---|---|---|
| `ferramentas/publica_patch.sh` | **Windows** (esta máquina) | **feito em 2026-08-21** |
| `ferramentas/implanta.sh` | **Mac** | falta |
| `@reloaditemdb` → `@reloadscript` → `@reloadbarterdb` | em jogo | falta |
| ver as nove vitrines, a Tranqueiras, o Zé e a Máquina | em jogo | falta |

### O que recarrega, na ordem

```
@reloaditemdb        # PRIMEIRO - senao a vitrine sobe sem o item novo, calada
@reloadscript        # as nove lojas, a Tranqueiras e o Ze do Caixao
@reloadbarterdb      # a Maquina de Sombrios Gerais - NAO pega com @reloadscript
```

A ordem do primeiro par não é gosto: o `npc_parse_shop` descarta item que não
esteja no `item_db` em memória (`npc.cpp:4142`) e o aviso some sob centenas de
`[Warning]` inofensivos (`CLAUDE.md` §5).

E **relogar antes de testar**: três itens nasceram nesta rodada
(`db/guerra/item_db.yml`) e o `item_db_lojas.yml` mexeu em 1706 `Buy`. Nada aí
muda `Locations:`, então a armadilha do item inequipável não se aplica — mas
com o servidor subindo do zero a questão nem se coloca.

### O PATCH — **publicado em 2026-08-21**

O **patch 0008** está no ar:
`0008-quarenta-e-um-itens-nas-lojas-de-pronter.zip`, 31 arquivos, 23,12 MB
crus → **2,56 MB** no zip. Conferido **por HTTP**, que é o que decide — o
`scp` prova cópia, não publicação: baixado da CDN, sha256
`4861536121…a3e72da60` e 2.688.273 bytes, os dois batendo com
`patcher/patches.txt`, e a `lista.txt` remota terminando na linha `0008`.

**Fora da ordem da `RECEITAS.md` §11**, e por decisão do dono em 2026-08-21
(*"sobe os patchs"*): a receita manda testar em jogo antes de publicar, e nada
disto foi visto em jogo — o servidor esteve fora do ar na sessão em que os 41
itens foram feitos. O número de um patch nunca se reaproveita, então erro aqui
se corrige com patch **novo** por cima, nunca editando a linha do 0008.

**A ordem em que isto saiu é a segura, e vale registrar:** o patch é CLIENTE e
foi antes do deploy, que é SERVIDOR. Cliente adiantado só significa entrada de
`itemInfo.lua` para item que a loja ainda não vende — invisível. O contrário é
que dói: servidor adiantado põe o item na vitrine sem nome no cliente, o
"Unknown Item" com sprite de maçã (§5).

**O que ficou de fora do zip, e por quê** — os três arquivos que o
`--desde 2026-08-20` trouxe junto e não deviam ir:

| tirado | por quê |
|---|---|
| `savedata/OptionInfo.lua` | é a configuração **local** desta máquina (janelas, volume, atalhos). Mandar sobrescreveria a do jogador |
| `data/…/spriterobeid.lub` | regerados hoje por engano (uma chamada de `estende_robeid.py` sem argumento) e **byte a byte iguais** ao que o patch 0003 já entregou — conferido por sha256 contra o zip. Só o carimbo de data mudou |
| `data/…/spriterobename.lub` | idem |

É exatamente o que o aviso do `--desde` prevê: *"ele varre o cliente por data e
traz junto o que foi tocado por acidente"*.

**O conteúdo do zip foi conferido, e não só o sha256** — que prova apenas que o
zip é o mesmo que foi montado, não que o conteúdo está certo. Aberto o
`itemInfo.lua` de dentro dele: os oito nomes novos batem, o 490029 está em
português com a descrição traduzida, o 19272 voltou a apontar para
`Garden_Of_Eden`, não há U+FFFD nos 23 MB, e não há `clientinfo`, `Jogar.exe`
nem `OptionInfo` no pacote.

**Metade desta entrega mora em `C:\GuerraDoEmperium\cliente\`** e só chega ao
jogador por patch (`CLAUDE.md` §4.18, `RECEITAS.md` §11):

| o que | onde |
|---|---|
| 8 entradas novas no `itemInfo.lua` | `SystemEN\LuaFiles514\itemInfo.lua` |
| a tradução do 490029 (nome + descrição) | idem |
| o conserto do Chapéu do Éden (19272) | idem |
| 24 arquivos de arte de item (6 itens × 4) | `data\sprite\`, `data\texture\` |
| 6 arquivos de arte de manto (2589) | `data\sprite\` |

**Sem o patch, para quem já instalou:** os oito itens novos aparecem **sem
nome** na vitrine (é o "Unknown Item" com sprite de maçã — §5), o 490029
continua em inglês, e o Chapéu do Éden continua com o gorro genérico de item
não identificado.

Os oito que precisam do patch para ter nome:

```
450291  Graca Alcancada          470321  Sapato Fantasma
 19252  Orelhas de Kardui        460000  Egide das Divindades
470318  Galocha Fantasma         490250  Anel Transcendental
470300  Salto Fantasma           450163  Manto do Cientista
```

### A Ferramenta Mágica de Gelo (490029) — falta a arte, e a decisão é do dono

Foi o único item da lista que **não entrou em vitrine nenhuma**. Não é falha do
servidor: ela existe inteira em `db/re/item_db_equip.yml`, com script de dezoito
linhas, e a entrada de cliente dela já está em português.

**O que falta são os quatro arquivos de arte** do recurso
`Geffenia_Magictool_Ice`, e eles não existem em lugar nenhum que alcançamos:

- o nosso `data.grf` de 2021-11-03 — `grf.py find magictool` devolve zero;
- o `data.grf` do bRO — idem;
- o `iteminfo_new.lub` do bRO — **o ID não existe lá**, nem nenhum outro da
  família Magictool (varridos os 18845 por nome e por `identifiedResourceName`).

É item de **jRO** (`Server = "jRO"` na entrada do ROenglishRE), e o kRO de 2021
não o desenhava.

**A saída existe e é de uma linha, mas é decisão do dono**, porque é dar a ele o
desenho de outro item: o campo `recurso` do `instala_item.py` aponta o
`identifiedResourceName` para o de um acessório qualquer que já desenhe, e a
peça passa a validar. Depois disso ela entra no Acessorista como as outras.

```
1. escolher o doador de arte (decisao do dono)
2. trocar o 'recurso' da entrada do 490029 em ferramentas/instala_item.py
3. python instala_item.py --verificar   # e depois sem --verificar
4. python valida_visual.py --id 490029  # tem que dar 0
5. por o 490029 na linha do shop do Acessorista
6. python zera_revenda_das_lojas.py  (e --conferir)
7. patch de cliente + deploy
```

### O que conferir em jogo, quando o servidor subir

- **As nove lojas abrem**, e cada uma com a contagem certa: Chapeleiro 22,
  Ocleiro 36, Retoqueiro 13, Senhor das Armas 51, Lorde das Armaduras 23,
  Escudeiro 16, Capeiro 29, Sapateiro 31, Acessorista 59.
- **A Tranqueiras foi a 59 itens** e a placa dela mudou de assunto
  (*"Materiais de runa, veneno, alquimia e habilidade"*).
- **O Zé do Caixão foi a nove**, e a Caixa de Elmos Especiais entrega um dos
  cinco elmos do grupo.
- **A Máquina de Sombrios Gerais foi a doze**, com as três peças Sombrias a 10
  Moedas Novas. A janela de troca é `@reloadbarterdb`.
- **Os três itens novos equipam**: Sapato Fantasma (470321), Égide das
  Divindades (460000) e Anel Transcendental (490250). O escudo deve desenhar
  como Escudo Espelho (`View: 4`).
- **O conjunto [Aura Fantasma]** fecha com o Sapato Fantasma + Aura Fantasma
  (19439), com FOR base 130 ou mais.
- **As Asas de Arcanjo Caído (2589) desenham nas costas** — a arte de manto foi
  instalada nesta rodada, e o cliente só lê a tabela na inicialização.
- **O Manto do Cientista (450163) não quebra mais** com `NPC_ARMORBRAKE`.

### O que já foi conferido, e não precisa de olho

- **arte:** 45 dos 46 itens deram completo no `valida_visual.py`; o 46º é o
  490029, acima;
- **revenda:** `zera_revenda_das_lojas.py --conferir` diz *"nenhum item das
  lojas de 1 zeny revende por mais do que custa"*, com 1706 itens medidos;
- **os quatro da Tranqueiras** passam no teste do `npc_parse_shop` (`Sell` =
  `Buy/2` nos quatro), então nenhum aviso sai e o lucro por clique é zero;
- **os cinco elmos dentro da caixa** existem nos dois lados e têm arte 8 de 8;
- **os YAML** todos parseiam (`item_db.yml`, `item_combos.yml`,
  `barters_guerra.yml`, `item_db_lojas.yml`);
- **os `.txt` de NPC** não têm linha fora do padrão antes da primeira definição
  — a conferência que a §5 pede, porque uma linha ruim mata o arquivo inteiro.

### Os quatro conjuntos que o Sapato Fantasma promete e não entrega

A descrição do bRO do 470321 traz cinco conjuntos. O **[Aura Fantasma]** foi
espelhado em `db/guerra/item_combos.yml`; os outros quatro — **[Bate-Estacas
Motorizado]**, **[Chave Maxi]**, **[Estal]** e **[Injetor Acoplável]** — ficaram
como `# TODO` no bloco do item. O vendor não conhece nenhum deles (nada em
`db/re/item_combos.yml` cita calçado nessas famílias), então não havia o que
copiar: seria escrever quatro conjuntos do zero a partir de prosa, com peças que
também não estão em loja nossa. Entra na lista da §2.

---

## 1z4. A missão da Sala Secreta acentuada — falta o deploy e ver os links em jogo (2026-08-21)

Os NPCs da missão da Sala Secreta ganharam acento e quatro links `<NAVI>` nos
diálogos que se repetem. **Commitado e empurrado** (`6ceabeb` na `main`); o que
foi feito está no `HISTORICO.md`, seção *"A missão da Sala Secreta ganha
português e caminho no minimapa"*.

**É 100% servidor** — três arquivos em `npc/guerra/`, nada de cliente, **nada a
publicar no canal de patch** (§4.18).

| passo | onde roda | estado |
|---|---|---|
| `ferramentas/implanta.sh` | **Mac** | falta |
| `@reloadscript` | em jogo | falta |
| clicar os quatro links e ver o caminho no minimapa | em jogo | falta |

### O que só o jogo responde

**Se o caminho é traçado ao clicar.** A etiqueta `<NAVI>` é lida pelo
**cliente**, não pelo servidor: o `mes` sai igual de qualquer jeito, e o que
pode faltar é a tabela de navegação conhecer o mapa. Apurado offline, e não
basta: o `cmd_in02` **está** em `navi_map_krpri.lub` e `navi_link_krpri.lub`
(conferido no `data.grf`), e os três links de Comodo apontam para dentro do
**próprio mapa de quem fala** — navegação no mesmo mapa, o caso mais simples.
Ainda assim, tabela certa + arquivo lido ≠ efeito na tela (§5): quem decide é
o clique.

Os quatro, para conferir de uma vez:

| quem | estado | palavra | vai para |
|---|---|---|---|
| Criança, `prontera 142,186` | 1–11 | `aqui` | portal do Centro, `prontera 165,168` |
| Suad, `cmd_in02 74,76` | 4–6 | `aqui` | Assessor, `cmd_in02 63,66` |
| Suad, `cmd_in02 74,76` | 8–11 | `aqui` | Maram, `cmd_in02 73,86` |
| Bolaozão, `cmd_in02 182,89` | repetição | `ali em cima` | Assessor, `cmd_in02 63,66` |

Atalho para não refazer a missão inteira: `SalaSecretaOrdem` é variável
permanente **por personagem**, então `@set SalaSecretaOrdem <n>` (ou o
equivalente do grupo 99) põe o estado onde se quiser.

### O que ficou levantado, e é decisão do dono

**O Assessor tem um segundo diálogo de repetição sem link** — no estado 7+ ele
diz *"Vai lá, avisa o Suad"*, que é um ponteiro de próximo passo como os
outros. Ficou de fora porque o pedido dizia "o Assessor não tem", mas a razão
dada (*"faz parte da quest achar o cara"*) vale para o estado **5**, não para
esse. É uma linha, se o dono quiser.

---

## 1y5. As três novidades da área logada — falta o SQL e a tela (2026-08-22)

O que foi feito e por quê está no `HISTORICO.md`, "Três coisas novas na área
logada". Aqui fica **só o que falta**.

### Estado em 2026-08-22 — está NO AR, falta olhar a tela

| | |
|---|---|
| `site/sql/site.sql` (tabela nova) | **escrito** |
| `site/banco.go`, `api.go`, `main.go` | **escritos**, compilam, `go vet` limpo |
| `site/web/` (HTML, CSS, JS) | **escritos** |
| conferência de API contra MariaDB em contêiner | **feita** — a tabela está no `HISTORICO.md` |
| `guerra_site_chamado` na produção | **criada** — à mão, antes do deploy |
| deploy | **feito**, por `implanta_site.sh` — **ninguém foi derrubado** |
| as três rotas novas respondendo em produção | **conferido** — `401` sem sessão |
| **olhar a tela** | **FALTA** — não havia navegador na sessão |
| patch de cliente | **não há** — nada disto é cliente |

**Nenhum deploy roda SQL** (`RECEITAS.md` §13): tabela nova é sempre à mão, e
**antes** do deploy — o site sobe sem ela sem reclamar, porque o `AbreBanco` só
faz `Ping`, e a falha aparece na cara do primeiro jogador que apertar *Enviar
chamado*.

### O que só a tela decide

- O painel agora tem **seis** botões e duas dobras novas. Cabe no cartão de
  460px sem virar uma parede de botões?
- A linha de personagem (`nome` + `nível · mapa` de um lado, botão do outro)
  no celular: abaixo de 460px ela empilha, e isso não foi visto.
- O `<select>` do tipo de chamado desenha a lista com as cores do **sistema**,
  não da página. Há `select option { background: var(--carvao) }` para isso,
  mas o Firefox e o Safari tratam esse seletor de jeitos diferentes.
- O `<textarea>` com o contador de caracteres embaixo.

### O painel de leitura dos chamados — adiado por decisão

O dono pediu explicitamente: *"mais pra frente vou te pedir pra criar um painel
onde eu consiga ver esses tickets e fechá-los, mas por hora só deixe tudo pronto
salvando no banco, sem leitura mesmo"*. Não há rota que devolva chamado nenhum,
nem o próprio.

**O que já está preparado para ele**, e não vai exigir `ALTER TABLE`:

- a coluna `estado` (`aberto`/`andamento`/`fechado`), com `aberto` por padrão;
- a coluna `resposta` e a `fechado_em`, nulas;
- o índice `fila` (`estado`, `criado_em`), que é a consulta do painel: os
  abertos, mais antigos primeiro;
- `usuario` e `personagem` copiados na abertura em vez de um `JOIN` — nome de
  conta não muda, mas personagem se apaga, e um chamado que diga "o item sumiu
  do meu Ferreiro" perde o sentido se o Ferreiro não existir mais na hora de
  ler.

**O que ele vai precisar decidir**: como o dono se autentica (o `group_id` da
`login` já distingue GM, e o site nunca olhou para ele), e se a resposta volta
ao jogador pelo site ou por fora.

---

## 1z6. Os 47 itens de 2026-08-26 — só falta o deploy (2026-08-26)

A lista de 47 números do dono foi entregue **inteira**: 46 nas nove lojas do
Mercado Contemporâneo e a Caixa de Mantos Temporais (100100) no Zé do Caixão.
O que foi feito e por quê está no `HISTORICO.md`, seção *"Quarenta e seis itens
nas nove vitrines de Prontera"*. Aqui fica **só o que falta**.

**Conferido em jogo pelo dono em 2026-08-26**, no cliente local — as nove
vitrines e o Zé do Caixão.

**Patch `0009` no ar desde 2026-08-26**: 39 arquivos, 2,63 MB
(`itemInfo.lua`, `accessoryid.lub`, `accname.lub` e os 36 de arte). O
`publica_patch.sh --confere` fecha local e remoto. Todo jogador o recebe na
próxima vez que abrir o `Jogar.exe`.

### O que falta: uma coisa só

| passo | onde roda | estado |
|---|---|---|
| commit + push | Windows (esta máquina) | **feito** |
| patch de cliente | Windows | **feito** — `0009` |
| ver em jogo | cliente local | **feito** |
| **`ferramentas/implanta.sh`** | **Mac** | **FALTA** |

**O deploy não sai desta máquina** (`CLAUDE.md` §5): a chave daqui é `ragnarok`,
que só alcança `/var/www/patch`; o `atualiza_servidor.sh` responde *"precisa
rodar como root"*. Sai do Mac.

### O que o deploy leva

Cinco arquivos de servidor, todos já no `git`:

```
rathena/db/guerra/item_db.yml               5 itens novos (oitava leva)
rathena/db/guerra/item_combos.yml           4 conjuntos da Raposa Ilusional
rathena/db/guerra/item_db_lojas.yml         1753 itens a `Buy: 1`
rathena/db/re/item_db_equip.yml             17 `Name` sincronizados para PT
rathena/npc/guerra/mercado_contemporaneo.txt  46 linhas nas 9 lojas
rathena/npc/guerra/ze_do_caixao.txt         a Caixa de Mantos Temporais
```

O `implanta.sh` reinicia os quatro servidores sozinho, então **não há comando de
recarga a dar depois**. Se um dia for preciso aplicar sem reiniciar, a ordem é
**`@reloaditemdb` primeiro e `@reloadscript` depois** — invertido, o
`npc_parse_shop` descarta item que ainda não está em memória e a vitrine sobe
sem ele, calado (`CLAUDE.md` §5).

**Nada disto derruba jogador enquanto o deploy não roda:** o patch já entregou a
metade de cliente, e item que o servidor ainda não conhece simplesmente não
aparece na vitrine — não dá erro.

---

## 1z7. Os dois arcos de 2026-08-18 estão dez vezes leves (2026-08-26)

Achado ao calibrar o peso da oitava leva, e **não corrigido** de propósito.

O campo `Weight` do `item_db` é o **"Peso:" da tela vezes dez**, para arma e
para armadura igual. Medido em cinco testemunhas em que os dois lados são
conhecidos:

| id | tela (bRO) | `Weight` do vendor |
|---|---|---|
| 19311 | 80 | 800 |
| 22171 | 60 | 600 |
| 490381 | 10 | 100 |
| 19137 | 10 | 100 |
| 500005 | 130 | 1300 |

Os dois arcos da **quinta leva** de `db/guerra/item_db.yml` foram escritos com o
número da tela cru:

| id | item | tem hoje | devia ter |
|---|---|---|---|
| 700102 | Arco Experimental | `Weight: 150` | `1500` |
| 700080 | Arco Mágico | `Weight: 160` | `1600` |

**O comentário ao lado deles afirma o contrário**, e é o que fez o erro passar:
*"'Peso: 150' na tela ja e o valor do campo aqui — arma nao e em decimos como
armadura. Conferido contra os arcos vizinhos do vendor: o 700066 tem
`Weight: 1500` e a tela dele diz 1500."* A segunda frase é falsa: o 700066 **não
está no bRO**, e a descrição dele no `itemInfo.lua` deste cliente diz
**"Peso: 90"**, não 1500. É a regra 4.17 do outro lado — o comentário descrevia
uma conferência que não foi essa.

**Por que não foi corrigido nesta sessão:** os dois arcos estão à venda no
Senhor das Armas desde 2026-08-18, então há jogador que pode ter comprado. Subir
o peso de 15 para 150 muda o que ele carrega, e isso é decisão do dono, não
consequência de uma medição. O conserto é trocar dois números.

---

## 1z8. O `job_outfits.yml` é lido DUAS vezes, e isso dá 68 `[Error]` por subida (2026-08-26)

Apareceu ao ler o log da subida de 2026-08-26, e **não é desta sessão**: as
mesmas linhas estão na subida de 2026-08-22, a do estilo de corpo.

Em cada subida saem 34 mensagens do tipo

```
[ Error ] : Job Rune_Knight_2nd is already in the alternate outfit list.
             Occurred in file 'db/re/job_outfits.yml' on line 90 and column 6.
```

mais as 34 linhas `Occurred in file` que as acompanham — **68 no total**, e são
94% de todos os `[Error]` da subida (72).

### O 34 é a medição que aponta a causa

O `db/re/job_outfits.yml` tem **treze** blocos `- Jobs:` … `AlternateOutfits:`, e
cada bloco lista de 2 a 4 trabalhos. Somando os trabalhos dos treze blocos dá
**exatamente 34** — 4 do Rune Knight, 2 do Warlock, 4 do Ranger, 2 do Arch
Bishop, 4 do Mechanic, 2 do Guillotine Cross, 4 do Royal Guard e 2 de cada um
dos seis restantes.

E as mensagens saem **por trabalho na mesma proporção**: `Rune_Knight_2nd` sai 4
vezes, `Warlock_2nd` sai 2. Ou seja **o arquivo inteiro é processado uma segunda
vez**, e na segunda passada cada par (trabalho, visual) já está lá.

Isso é consistente com o código: o `alternate_outfits` é um vetor **por
trabalho** (`JobDatabase::parseBodyNode`, `src/map/pc.cpp:14253`), então dentro
de uma passada só não haveria repetição — o `Rune_Knight` e o `Rune_Knight2` são
ids diferentes, com vetores diferentes. Repetição só sai de uma segunda leitura
sem `job_db.clear()` no meio.

### O que provavelmente é, e a sonda

Nós ligamos o `db/re/job_outfits.yml` num `Footer: Imports:` que criamos no
`db/re/job_stats.yml` (`CLAUDE.md` §2). Se o `job_db` for carregado duas vezes na
subida — ou se houver um segundo caminho lendo aquele arquivo —, o import passa
duas vezes.

A sonda mais barata é um contador: um **`ShowWarning`** no topo do
`JobDatabase::parseBodyNode` (nunca `ShowInfo` — ele não chega ao arquivo de log,
`CLAUDE.md` §5) imprimindo quantas vezes o `loadingFinished()` roda. Se der dois,
o caminho é achar quem chama a segunda vez.

### Por que vale consertar, mesmo com o estilo de corpo funcionando

O visual alternativo **funciona** — conferido em jogo em 2026-08-22, nos dois
caminhos (`@bodystyle 4332` e o Cupom de Roupa na Estilista). O
`parseBodyNode` reclama e segue. O custo é outro: **68 linhas de `[Error]` por
subida soterrando erro de verdade**, que é exatamente a razão por que a §5 manda
procurar por `Unknown syntax` em vez de ler o fim do log.

---

## 1z9. O "Preso na conta" do Ninjaken (510064) não foi implementado (2026-08-26)

Divergência conhecida, registrada na própria entrada do item em
`db/guerra/item_db.yml`.

A descrição do bRO do Ninjaken começa com *"Preso na conta"*, e o jogador vai
ler isso na tela. **O item não está preso.** Não existe campo de `item_db` para
vínculo de conta: o único que há é `Flags: BindOnEquip`
(`doc/item_db.txt:242`), que prende ao **personagem** — outra coisa, e mais
apertada. No bRO o vínculo vem de quem **entrega** o item (`getitembound`), não
do banco.

Como a peça sai de vitrine pública a 1 zeny, não há o que prender: qualquer
personagem compra a sua. É a família da armadilha da Capa do Comandante
(`CLAUDE.md` §5) — descrição e `Script:` de revisões diferentes —, mas aqui a
divergência é **permissiva**, e não custa peça ao jogador como o
"Indestrutível" custava.

**A saída, se o dono quiser honrar a linha:** um `Trade:` com `NoDrop`,
`NoTrade`, `NoMail`, `NoAuction` e `NoGuildStorage`, que é o que mais se
aproxima de conta-vinculado sem ser personagem-vinculado. São cinco linhas na
entrada do item.

---

## 1z10. Os 21 itens de 2026-08-27 — falta ver em jogo, o patch e o deploy (2026-08-27)

A lista de 57 números do dono tinha **36 itens que já estavam à venda**; os **21
que faltavam entraram todos**, em oito das nove lojas do Mercado Contemporâneo.
O que foi feito e por quê está no `HISTORICO.md`, seção *"Vinte e um itens em
oito vitrines de Prontera"*. Aqui fica **só o que falta**.

**Conferido em jogo pelo dono em 2026-08-27**, no cliente local, nas oito
vitrines.

### O que falta: uma coisa só

| passo | onde roda | estado |
|---|---|---|
| ver em jogo (as 8 vitrines) | cliente local | **feito** |
| commit + push | Windows (esta máquina) | **feito** — `e864db7` |
| montar o patch de cliente | Windows | **feito** — `0011`, 25 arquivos, 2,53 MB |
| `ferramentas/publica_patch.sh` | Windows | **feito** — `0011` no ar |
| **`ferramentas/implanta.sh`** | **Mac** | **FALTA** |

**O patch já está no ar, e nada derruba jogador enquanto o deploy não roda:**
ele entregou a metade de cliente, e item que o servidor ainda não conhece
simplesmente não aparece na vitrine, sem erro. O `implanta.sh` reinicia os
quatro servidores sozinho.

### O que o patch leva — 25 arquivos

```
SystemEN/LuaFiles514/itemInfo.lua                     10 entradas novas,
                                                      + 18145 e 490029 reescritos,
                                                      + 490482 criado
data/sprite/<item>/{aramazd_revelation,europa_robe_j,
     illusion_shield_a,illusion_shield_b,auto_shield_a,
     arrogance_p_shoes}.{spr,act}                     12 arquivos
data/texture/<ui>/item/<os mesmos 6>.bmp               6 arquivos
data/texture/<ui>/collection/<os mesmos 6>.bmp         6 arquivos
```

**Três itens não precisam de arte no patch, e é de propósito.** O Arco Vigilante
(18145) já tinha os 4 arquivos no GRF de 2021, e a Ferramenta Mágica de Gelo
(490029) e o Pingente da Celine (490482) **pegaram emprestada** a arte de peças
que também já estão lá (`Ice_Stone_4th` e `Celine_Brooch`). Nos três, o que muda
é só a entrada do `itemInfo.lua`.

**O `--desde 2026-08-27` não foi usado, e não deve ser:** aquela varredura traria
junto o `signboardlist.lub` (que já foi no patch 0010, de madrugada), o
`savedata/` e um screenshot. A lista foi montada à mão, chamando
`monta_patch.monta()` de um script com os caminhos em `unicode` — os de sprite e
textura têm pasta coreana, que não sobrevive ao `argv` do console.

**Duas armadilhas desse caminho, para a próxima vez:**

- **O `ITEM` e o `UI` do `valida_visual.py` são `str` com bytes CP949, e no
  disco eles viraram o que a API ANSI desta máquina (cp1252) fez deles** —
  `¾ÆÀÌÅÛ` e `À¯ÀúÀÎÅÍÆäÀÌ½º`, que é o que o Explorer mostra. Para chegar ao
  nome Unicode de verdade, `decode('cp1252')`, **não** `decode('cp949')`.
- **Não envolver o `sys.stdout` num `codecs.getwriter` no script chamador**: o
  próprio `monta_patch.py` já o envolve. Dois wrappers empilhados fazem o de
  dentro receber `str` já codificado e tentar decodificá-lo em ascii — e a falha
  aparece **no meio do zip**, no primeiro nome coreano, deixando um `.parte`
  para trás.

A conferência de que os caminhos internos ficaram certos foi comparar as pastas
do zip com as do **patch 0009**, que os jogadores já aplicaram: os conjuntos são
idênticos.

### O que o deploy leva

```
rathena/db/guerra/item_db.yml                 3 itens novos (nona leva)
rathena/db/guerra/item_combos.yml             2 conjuntos espelhados
rathena/db/guerra/item_db_lojas.yml           1774 itens a `Buy: 1`
rathena/db/re/item_db_equip.yml               10 `Name` sincronizados para PT
rathena/npc/guerra/mercado_contemporaneo.txt  21 linhas em 8 lojas
ferramentas/instala_item.py                   3 receitas de cliente
```

O `instala_item.py` não é arquivo de servidor — vai no commit porque o
**gerador** é versionado e a saída (o `itemInfo.lua`) não, que é como o cliente
se reconstrói numa máquina nova.

O `implanta.sh` reinicia os quatro servidores sozinho — não há comando de
recarga a dar depois. Se um dia for preciso aplicar sem reiniciar, a ordem é
**`@reloaditemdb` primeiro e `@reloadscript` depois** (`CLAUDE.md` §5).

**O deploy não sai desta máquina**: a chave daqui é `ragnarok`, que só alcança
`/var/www/patch`. Sai do Mac.

### O que olhar em jogo, além de "o item está na lista"

Três peças desta rodada têm um jeito de falhar que a vitrine não mostra:

- **Arco Vigilante (18145)** — **equipar e olhar o desenho na mão.** A receita
  preserva o `ClassNum = 73` que a entrada já trazia; se ele tiver se perdido, o
  arco desenha outra coisa, sem erro nenhum (`CLAUDE.md` §5).
- **Ferramenta Mágica de Gelo da Geffenia (490029)** e **Pingente da Celine
  (490482)** — os dois usam arte **emprestada** de outra peça, por escolha do
  dono. O ícone é o da Ice Stone e o do Broche da Celine, respectivamente, e
  isso é o esperado, não defeito. O que se confere é que **não sai caixa modal**
  ao abrir o Acessorista.
- **Elmo Alado Dourado (19317)** — é `View: 1361`, o mesmo do Rune Helm do
  vendor. Vestir e ver se a cabeça desenha.

### Uma linha do Pingente da Celine é inerte neste cliente

O `Script:` do 490482 tem `bonus bSpl,3`, e **SPL não existe neste cliente**: é
uma das seis características de 4ª classe (POW, STA, WIS, SPL, CON, CRT), que
chegaram ao kRO em 2022 — o nosso é de 2021-11-03. Não há janela para elas e o
pacote não as leva.

A linha **está** na descrição, com a sigla, para que a conta de efeito feche com
o `item_db` (`CLAUDE.md` §5) e para que ela já faça sentido no dia em que o
cliente subir de versão. **Não é erro de tradução** — é bônus que o servidor
aplica e o cliente não sabe mostrar. Quem for revisar o texto daquele item vai
tropeçar nela; fica registrado aqui para não virar "conserto".

### E uma coisa pequena que o Arco Vigilante deixou para trás

O 18145 fecha um conjunto de três peças no `db/re/item_combos.yml` — com o
`Vigilante_Suits` (15176) e o `Vigilante_Bedge` (28441) —, e **a descrição nova
dele não cita esse conjunto**. Foi deliberado: as duas outras peças têm nome
**coreano** no `itemInfo.lua` deste cliente e não estão à venda em loja nenhuma,
então citá-las seria pôr coreano na tela do jogador.

O conjunto **continua valendo** — quem trouxer as três peças de fora recebe o
bônus. Se um dia as duas ganharem nome em português (mesma receita do
`instala_item.py`, e a arte delas precisa ser conferida antes), vale acrescentar
as duas linhas à descrição do arco.

---

## 2. Itens com `# TODO` — quatro efeitos e oito conjuntos

Placeholders que entraram sem bônus. Cada `# TODO` no `db/guerra/item_db.yml`
cita a linha em português que ficou de fora.

| item | o que falta | por quê |
|---|---|---|
| 28247 Espingarda | "Mantém [Espalhar Dano] ativo" | não há `bonus` que mantenha habilidade ligada, **e** "Espalhar Dano" não existe na tabela de habilidades do bRO |
| 510155 Ceuci | +11: remover Hipotermia/Cristalização ao apanhar de magia | `bonus3 bAutoSpellWhenHit` **conjura**, não **remove** status |
| 400687 Garra | +11: 10% de infligir Medo ao apanhar | idem |
| 15371, 28572, 400687, 510155 | os conjuntos | exigem a outra peça, que em geral nem está no servidor |

Os três primeiros exigiriam código em `src/custom/`, ou seja **recompilar**.

**Uma exceção é viável hoje:** o conjunto do Broche da Celine (28572) com a Luva
dos Espíritos Malignos (2980) — as duas estão no mesmo mercado, no Acessorista.
O Laço da Celine (18849) também já está na loja, no Chapeleiro.

**O Ceuci (510155) é permanente, não provisório:** é exclusivo do bRO, folclore
brasileiro, nunca existiu no kRO.

> **Armadilha para o dia da atualização do rAthena:** esses IDs estão *fora* da
> nossa faixa 30000-30999, e o `Footer: Imports:` faz o nosso arquivo ser lido
> **depois** do `db/re/item_db.yml`. Se o rAthena um dia trouxer esses itens de
> verdade, as nossas entradas vazias **venceriam a versão boa, caladas.**
> Conferir esta seção antes de qualquer outra coisa ao atualizar o vendor.

---

## 3. EM ANDAMENTO — diálogo dos NPCs do rAthena

**Onde parou em 2026-08-04.** Esta é a única frente da tradução que não está
fechada, e é a maior: **19.260 falas**, das quais 10.903 distintas.

| grupo | feito | | o que é |
|---|---|---|---|
| `cidades` | 715/722 | 99% | Prontera e Izlude |
| `pvp` | 202/222 | 91% | `npc/other/pvp.txt` |
| `campal` | 904/1055 | 86% | KVM, Flavius, Tierra |
| `kafra` | 486/569 | 85% | uma função serve todas as cidades |
| `servico` | 714/926 | 77% | forja, refinador, estalagem |
| `guerra` | 968/1437 | 67% | 20 feudos + WoE:SE |
| `novico` | 14/322 | 4% | **não começou** |
| `classe1` | 13/1518 | 1% | **não começou** |
| `classe2` | 235/12489 | 2% | **não começou** |
| `jitterbug` | 1073/2406 | 45% | Sonho Sombrio — **começado, NÃO aplicado** |
| `brasilis` | 1501/1625 | 92% | Brasilis — **fechado e aplicado** em 2026-09-07 |
| `izlude` | 2333/30236 | 8% | Izlude, a cidade de chegada — o **recorte** (serviços + missões) **fechado e aplicado** em 2026-09-26; os 92% são cadeias de outros lugares nos mesmos arquivos, e não dívida |

**Izlude — o que ficou aberto em 2026-09-26** (ver `ferramentas/LEIAME.md`,
grupo `izlude`):

- **Falta ver no jogo.** Nada foi carregado ainda: `@reloadscript`, e olhar o
  console do map-server. O que merece o primeiro clique: o Gerente de
  Assistentes (47,170) — o nome da guilda tem de sair "Espadachim", e não vazio
  (é a chave de `ARQUITETURA.md` §4) —, a Hipnotizadora nos dois ramos
  (Atributos e Habilidades) e o Oficial de Canal (122,105).
- **A Academia Criatura** (`npc/re/jobs/novice/academy.txt`, ~2.500 falas, 22
  NPCs em Izlude) — diálogo **e** nome ficaram para depois, por decisão do dono.
  Nome e diálogo entram juntos: os nomes do bRO são quase todos outros
  (Capitão Chobber, Bartolomeu, Casamenteira Meire, Zé Sentadinho…), e trocar
  só o nome flutuante desencontra do cabeçalho `[Captain Carocc]`. O
  `navi_npc_br.lub` já está lido; a tabela de coordenadas está no histórico.
- **Bonne, Red e Cebalis** são Paula, Dan e Rami no bRO. Continuam com o nome
  do vendor porque o `cidades.cat` os manteve nos cabeçalhos. Trocar exige
  mexer nos dois lugares juntos.
- **O ordinal do menu dos Assistentes ("1st", "2nd"…)** e o plural do vendedor
  de poções continuam em inglês — vêm de `F_GetNumSuffix`/`F_InsertPlural`,
  funções globais que o catálogo não alcança.
- **"Irmandade"** para o sistema de *clan* é escolha nossa, sem tabela. Se o
  bRO aparecer com outro nome, trocar no `izlude.cat`.

**As instâncias entraram na frente em 2026-08-09**, com um desenho próprio:
**um grupo por instância**, não um grupo `instancias` único — porque só se
aplica grupo inteiro, e as 16 juntas dão 9.518 pares com distribuição muito
torta. Uma por vez, cada uma fecha e entra em jogo sozinha.

**Quinze das dezesseis fecharam e estão aplicadas** na mesma data: `magoas`,
`bakonawa`, `orcs`, `polvo`, `porings`, `hospital`, `sarah`, `brinquedos`,
`fenda`, `vermes`, `glastheim`, `fenrir`, `demonio`, `charleston` e
`crescente`. Ver `HISTORICO.md`, "Quatorze instâncias e a Fenda Dimensional em
português".

**Um décimo-sétimo grupo entrou em 2026-08-12: `monarca`**
(`npc/re/instances/FridayDungeon.txt`, o Túmulo do Monarca), **fechado e
aplicado** — 188 de 205, os 17 restantes em branco de propósito, todos
técnicos. Ele não é uma das dezesseis da Ordem: entrou junto com a abertura da
instância, e o `--estado` marca **91,7%** porque conta os brancos como não
feitos. Ver `CLAUDE.md` §4.12, segundo travessão.

**Sobrou uma, a maior, e ela está pela metade:**

| grupo | pares | distintos traduzidos | distintos a traduzir |
|---|---|---|---|
| `jitterbug` | 2.406 | 418 | **835** |

Sonho Sombrio, `npc/re/instances/NightmarishJitterbug.txt`. O catálogo está
extraído e em dia; 418 dos 1.253 textos distintos foram preenchidos em
2026-08-09, do começo do roteiro até o encontro com a Lagi.

> **O grupo NÃO foi aplicado, e não deve ser até fechar.** Meia instância em
> português é exatamente o que a regra de "só aplicar grupo inteiro" existe
> para evitar. O arquivo do rAthena continua 100% em inglês, e o `.cat` é a
> única coisa que mudou — reverter é `git checkout` de um arquivo só.

Como retomar: `preenche_catalogo.py --pendentes jitterbug` lista **só** o que
ainda está vazio e renumera sozinho, então é só continuar. O ciclo, as travas
e as convenções fixadas estão no `HISTORICO.md` da mesma data e no `CLAUDE.md`
§4.12/§4.13; o `--estado` mede.

Os três de baixo são as quests de mudança de classe — 88% do volume que resta,
e o que o dono do projeto pediu explicitamente por nostalgia. O pouco que
aparece traduzido neles **vazou do glossário** (`Cancelar`, `Sim`, `Não`), não
foi trabalho dirigido.

**Eles NÃO estão aplicados nos arquivos**, e isso é deliberado: um
`--aplicar tudo` chegou a tocar 17 arquivos a ~2% e foi revertido. Arquivo quase
todo em inglês com uma frase solta em português no meio é pior que arquivo em
inglês. Aplicar só quando o grupo estiver inteiro.

### Como retomar

```
python ferramentas/traduz_npcs.py --estado          # onde está cada grupo
python ferramentas/traduz_npcs.py --extrair classe2 # se o vendor mudou
# traduzir: acrescentar pares em npc/guerra/traducao/glossario.cat
python ferramentas/traduz_npcs.py --preencher --forcar
python ferramentas/traduz_npcs.py --aplicar classe2
```

O `ferramentas/LEIAME.md` tem o detalhe das travas e do formato. Duas regras que não estão
óbvias no código:

1. **Nome de habilidade, item, mapa e classe sai da tabela do bRO que já está
   no cliente**, não da cabeça — `skillinfolist.lub`, `mapnametable.txt`,
   `map_msg_por.conf` (550+). Cinco nomes tiveram de ser corrigidos por eu ter
   traduzido de memória.
2. **Traduzir por texto distinto, não por ocorrência.** 43% é repetição.

### O que também ficou pendente

- **Nomes de NPC — feito em Brasilis, aberto no resto.** É a parte com risco
  real: no rAthena o nome exibido faz parte do identificador único, e
  `duplicate()`, `enablenpc` e `donpcevent` de outros arquivos referenciam por
  ele. Renomear exige construir a tabela nome-antigo → nome-novo e reescrever
  toda referência do `npc/` — errar faz NPC sumir do mapa, e o erro só aparece
  no jogo. Os nomes em português existem no `navi_npc_br.lub` do GRF do bRO,
  por mapa e coordenada.

  **Em 2026-09-07 isso foi feito para os 30 NPCs de Brasilis**, e o caminho
  ficou provado: ler o `navi_npc_br.lub` por mapa e coordenada, varrer `npc/`,
  `db/` e `conf/` atrás de referência externa (lá deu **zero**), e gravar a
  tabela numa ferramenta própria — `ferramentas/renomeia_npcs_brasilis.py` —
  porque restaurar do `.INGLES` apaga os nomes calado. Ver `ARQUITETURA.md`
  §4. **O que empurrou foi a necessidade, e não a coragem:** o bRO renomeia
  três personagens de Brasilis, então o diálogo traduzido já os chamava de
  Paulão, Jurema e Carmen. Nas outras cidades esse empurrão pode não existir,
  e aí o custo/benefício é outro.

  **Em 2026-09-26, Izlude**, por pedido do dono — `renomeia_npcs_izlude.py`,
  334 trocas. Lá a varredura de referência externa **não** deu zero: três NPCs
  nossos citam nome do vendor, e as chaves foram feitas específicas de Izlude
  para não alcançá-los. Ver `ferramentas/LEIAME.md`.
- **`guerra` parado em 67%** não é por falta de tempo: os 469 que faltam são
  fragmentos de frase quebrada em várias linhas de `mes` do WoE:SE, que
  dependem do vizinho para ficar natural. Fechar exige olhar bloco a bloco, não
  string a string.

---

## 4. O manto cosmético — o teto de 120 do cliente, e 31 slots até acabar

Aberto em 2026-08-05. A ferramenta que faltava foi escrita em 2026-08-09, e no
mesmo dia a medição em tela mostrou que **o problema não era o que se pensava**.
O relato completo está no `HISTORICO.md`, seção da rodada de 2026-08-09.

| camada | chapéu | manto | estado |
|---|---|---|---|
| nome e descrição | `itemInfo.lua` | igual | — |
| slot de visual | `accessoryid.lub` + `accname.lub` | `spriterobeid.lub` + `spriterobename.lub` | resolvido |
| ferramenta do slot | `estende_accessoryid.py` | `estende_robeid.py` | resolvido |
| arquivos de arte | 4 de item + 4 de cabeça | 4 de item + sprite de manto **por classe** | resolvido |
| ferramenta da arte | `instala_visual.py` | `instala_manto.py` | resolvido |
| **teto de slot** | 2192 → estendível | **120, e não estende** | **em aberto** |

### 4a. O teto de 120 — o que está de fato aberto

**Este cliente não desenha manto com slot acima de 120.** Não é a tabela: ela
foi levada a 158 entradas contíguas, o cliente a leu (conferido pelo horário de
acesso do `.lub`) e nada mudou. As outras explicações caíram uma a uma —
`CLAUDE.md` §5 tem a lista.

A saída de hoje é **reaproveitar slot morto**: dos 120 que o cliente aceita, 40
não têm arte nenhuma neste cliente e já não desenhavam nada. Nove foram usados
em 2026-08-09 e mais dois em 2026-08-16 (as duas capas de **status** do
Capeiro — o teto não pergunta se a capa é cosmética). **Sobram 28.**

**O conserto de verdade é patch de exe**, e não foi feito. A busca pela
constante foi tentada e abandonada: sem desmontador, varredura de bytes em
volta da referência a `ReqRobSprName` (arquivo `0x008278ca` no
`Ragexe_unpacked.exe`) só devolve `cmp` que não são instrução. Quem for tentar
começa por ali, e com desmontador de verdade. O prêmio são os outros 138 slots
que o bRO conhece — e, com eles, a varredura abaixo.

### 4b. O `varre_cosmeticos.py` ainda não classifica manto como `curavel`

Ele se recusava a isso porque a cura não existia. Agora existe, mas é **cura de
estoque limitado**: cada manto novo queima um dos 31 slots restantes. Prometer
"curável" para 45 mantos quando só cabem 31 é o mesmo erro de prometer cura que
não há como cumprir — então a mudança certa **depende do patch de exe**, ou de
o script passar a contar o estoque.

Nada disso é bloqueio: manto pedido item por item continua entrando pelo
caminho de sempre, que é o que as rodadas de 2026-08-08 e 2026-08-09 fizeram.

### Duas confusões que continuam valendo

**Não confundir com as "capas" que já funcionam.** 420010 (Aura da Escuridão) e
420047 (Capa de Cavaleiro) estão no Retoqueiro e desenham normalmente — elas são
`Costume_Head_Low`, não `Costume_Garment`. O nome engana; quem manda é o
`Locations:` do `item_db`.

**Nem toda peça de `Costume_Garment` desenha manto.** A Aura Nevada (480097),
no Manteleiro, não tem `View`: ela é um `hateffect` no `Script` do item, efeito
de tela. Item assim não precisa de arte de manto nenhuma, e procurar a arte que
"falta" nele é perder tempo.

---

## 4b. NPC sentado no sofá — o desenho está pronto, falta uma prova

Aberto em 2026-08-11, a pedido do dono: pôr personagens sentados no sofá da
alcova norte do Centro da Ordem (`auction_01 179.5,84.0`). Não é para agora —
fica registrado para quando for, porque **a parte cara já foi medida**.

### O desenho, e ele é uma divisão limpa entre cliente e servidor

| metade | onde | o quê |
|---|---|---|
| **altura** | override de `.gat` em `cliente\data\` | levanta a célula, e com ela a entidade desenhada nela |
| **bloqueio** | `setwall` no `centro_da_ordem.txt` | fecha a pegada do móvel do lado do servidor |

**Só as ALTURAS podem entrar no `.gat` do cliente — nunca o tipo da célula.**
O `.gat` é o arquivo de onde o *cliente* tira as duas coisas, e o servidor lê o
`map_cache.dat`, que guarda **só o tipo**, não as alturas. Então mexer em altura
é invisível para o servidor, e mexer em tipo faz as duas metades divergirem em
silêncio — a mesma razão pela qual bloqueio é `setwall` e não `setcell`
(`CLAUDE.md` §4.15).

**O NPC não precisa da célula andável.** NPC nasce e é clicável em célula
bloqueada — então dá para fechar a pegada inteira do sofá e pôr os NPCs em cima
mesmo assim. Deixar as células de assento andáveis só é preciso se a ideia for
o **jogador** poder subir no sofá também; aí ele sobe de verdade, porque o
cliente vai deixar.

### Os números já estão medidos

- O assento (`Object001` do `sofa_01.rsm`) tem o topo a **9,62 unidades** da
  base do modelo.
- O chão em `179,84` está em **4,0** no `.gat`.
- Em RO **mais negativo é mais alto**, então a célula de assento iria para
  cerca de **−5,6**. Isso é praticamente o pedestal da fonte (−5,0): o valor
  está no vocabulário do próprio mapa.
- As células de assento são as **duas que o dono já tinha nomeado**: `179,84` e
  `180,84` caem no meio do sofá (que cobre `x176,7..182,2`), com os braços em
  `x177` e `x182`.

### O que falta provar, e a sonda é de graça

**Que o cliente tira a altura da ENTIDADE do `.gat`, e não do `.gnd`.** Offline
dá para mostrar que são camadas separadas — neste mesmo mapa **277 células têm
`.gat` e `.gnd` discordando, 132 delas andáveis** —, mas isso não é prova de
efeito, que é a regra de sempre.

A sonda não custa arquivo nenhum, porque a Gravity já deixou o caso pronto:

```
@warp auction_01 20,52
```

Ali o `.gat` diz **−7,1** e o `.gnd` diz **4,0** — 11 unidades, mais de duas
células, e a célula é plana nos quatro cantos (não é média de rampa). Se o
personagem aparecer **flutuando acima do piso desenhado**, o cliente usa o
`.gat` e o desenho acima funciona inteiro. Se ele pisar no chão, a altura vem do
`.gnd` e o caminho é outro.

A célula fica no **bloco oeste**, que está selado — só se chega por `@warp`, e
sair é `@warp` de volta. Não há nada a desfazer.

### Duas ressalvas para quando for feito

1. **O sprite vai ficar EM PÉ, não sentado.** Não há sprite de NPC sentado neste
   cliente — varrido o `npcidentity.lub` inteiro, **zero** entradas com `SIT`,
   `CHAIR` ou `THRONE`. O efeito é "de pé na altura do assento", que da câmera
   isométrica costuma ler como sentado se a altura estiver certa; afundar um
   pouco o valor é o ajuste de sempre, e é ajuste de tela.
2. **Vira o SEGUNDO arquivo de cliente fora do git** para este mapa (o `.rsw` já
   é o primeiro). Cliente novo perde os dois, calados. E o `edita_mapa.py` hoje
   diz por escrito que **não toca o `.gat`** — então isso é capacidade nova na
   ferramenta, e precisa nascer com receita versionada como o resto.

---

## 4c. O Warper virou cópia nossa, e não foi podado

Aberto em 2026-08-08. Para mover o par de Alberta (chegada `28,234` → `117,57`,
NPC `28,240` → `105,63`) foi preciso **forkar** o `npc/custom/warper.txt` para
`npc/guerra/teletransportadora.txt`: o destino de cada cidade é um
`Go("mapa",x,y)` **dentro** do corpo do script, e nenhum comando alcança isso de
outro arquivo. A posição do NPC sairia com `movenpc`; a chegada, não.

A linha do arquivo do rAthena está **comentada** no `scripts_guerra.conf` — os
dois não podem subir juntos, porque os nomes de NPC batem.

**Duas consequências:**

1. **A cópia não acompanha o upstream.** Correção que o rAthena fizer no
   warper.txt tem de ser trazida à mão. O diff é barato enquanto a diferença
   forem as três linhas de Alberta, e é por isso que elas estão listadas uma a
   uma no cabeçalho da cópia.
2. **A poda do §1d agora tem onde ser feita.** Aquela seção pedia "cópia nossa
   em `npc/guerra/`" como pré-requisito para tirar do menu os mapas que este
   cliente não tem. A cópia existe; a poda **não foi feita**. Todo destino de
   Instância continua suspeito.

---

## 5. Antes de expor o servidor à rede

### 1. Conta interserver `s1` / `p1` — RESOLVIDO no Linux em 2026-08-15

O `ferramentas/configura_servidor.sh` gera credencial própria e grava nos dois
lados (banco com a senha hasheada, `conf/import/` com ela em claro). Duas coisas
que o caminho ensinou e que estão no `CLAUDE.md` §5: a senha tem **teto de 23
caracteres** (`char_logif.cpp:826` copia 24 bytes e trunca calado), e com MD5
ligado ela precisa ir **hasheada** para o banco.

**Continua valendo para o HML (Windows)**, que ainda usa `s1`/`p1`. O texto
abaixo é o registro do porquê.

### 1b. O registro original

**O que é:** é com essa conta que o char-server e o map-server se autenticam no
login-server. Não é conta de jogador — é credencial de serviço. Está no padrão
do rAthena, que é público, e o próprio servidor reclama no boot:

```
[Warning]: Using the default user/password s1/p1 is NOT RECOMMENDED.
```

**Risco:** quem alcançar a porta 6900 pode se passar por um char-server e
conversar com o login-server.

**Como resolver** — três lugares, e os três têm que casar, senão os servidores
param de se enxergar:

1. Tabela `login` do schema `ragnarok`: a linha com `account_id = 1`, `sex = 'S'`
   (o `S` marca "server", não é personagem).
2. `rathena/conf/import/char_conf.txt` → `userid` e `passwd`.
3. `rathena/conf/import/map_conf.txt` → `userid` e `passwd`.

Fazer com os servidores parados. Depois subir e confirmar no log do login-server
que aparece `Authentication accepted` com o novo nome.

### 2. Voltar `new_account` para `no`

**Onde:** `rathena/conf/import/login_conf.txt`.

**O que é:** com `yes`, digitar `nome_M` na tela de login **cria a conta na
hora**, sem e-mail, sem validação, sem nada. Foi ligado só para o teste do Marco
Zero, quando ainda não havia painel de registro.

**Risco:** qualquer pessoa cria contas ilimitadas. É vetor de spam e de burlar
banimento por conta.

**Como resolver:** trocar para `no` assim que existir um caminho próprio de
registro — provavelmente o backend em Go.

### 3. Senhas de jogador — RESOLVIDO em 2026-08-14

Ligado o `use_MD5_passwords: yes` por `conf/guerra/login_guerra.txt`, e as
contas existentes convertidas. Ver `HISTORICO.md`, "A senha deixa de ser texto
puro", e `IMPLANTACAO.md` Etapa 1.

**O que continua em aberto:** MD5 é sem salt e fraco pelos padrões de hoje —
incomparavelmente melhor que texto puro, e é o que o emulador oferece.
Melhorar mexe em `src/` e é decisão para junto do backend em Go, que é quem
deveria tratar autenticação de verdade.

### 4. Pôr senha no `root` do MariaDB

**Situação:** o `root` do MariaDB local aceita conexão **sem senha**.

**Mitigação que já existe:** o rAthena *não* usa root. Criamos o usuário
`ragnarok`, com permissão apenas nos schemas `ragnarok` e `ragnarok_log` —
então um bug de SQL injection num script custom não alcança o resto do banco.

**Risco que sobra:** qualquer processo rodando na máquina abre o banco como root.

### 5. A conta de teste `teste`

Criada para o Marco Zero: senha trivial e `group_id 99`, que é **GM completo**.
Antes de abrir o servidor: apagar, ou trocar a senha e baixar o `group_id`.

### 6. O documento do cadastro NÃO é verificado — aberto em 2026-08-15

**Estado de hoje: o site aceita qualquer CPF válido em formato e qualquer
celular bem formado, sem provar que pertencem a quem se cadastrou.** O modo é
`SITE_VERIFICACAO=nenhuma` (`/etc/guerra/site.env`), escolhido de propósito para
o beta subir no mesmo dia.

**O que já funciona apesar disso:** o hash do documento é gravado desde o
primeiro cadastro, então cada documento só serve uma vez, e o limite vale
retroativamente quando a verificação for ligada. Há também teto de 10 tentativas
por hora por IP.

**O que não funciona:** nada impede a mesma pessoa de usar dez CPFs gerados. O
dígito verificador é conta pública e gerador de CPF válido se acha em qualquer
lugar — como barreira, ele segura engano de digitação e mais nada. Quem barra é
o celular, porque número custa dinheiro.

**Como fechar** — é uma linha de configuração, não um trabalho:

```
SITE_VERIFICACAO=penelope
SITE_PENELOPE_URL=<endpoint>
SITE_PENELOPE_TOKEN=<token>
```

O endpoint recebe `POST {"destino": "5511912345678", "mensagem": "..."}`. O
código de 6 dígitos, o prazo de 10 minutos e o teto de 5 tentativas já estão
escritos (`site/verificacao.go`). Falta só o endereço do serviço, que é o
Penelope Chatbot do dono — decidido em 2026-08-14 por ser custo marginal zero e
entregar melhor que SMS no Brasil (não há SMS gratuito confiável).

**Uma alternativa mais barata se o beta crescer antes disso:** um código de
convite compartilhado com os testadores fecha a porta para a internet inteira e
custa ~20 linhas. Não substitui a verificação — é gambiarra de janela.

### 7. O roadmap de segurança do beta — anotado, sem banda por enquanto

Levantado pelo dono em **2026-08-14**, ao desenhar o backup. **Nenhum destes
bloqueia o beta**; estão aqui para não serem redescobertos, e a ordem abaixo é
de dano esperado, não de dificuldade.

**Duplicação de item por sessão concorrente.** É o desastre nº 1 de servidor de
RO, e o mecanismo é sempre o mesmo: duas sessões do mesmo personagem vivas ao
mesmo tempo, com o char-server gravando o inventário de uma por cima da outra.
Costuma ser explorado por desconexão forçada no instante certo (troca,
armazém, carrinho). Vale ler o que o rAthena já oferece antes de escrever
qualquer coisa. **É este o item que justifica a retenção longa de `picklog`**:
quando acontece, o conserto certo é cirúrgico — desfazer o que a log mostra —,
e não restaurar o banco inteiro, que puniria quem não teve culpa.

**Força bruta na tela de login.** Hoje não há limite de tentativa por IP. Com o
MD5 ligado (Etapa 1 da implantação) o vazamento do banco ficou menos grave, mas
a porta 6900 continua aceitando tentativa ilimitada.

**Verificador e assinatura de pacote, contra bot.** O `PACKET_OBFUSCATION` está
ligado, mas com as **chaves padrão do rAthena, que são públicas** — ou seja, não
atrapalha ninguém que queira escrever bot (ver `IMPLANTACAO.md` §8). Trocar as
chaves exige que cliente e servidor combinem, isto é, mexer no exe: é trabalho
de verdade e entra junto com o instalador do patch.

**DDoS.** Sem resposta hoje, e é o único da lista que **não se resolve dentro da
máquina** — depende de quem está na frente dela (proxy, provedor). Entender as
alternativas mais para frente.

---

## 5b. O cliente não tem build reproduzível

> **O INSTALADOR FOI FEITO em 2026-08-16** — `ferramentas/monta_cliente.py`,
> `ferramentas/publica_cliente.sh` e o modo de instalação do `Jogar.exe`, com a
> base hospedada em `cdn.filiponegrao.com.br` (DigitalOcean Spaces). A receita
> está no `RECEITAS.md` §12 e o porquê no `HISTORICO.md`. O que **continua
> aberto** é o item 1 da lista do fim desta seção: o empacotador embala o
> cliente **desta máquina**, e não sabe reconstruí-lo do zero.
>
> Três coisas que a seção pedia e que foram atendidas: o pacote leva os dois
> XML apontados para produção, leva a `AI_sakray\`, e leva o `itemInfo.lua`
> (que não está dentro de `data\`). A varredura fechou em 19.866 de 19.904
> arquivos, com os 38 restantes classificados um a um.

O que segue é o levantamento original de 2026-08-12, mantido porque a medição
e o raciocínio continuam valendo para quem for mexer no pacote.

> **O PATCH, que era a outra metade disto, FOI FEITO em 2026-08-15.** O
> `Jogar.exe` (`patcher/`), o gerador (`ferramentas/monta_patch.py`) e o
> publicador (`ferramentas/publica_patch.sh`) estão de pé e testados ponta a
> ponta; o ciclo está em `RECEITAS.md` §11. O que segue aberto aqui é só o
> **primeiro download**: empacotar os 4,9 GB de um jeito reproduzível.
> Duas consequências para quem for empacotar:
>
> - o pacote leva o `Jogar.exe` e o `Jogar.ini` na raiz, e o atalho
>   do jogador aponta para o Atualizador — não para o `GuerraDoEmperium.exe`;
> - **o pacote não precisa mais ser refeito a cada mudança.** Ele pode ficar
>   parado numa versão conhecida: quem baixar hoje recebe todos os patches
>   publicados desde então, na primeira abertura. Isso muda a economia do
>   problema — o que era "reempacotar 4,9 GB toda semana" virou "reempacotar
>   quando o acúmulo de patches ficar grande demais".

### As ferramentas NÃO entram no instalador

Foi a pergunta que abriu o assunto ("o instalador teria que incluir esses
passos?"), e a resposta é **não**: `completa_iteminfo.py`, `instala_visual.py`,
`estende_accessoryid.py` e as irmãs são **build**, não instalação. Três motivos,
e o primeiro sozinho decide:

1. **A fonte delas é a instalação do bRO desta máquina** — `C:\Program Files
   (x86)\Gravity Interactive, Inc\Ragnarok Brazil\`. O jogador não tem, e não
   vai ter.
2. Precisam de Python 2.7.
3. São determinísticas e idempotentes: rodar aqui uma vez e empacotar a saída é
   **exatamente equivalente** a rodar na máquina dele.

**Elas produzem arquivos; o instalador entrega os arquivos.**

### As três peças, e a que se esquece

Medido em 2026-08-12: o `C:\GuerraDoEmperium\cliente\` tem **4,9 GB em 20.044
arquivos**.

| peça | tamanho | o que é |
|---|---|---|
| `data.grf` + exe + `BGM\` na raiz | ~3,1 GB | o kRO 2021-11-03 e o exe patchado |
| **`cliente\data\`** | **720 MB, 19.077 arquivos** | **o override — tudo que é nosso** |
| `SystemEN\LuaFiles514\itemInfo.lua` | 22,7 MB | nome, descrição e ícone de item |

**A armadilha é que esquecer as duas últimas não quebra nada visível.** O
`DataFolderFirst` faz o disco vencer o GRF; sem a pasta `data\` o cliente
**abre, loga e joga** — só que chapéu não desenha, o texto volta ao coreano de
2021 e item aparece sem nome. Zero erro, zero log. É a mesma falha calada que o
`CLAUDE.md` §5 e o `ARQUITETURA.md` §4 documentam item por item.

E o `itemInfo.lua` **não está dentro de `data\`** — é outra pasta. Quem
empacotar "o GRF mais a pasta data" perde ele, e **todo item fica sem nome na
loja**.

O `cliente\data\` não é de uma rodada só: foi acumulado dia a dia desde
2026-07-30, com picos em 09-08 (6.154 arquivos), 08-08 (2.929) e 05-08 (2.544).
Não há como reconstituí-lo "de memória".

### 711 MB do pacote são lixo

**65 arquivos de backup**, deixados pelas próprias ferramentas — e **28 deles
são cópias do `itemInfo.lua`** em `SystemEN\LuaFiles514\`, 627 MB só nisso.
Somam-se backups do exe na raiz (58 MB) e do `System\` (21 MB).

Primeiro filtro do instalador, antes de qualquer compressão: excluir `*BACKUP*`,
`*.ORIGINAL*`, `*.original` e `*.INGLES`. Corta 14% do pacote.

### O problema de verdade que o instalador revela

**Hoje não existe build reproduzível do cliente.** O repositório tem as
ferramentas, e a documentação repete "cliente novo perde isso, calado" em pelo
menos oito lugares (`ARQUITETURA.md` §382, `CATALOGO-VISUAIS.md` ×3,
`CLAUDE.md` §5, `HISTORICO.md` ×3, `RECEITAS.md`, e a §1 deste arquivo) — mas
**não existe uma lista única** dizendo o que rodar, em que ordem, para sair de
um kRO limpo e chegar no nosso cliente.

O **exe é o caso extremo**: `GuerraDoEmperium.exe` é o Ragexe desempacotado do
NEMO, patchado. Sem NEMO e sem a lista de patches aplicados, ele é
irreproduzível — e é o único arquivo do conjunto do qual não há gerador
versionado.

**Se o instalador for feito só empacotando a pasta, ele vira a única cópia do
cliente**, e as ferramentas apodrecem sem ninguém notar — até o dia em que uma
delas precisar rodar de novo.

### Por onde começar, quando for a hora

1. Escrever a lista do que o cliente é feito — de preferência como
   `ferramentas/monta_cliente.py`, que rode a sequência inteira do zero, e uma
   seção nova no `RECEITAS.md` consolidando as oito menções espalhadas. **O
   instalador passa a ser a SAÍDA desse script**, não um pacote que ninguém
   sabe refazer.
2. ~~Resolver o exe: ou registrar a lista de patches do NEMO, ou aceitar por
   escrito que ele é binário de origem única e fazer cópia fria dele.~~
   **FEITO em 2026-08-14:** o `GuerraDoEmperium.epi`, ao lado do exe, é o perfil
   do NEMO e traz os nomes dos patches em texto legível. A lista está no
   `REFERENCIA.md`. Continua valendo a cópia fria do binário — a lista diz
   **quais** patches, não com que parâmetros cada um foi aplicado.
3. Só então empacotar. **E o pacote leva o `data\sclientinfo.xml` e o
   `data\clientinfo.xml` já apontados para a produção** — os dois, pelo motivo
   do `CLAUDE.md` §5.
4. **O pacote leva também a pasta `AI_sakray\`**, criada em 2026-08-15 como
   cópia de `AI\` (com o `USER_AI` dentro). Sem ela, criar homúnculo ou
   mercenário devolve caixa de erro de Lua — ver `CLAUDE.md` §5. É pasta fora
   do git, como o resto do cliente: quem empacotar tem de lembrar dela.

**Já existe um `PatchClient\`** na raiz do cliente (30 `.bmp`, 2,5 MB) — é o
skin do patcher do próprio kRO. ~~Se a ideia for patch incremental depois do
primeiro install, o esqueleto está lá.~~ **O patch incremental foi feito em
2026-08-15 sem usar esse skin** — o Atualizador desenha a própria janela, com a
arte do site. Os `.bmp` continuam lá se um dia entrar o painel de notícias.

---

## 5c. Os QUATRO servidores na produção — e os apontamentos que sobraram (2026-08-14)

**São quatro servidores, não três** (`CLAUDE.md` §3), e a produção só está
inteira quando os quatro estão no ar **e alcançáveis de fora**. Hoje três estão;
o quarto não. E o cliente aponta para o servidor a partir de **mais de um
arquivo** — o login foi só o primeiro.

### O placar, medido de fora em 2026-08-14

| peça | porta | quem aponta | estado |
|---|---|---|---|
| login | 6900 | **cliente**: `data\sclientinfo.xml` (e o `clientinfo.xml` junto) | ✅ apontado e conectando |
| char | 6121 | **servidor** anuncia (`char_ip`) | ✅ provado na captura — nada a fazer no cliente |
| map | 5121 | **servidor** anuncia (`map_ip`) | ✅ provado na captura |
| **web** | **8888** | **cliente**: `ExternalSettings_*.lub` | ❌ **porta fechada na produção, e o `.lub` ainda diz `127.0.0.1`** |

As três primeiras foram confirmadas pela captura de conexões do primeiro login
(`HISTORICO.md`, Etapa 2). A quarta apareceu na mesma captura, do lado errado:

```
127.0.0.1:8888  SynSent
```

E `connect` para `138.197.155.31:8888`, de fora, **estoura o tempo** — a porta
não está exposta. Não dá para saber daqui se o processo está de pé no Linux
(esta máquina não tem chave SSH do servidor); o que está medido é que **de fora
não se alcança**.

### De onde o cliente tira esse endereço

Chama-se `AssistAddr`, e **não vem de nenhum dos dois XML** — apontar o
`sclientinfo.xml` para a produção não o arrasta junto. Dele saem
`/emblem/upload`, `/emblem/download`, `/userconfig/*` e `/twitter/*`.

**São QUATRO arquivos, não um** — varridos em 2026-08-14, todos texto puro (não
bytecode), todos com `AssistAddr = "127.0.0.1:8888"` na linha 27:

```
data\luafiles514\lua files\service_brazil\ExternalSettings_br.lub
data\luafiles514\lua files\service_brazil\ExternalSettings_br_s.lub
data\luafiles514\lua files\service_korea\ExternalSettings_kr.lub
data\luafiles514\lua files\service_korea\ExternalSettings_kr_sak.lub
```

Duas divisões, e **nenhuma das duas está resolvida**: `_s`/`_sak` é a gêmea
sakray — e é justamente a gêmea sakray que venceu no caso do `sclientinfo.xml`
(`CLAUDE.md` §5) —; e `service_brazil` / `service_korea` é escolhido pelo
`<servicetype>`, que tem **pergunta aberta neste projeto**: o XML diz `brazil` e
o jogo se comporta como `korea` (§4 desta lista, na seção das bandeiras de
`CTRL+<n>`). Como hoje os quatro dizem a mesma coisa, a captura não desempata.
**Trocar os quatro** é mais barato que descobrir qual vale.

**Consequência:** contra a produção, o emblema de clã e a configuração de
usuário salva no servidor **não funcionam** — e a falha é a mais calada que
existe (`HISTORICO.md`, "O quarto servidor"): o `POST` morre, o cliente não
mostra caixa de erro e o map-server não registra nada. Ninguém vai relatar
isso como erro; vão dizer "escolhi o emblema e não aconteceu nada".

**Por que não foi trocado junto:** a porta **8888 está fechada na produção** —
medido no mesmo dia, `connect` estoura o tempo de fora. Apontar o cliente para
um endereço que não responde só troca uma falha calada por outra mais lenta.

### ✅ PASSOS 1 E 2 FEITOS NO MAC (2026-08-15) — o endereço é este

**`AssistAddr = "libraro.filiponegrao.com.br:80"`**

Se o cliente não resolver o nome, a forma equivalente por IP é
`138.197.155.31:80`. **Não use `:8888`** — aquela porta continua fechada, e de
propósito.

**O web-server sempre esteve no ar.** O `guerra-web.service` sobe junto dos
outros três desde 2026-08-15 e escuta em `0.0.0.0:8888`. O que a medição do
Windows pegou — `connect` estourando o tempo na 8888 — está certo, e é
deliberado: aquela porta é um HTTP embutido que recebe **upload de arquivo de
usuário anônimo**, e expô-la crua era o que a Etapa 8 queria evitar. Quem fala
com ela é o Apache.

**Por que a porta 80 e não a 443.** O `AssistAddr` é `host:porta`, sem esquema —
o cliente monta `http://`. O certbot tinha posto redirecionamento HTTP→HTTPS
para tudo, e um `POST` que morre num 301 seria trocar uma falha calada por
outra. Agora o vhost de porta 80 **atende em HTTP os seis caminhos do
web-server** (`/emblem/`, `/charconfig/`, `/userconfig/`, `/party/`,
`/twitter/`, `/MerchantStore/`) e **redireciona todo o resto** para HTTPS.

*Se* o cliente aceitar HTTPS no `AssistAddr`, `:443` é melhor e já funciona —
vale testar, porque nesses seis caminhos o token de autenticação viaja em claro
hoje. Mas não vale travar o beta por isso.

**A prova, e ela é do lado de dentro.** Requisições feitas da internet
apareceram uma a uma no log do próprio web-server:

```
web-server: [Info]: 127.0.0.1 [POST /emblem/upload]      400
web-server: [Info]: 127.0.0.1 [POST /userconfig/load]    400
web-server: [Info]: 127.0.0.1 [POST /MerchantStore/load] 400
```

O `400` é o rAthena recusando corpo malformado (os endpoints querem
`multipart/form-data`) — ou seja, **está processando**. O que faltava provar era
o caminho, e ele está provado.

**Falta só o passo 3 e o 4**, no Windows: trocar o `AssistAddr` nos quatro
`.lub` e conferir em jogo subindo um emblema.

---

**A ordem original, para registro:**

1. **Sessão do Mac.** Garantir que o `web-server` está no ar (é um dos quatro do
   `SERVER_DEPENDS`, e o `systemd` tem de subi-lo junto com os outros três) e
   decidir como ele é **exposto**: abrir a 8888, ou — melhor — pô-lo atrás do
   Apache que já está de pé, sob HTTPS no mesmo domínio. Estar rodando não
   basta: o cliente fala com ele **de fora**.
2. Dizer para cá **qual endereço** ficou valendo (IP com porta, ou o domínio),
   porque o `AssistAddr` é uma string `host:porta` e a forma muda conforme a
   escolha do passo 1.
3. **Sessão do Windows.** Trocar o `AssistAddr` **nos quatro `.lub`**, com o
   cuidado de sempre (cp1252, por script, âncora com `assert`) — e lembrar que
   isso é **cliente, fora do git**: some em cliente novo, e o instalador tem de
   levar os quatro já apontados, junto com os dois XML (§5b).
4. Conferir em jogo criando um clã e subindo um emblema — é o único teste que
   fecha, porque o caminho inteiro é silencioso.

### Dois apontamentos menores, achados na mesma varredura

Não quebram jogo, mas apontam para a máquina errada e são de graça quando
alguém estiver ali:

| arquivo | o que diz | efeito |
|---|---|---|
| `System\itemInfo_true.lub` e `SystemEN\itemInfo.lua`, linha 86 | `URL = "http://127.0.0.1/?module=item&action=view&id="` | é o link "ver este item na web" do menu do item — abre página morta |
| `data\msgstringtable.txt`, linha 456 | a string `127.0.0.1` crua | texto padrão de UI; conferir onde aparece antes de mexer |

O `itemInfo.lua` é **gerado** por ferramenta (§ do `ferramentas/LEIAME.md`), então
a troca tem de entrar no gerador, não no arquivo — senão volta na próxima rodada.

---

## 6. Higiene, sem pressa

### 1. Não rodar os servidores como administrador

O rAthena avisa: `You are running rAthena with admin privileges, it is not
necessary.` Os três servidores só precisam abrir portas altas (6900, 6121, 5121)
e falar com o MariaDB — nada disso exige elevação. Rodar elevado só aumenta o
estrago de uma falha.

### 2. Reavaliar `db/map_cache.dat` no git

Hoje esse arquivo (3 MB) está **versionado de propósito**, contra a convenção do
brief. O motivo: sem ele o map-server carrega zero mapas, e regerar exige o GRF
do cliente. Com ele, carrega 1265 mapas num clone limpo.

Quando passarmos a gerar o cache a partir do GRF do bRO, o arquivo vira artefato
nosso e começa a mudar a cada geração — aí ele deve sair do git (já existe a
regra `*.mcache` no `.gitignore` esperando por isso).

### 3. Atualizações do rAthena upstream

O `rathena/` foi vendorizado como arquivos comuns, sem o histórico do upstream.
Trazer correção do rAthena hoje é diff manual. Se isso incomodar, a saída é
`git subtree` — mas decidir antes de acumular customização, porque depois fica
mais caro.

---

---

## 1z9. A Anomalia Dimensional — o que sobrou (2026-08-26)

**O evento foi jogado e aprovado pelo dono na noite de 2026-08-26**: *"agora deu
certo! ficou ótimo!"*. O que era a lista de "falta ver no jogo" foi percorrido
quase inteiro na mesma sessão, e os quatro defeitos que apareceram foram
corrigidos e reconferidos — estão no `HISTORICO.md`, nas quatro seções que
começam em "A Anomalia Dimensional, e a descoberta de que se cura monstro".

### Conferido em jogo

- o Varmunt de Prontera teleporta; a `pprontera` abre sem derrubar o cliente;
- a rodada começa sozinha e o anúncio sai;
- **as Pedras são curadas com magia de cura, e o progresso aparece** — o balão
  de porcentagem em cada Pedra e o aviso de 10 em 10% do conjunto;
- a rodada fecha quando as quatro enchem, e o Varmunt paga as 7 Moedas;
- os três mapflags (`nosave`, `nomemo`, `nobranch`) e o sprite 654 do Varmunt;
- o Mensageiro Continental no lugar novo, com a área de toque junto.

### O que ainda não foi tocado por ninguém

**1. A Máquina Dimensional e o Manouro.** As moedas já são pagas, mas nenhum
giro foi dado. O que provar: 10 Moedas por giro; o nome do item sorteado
aparecendo certo na janela (vem do `getitemname`, ou seja do **servidor** —
este não é caso da §4.9); e o anúncio global quando sai ovo raro (os 11
primeiros da tabela).

**2. O ovo eclode, e o pet é o certo.** É o teste que fecha o Freeoni, e o único
item da entrega cuja metade de cliente e metade de servidor foram escritas com
vinte anos de distância: `@item 9111`, usar, e ver nascer um **Phreeoni** de
estimação — com nome, ilustração na janela de pet e a Ração Luxuosa (25377)
como comida.

**3. O Manouro nas três funções:** 30 Âmagos → Ovo de Freeoni, 1 Âmago → ovo
menor, e o reset por **2 Moedas Novas** (30998), que só deve ser oferecido a
quem **já** pegou a recompensa do dia.

**4. O MVP raro (2% por onda).** Nunca apareceu. Vale ver um nascer antes de
decidir se 2% é muito: numa rodada de vinte minutos saem ~120 ondas, o que dá
mais de dois MVPs por rodada. É provável que o número tenha de cair — está em
`.MvpChance`, no `OnInit`.

**5. O reset das 4 da manhã.** A conta do "dia lógico" foi testada fora do jogo
(6 de 6 casos, incluindo a virada de mês), mas nenhum jogador atravessou uma
virada real ainda. O que provar: receber as moedas, tentar de novo no mesmo dia
(deve recusar), e conseguir de novo depois das 04:00.

### O que NÃO se prova nesta máquina

**SÃO DOIS ARQUIVOS DE CLIENTE, e os dois só chegam ao jogador por patch**
(`RECEITAS.md` §11) — o resto da Anomalia é servidor e vai por deploy:

| arquivo | o que é | estado |
|---|---|---|
| `cliente\data\pprontera.rsw` | a cor da dimensão, intensidade 6/10 | **aprovada em tela** |

Sem o patch, o evento roda inteiro — numa Prontera de cor normal, sem erro
nenhum. Falha calada e só cosmética.

**O brilho sob o Varmunt FOI RESOLVIDO em 2026-08-27, e não por este caminho.**
Ele deixou de ser arquivo de cliente: é uma linha de script no servidor
(`efeitoespecial 1642` num laço de 900ms, no `VarmuntPrt`), **conferida em jogo
pelo dono**. O `effecttool` saiu da conta — não há mais override de
`prontera.lub`, e o brilho não depende de patch. O registro está no
`HISTORICO.md`, "O brilho que saiu do cliente e virou uma linha de servidor".

A pergunta que destravou foi outra: em vez de *"como desenho esta textura?"*,
**"que número de efeito já desenha esta textura?"** — e a resposta é
`ferramentas/lista_efeitos_do_cliente.py --textura <padrão>`.

O `planta_brilho.py` continua no repositório, sem uso e marcado como não
funcional. **A sonda de controle que faltou nas quatro tentativas continua sem
ser feita**, e continua sendo por onde recomeçar se um dia alguém precisar
mesmo do `effecttool` (textura que não pertença a efeito nenhum): gravar em
`data\...\effecttool\prontera.lub` uma cópia byte a byte do original do GRF e
entrar no jogo, para separar "o que escrevemos está errado" de "o override não
vale para esta pasta".

### Sondas que ficaram no ar, de propósito

O evento imprime três linhas no console do map-server, e elas são a rede de
segurança de quem mexer nele depois:

- no boot: `ANOMALIA: Maquina Dimensional pronta - 58 premios, pesos somando
  1000000` e `ANOMALIA: dimensao pronta - 4 pedras de 60000 HP`. **A ausência
  delas quer dizer que o arquivo não foi carregado** — que é um silêncio
  idêntico ao de carregar sem erro;
- a cada plantio: `ANOMALIA: plantou N gid=... pedi hp=1000 -> ficou 1000/15000`.
  Existe por causa do bug de underflow do `status_set_maxhp` (ver `CLAUDE.md`
  §5): se algum dia o número divergir, aparece de graça na primeira rodada;
- a cada 10s de rodada: os quatro HPs e a porcentagem.

### Números que continuam abertos para calibragem

Todos em constante nomeada no `OnInit`, num arquivo só:

| o quê | hoje | como saber se está errado |
|---|---|---|
| `.PedraHpMax` | **60.000** | ~14 curas por Pedra, ~57 na rodada, sozinho |
| monstros por onda | **6** | a cadência é fixa em 10s; este é o botão da quantidade |
| `.MvpChance` | 2% por onda | ver o item 4 acima |
| `.TetoMobs` | **180** | mapa pesado numa rodada longa — mexer AQUI, não na quantidade por onda |
| tabela da Máquina | `.Peso[]`, soma 1.000.000 | Freeoni a 1 em 300 giros ≈ 250 dias de missão diária |

A conta inteira da economia está no `HISTORICO.md`, na primeira das quatro
seções.

---

## A Glast Heim Sombria em jogo (aberta em 2026-08-29)

A instância está no ar em DEV e **nunca foi jogada**. Tudo o que se sabe dela
foi verificado do lado do servidor: os catorze monstros carregam sem descarte, o
script parseia sem erro, o nome bate byte a byte com o `instance_db` e todas as
coordenadas passaram pelo `confere_celula.py`. **Nada disso prova que ela é
jogável** — é o que a §5 chama de verificação offline que passa e não é prova de
efeito.

Decisão do dono no mesmo dia: **deixar os jogadores validarem.** O que segue é a
lista do que só a tela responde, em ordem de risco.

### O que mais provavelmente vai aparecer primeiro

1. **O encadeamento dos estágios.** A instância é uma máquina de estados
   (`'estagio`, 0 a 14) e cada passo depende do anterior fechar. O ponto frágil
   é o `OnSetorLimpo`: ele conta por rótulo de evento, e monstro que nasça fora
   do alcance de qualquer jogador trava o setor sem erro nenhum. Sintoma: os
   monstros acabaram e o NPC seguinte não aparece.
2. **Os seis Homens caídos.** Cada um invoca Arclouses uma vez só, e a trava é
   uma variável de NPC. Se a trava falhar, a ala oeste enche. Se a invocação
   entrar no mesmo rótulo do setor, o setor só fecha depois dos Arclouses — que
   é o desejado, mas não foi visto.
3. **O `1@gl_he2`.** É o único mapa cujas coordenadas não vieram do
   `OldGlastHeim.txt`: saíram do centro dos pedaços conectados. Os pontos são
   andáveis, mas "andável" não quer dizer "no lugar certo da sala" — pode haver
   NPC dentro de parede visual, ou chefe nascendo num canto.

### O que pode estar calibrado errado, e é decisão e não defeito

4. **Os 42,9 milhões de HP do Amdarais Sombrio**, e a DEF/MDEF 333 da Origem da
   Escuridão. São os números do kRO, por escolha do dono ("fiel ao bRO"), para
   um grupo de nível 180 num servidor 1x. Se o time do servidor não passar
   disso, o ajuste é um número no `PARES`/derivação do
   `monta_mobs_da_sombria.py` — mas aí deixa de ser derivação e vira valor
   nosso, e isso tem de ficar escrito no cabeçalho da ferramenta.
5. **As recompensas de EXP valem 1/50 do que o número sugere**, porque `getexp`
   não passa pela taxa do servidor (`CLAUDE.md` §5). São 250.000/150.000 e
   350.000/250.000. Mantidas por fidelidade; ajustar é trocar quatro números em
   `npc/guerra/glast_heim_sombria.txt`.

### O que está apurado e não precisa de teste

- **Não precisa de patch de cliente.** Os dois mapas, os catorze sprites e as
  seis quests já estão neste cliente, as quests inclusive traduzidas. Foi
  conferido no GRF e no `QuestInfoList`.
- **O pré-requisito** é `isbegin_quest(12321) == 2`, a mesma leitura que o
  `OldGlastHeim.txt` usa para liberar o atalho dele. Quem nunca terminou a
  Maldição normal não entra — e a Maldição normal **também nunca foi validada em
  jogo**, então o primeiro jogador vai precisar das duas.

### Para desligar sem deixar nada pela metade

Comentar a linha `npc: npc/guerra/glast_heim_sombria.txt` no
`scripts_guerra.conf`. Os monstros continuam no `mob_db` (inofensivos, nada os
invoca) e as quests continuam declaradas.

---

## Sujeira no `rathena/.gitignore` (achada em 2026-08-29)

Há **saída de `git status` commitada dentro de um comentário**, entre as linhas
158 e 186 do arquivo: `Your branch is up to date with 'origin/main'.`, uma lista
de `modified:` e o `no changes added to commit`, partindo em duas a frase da
nota do `!/src/custom/`.

É anterior ao trabalho da Sombria — está no `HEAD` — e é da família do heredoc
que come contrabarra (`CLAUDE.md` §5): alguma geração de texto capturou a saída
de um comando e a gravou no meio da linha.

**Não é funcional.** Nenhuma daquelas linhas casa com caminho de verdade, e o
`!/src/custom/` no fim do arquivo continua valendo — o `src/custom/` está
versionado normalmente. Mas está num arquivo que decide o que chega à produção,
e a próxima pessoa que for ler a nota do `src/custom` vai ler uma frase cortada
ao meio por uma lista de arquivos modificados em agosto.

Consertar é apagar as linhas 159 a 185 e emendar a frase:

    # Sem esta linha o arquivo nao aparece nem no proximo clone.

Não foi feito junto com a Sombria de propósito: mexer no `.gitignore` no mesmo
commit que estreia uma exceção nele misturaria duas coisas que precisam ser
lidas separadas se alguma der errado.


## 1ab. O Labirinto das Valquírias — o calabouço está de pé, a economia não (2026-09-01)

O calabouço inteiro foi escrito e sobe limpo (`HISTORICO.md`, seção de
2026-09-01). **Nada disto foi visto em jogo ainda**, e a metade da economia do
evento não existe.

### Falta ver na tela — terceira volta

O 1º andar foi jogado duas vezes em 2026-09-01 e rendeu seis correções. As
quatro da segunda volta (monstro aleatório, volume ×4, renascimento de 30/60s
e portal fora da parede) e as duas da terceira:

- **Os portais agora ficam em cima dos semicírculos de pedra.** É a correção
  que mais muda a cara do lugar. Conferir sala a sala que não sobrou
  semicírculo vazio e nem portal fora de um.
- **Todas as salas do labirinto têm monstro**, inclusive a de chegada de cada
  andar.

E o que mudou de tamanho junto:

- **O 1º andar tem 9 salas, não 13.** As quatro câmaras seladas saíram do
  labirinto porque o mapa não tem arco em nenhuma delas — são as que se
  enxerga de dentro do anel e não se alcança. O 3º andar perdeu a Câmara do
  Sul pelo mesmo motivo, e ficou com 15.
- **A escada do 1º andar mudou de lugar**: agora fica no Anel Sudeste
  (`force_map1 156,26`), no arco. A do 2º saiu junto.
- **634 monstros** — 246, 238 e 150.

Ainda não visto nenhuma vez: **os andares 2 e 3**, o `@mobinfo 1799` (prova
que a Mente está a 25% e não em drop duplo), e o par
`nomobloot` (matar um `1634` aqui não larga nada, o mesmo `1634` em
`lhz_dun03` larga como sempre).

### A fiação: o 2º andar é o do bRO, o 1º e o 3º ainda são nossos

**O 2º andar está resolvido.** Em 2026-09-01 o dono achou um print do minimapa
do `force_map2` com o caminho desenhado em setas, e as onze salas casaram uma
a uma com as nossas:

```
3 → 9 → 4 → 6 → 7 → 5 → 2 → 10 → 1 → 8 → 11
```

A sala 3 (Sala Sudoeste) é a única sem seta chegando, então é a **chegada** do
andar — e não a 11, que era o que estávamos usando. A 11 (Vestíbulo) fecha a
corrente, então é onde fica a **escada** para o 3º. As duas trocaram de papel.

Onde a sala tinha mais de um arco, a escolha saiu da direção da seta; está
registrada arco a arco no `ARCO_DA_CORRENTE` da ferramenta.

**Os três andares têm o que dá para ter.** O 1º entrou logo em seguida, do mesmo jeito e no mesmo dia: o print dele traz "Começo" e "Fim" escritos, e a corrente é `1 → 6 → 3 → 8 → 5 → 9 → 4 → 7 → 2` — nove salas, nove elos. A entrada já era a nossa (Átrio da Estátua); o que mudou foi a escada, que saiu do Anel Sudeste para a Encruzilhada. Print equivalente entra na ferramenta do mesmo
jeito — é `CORRENTE_MANUAL` mais `ARCO_DA_CORRENTE`, e leva minutos. O que
serve: **minimapa do andar com setas de sala para sala**, como o do 2º. Não
precisa de coordenada nenhuma; a sala se reconhece pelo formato.

Do **3º andar** veio um terceiro print, e ele traz menos de propósito: a chegada (sala 1, a Grande Galeria Norte - o `110 188` do canto do minimapa cai dentro dela) e os dois portais que expulsam para Malangdo, `92,140` e `100,34`. A fiação dele fica livre, por decisão do dono.

**O 1º andar passou a ser ditado célula a célula** em 2026-09-01, depois de percorrido em jogo: 28 portais, onze deles novos e de raio 2, cada um com a célula de destino escrita. Ele sai do `PORTAIS_MANUAIS` da ferramenta e não mais de `ARCOS` mais corrente. **Falta ver em jogo**, e há um ponto para olhar: o portal de `156,26` desembarca em `121,100`, a uma célula do gatilho do portal novo de `124,100` — um passo para leste e o jogador é levado embora.

**O 2º andar passou a ter portal na parede** em 2026-09-02: o de ida na parede que dá para a sala seguinte e o de volta (raio 2) na que dá para a anterior, dez de cada. Os arcos do `.rsw` deixaram de ser usados nesse andar - as salas de lá têm um arco só, e quase nunca na parede certa.

**E ele ficou sem portal de expulsão**, o que virou decisão em 2026-09-02: fica assim. Só o 1º andar tem expulsão, e são três.

**Duas salas do 2º andar têm um portal fora de marcação**, e é por falta de marcação: a Sala Sudeste e o Vestíbulo têm **um arco só** e precisam de dois portais cada. Na Sudeste ficou de fora o de ida (parede norte, `173,40`); no Vestíbulo, a escada (parede oeste, `11,177`). Se incomodar em jogo, a saída é pôr os dois na mesma marcação em paredes opostas ou aceitar o portal solto.

**O 3º andar ainda não recebeu o tratamento de posição.** Ele usa os arcos (agora corretos) com fiação sorteada, e a chegada dele ainda é uma por sala, não uma por travessia.

**A Mente Maligna deixou de ser drop.** Desde 2026-09-02 o labirinto inteiro tem `nomobloot` — sem drop nos três andares, inclusive dos sete de Bio 4 — e a Mente vem do **evento de morte** dos seis heróis, a 25%. **Falta ver em jogo:** matar um dos seis no 3º andar e confirmar que a Mente cai (e que nada mais cai); e matar um de Bio 4 lá e confirmar que não larga nada. O número mora em `MENTE_CHANCE`, na ferramenta.

**E a densidade do 3º andar dobrou:** 338 monstros, dos quais 156 com 1 a 1,6 milhão de HP. Nunca foi jogado — é o número mais provável de precisar de outra volta.

**O que nenhum print vai dizer** é para onde vão os arcos que sobram — o
desenho só traz o caminho que resolve. No 2º andar são nove arcos de ruído, e
esses continuam sorteados com semente fixa.

### A economia: as duas Valquírias

**Valquíria Mega** (`malangdo 204,147`) e **Valquíria Cena** (`207,147`) foram
escritas em 2026-09-01, em `npc/guerra/valquirias_de_malangdo.txt`, e os quatro
itens `[MEGA]` que faltavam nasceram na décima leva de
`db/guerra/item_db.yml`. **Nada disso foi visto em jogo.**

O que precisa de teste, e é o tipo de coisa que só a tela mostra:

- **A Mega transformando de verdade.** Vestir um dos dez originais no `+12`,
  pagar, e conferir que a peça `[MEGA]` volta com **o mesmo refino, a mesma
  carta, o mesmo grau de encanto e os mesmos bônus aleatórios**. É o caminho
  `delequip` + `getitem4`, e é onde um campo esquecido some calado.
- **A falha da Mega.** 15% de sucesso quer dizer que o caminho normal é
  falhar: conferir que na falha a peça continua intacta e o pagamento some.
- **A Cena empilhando os três encantos**, e que o `1º` sai da coluna 1, o `2º`
  da 2 e o `3º` da 3 — e que nenhum deles come a cova 0, que é da carta.
- **A Cena no `+13`.** É onde a tabela troca: Robe Gelado puxa a lista física
  e Vestimenta de Seda / Vestes de Cardeal puxam a mágica. Um teste em cada
  lado prova as duas metades.
- **O reset cobrando com a peça limpa.** É regra do bRO e está mantida de
  propósito; o que se quer ver é a NPC dizendo "0 encantos" **antes** de
  cobrar.
- **As quatro guardas.** Tirar a peça no meio do diálogo, ou trocá-la, tem de
  cair numa das três `F_IsEquip*Hack` sem cobrar nada.
- **Os nove itens `[MEGA]`.** `@item 22245`, `470047`, `450181`, `450158`,
  `450286`, `810012`, `510065`, `550074` e `590042`, e ler nome e descrição.
  Os nove ganharam entrada de `itemInfo.lua` em 2026-09-02 (`HISTORICO.md`
  da data) — **fechar e reabrir o cliente** antes de olhar, porque aquele
  arquivo só é lido na inicialização. O que se quer ver: nome em português,
  ícone desenhado e descrição legível nos nove, e o 810012 **equipado** sem
  caixa de erro, que é o único cuja arte teve de ser instalada.
- **O preço em Mente, que mudou em 2026-09-02**: 20 nas seis primeiras
  transformações e 200 nas quatro últimas (Vara Morta, Vestes de Bispo,
  Mangual Ogro, Elmo Alado Dourado). Conferir na tela que a fala da Mega diz
  o número certo em cada destino — ela o escreve a partir do mesmo array que
  cobra, então a fala é a prova.

### O patch de cliente que este evento vai exigir

Nada do Labirinto chega ao jogador sem ele (§4.18). O que já está pronto
nesta máquina e precisa viajar:

| arquivo | o que é |
|---|---|
| `SystemEN\LuaFiles514\itemInfo.lua` | as nove entradas `[MEGA]` de 2026-09-02 |
| 4 arquivos de arte do `810012` | `.spr`, `.act`, ícone e ícone grande, em `data\sprite\<item>\` e `data\texture\<ui>\...` |

**Não foi publicado de propósito**: o Labirinto inteiro ainda não foi visto em
jogo, e patch publicado é irreversível para quem já baixou. Vai junto com o
resto quando o evento fechar.

### Uma correção barata que ficou de fora

O `AegisName` do **510064** aqui é `Ninjaken`, e o oficial (jRO, pelo
Divine-Pride) é **`Spiritual_Dagger`** — foi palpite de uma leva anterior,
quando o nome oficial não estava ao alcance. O mesmo vale para o **810011**,
que aqui é `Old_Rifle` e lá é `Assault_Rifle_89`.

Não foi trocado porque `AegisName` é o que scripts usam para achar o item, e a
troca é mexida de risco por ganho nenhum hoje. Fica registrado porque agora
sabemos o nome certo, e os quatro `[MEGA]` que entraram em 2026-09-01 já usam
os oficiais.

### Duas coisas para decidir quando isto for testado

- **O pedágio de 3.000.000z** (1M por andar) é o do bRO, e a nossa economia não
  é a dele — as lojas de Prontera vendem e recompram a 1 zeny justamente para
  não fabricar dinheiro (§4.16). O número está em **um lugar só**, o `.Preco`
  do `OnInit` de `npc/guerra/labirinto_das_valquirias.txt`.
- **Não há `nopenalty`**: morrer lá custa EXP como em qualquer lugar, depois de
  ter pago o pedágio. Foi decisão, e é uma linha ao lado das outras se mudar.

---

## 1ac. As Armas Brutais ganharam cova — falta o deploy (2026-09-03)

Feito em 2026-09-03 (`HISTORICO.md`, "As quinze Armas Brutais ganharam a cova
que o bRO sempre deu"). As duas metades estão gravadas, e a do cliente já foi
publicada: **patch 0018, "Cova nas quinze Armas Brutais"**, no ar desde
2026-09-03. Falta o deploy do lado do servidor.

**Como conferir, nesta ordem:**

1. `@reloaditemdb` no map-server local — pega os quinze `Slots: 1`.
2. **Fechar e reabrir o cliente.** O `itemInfo.lua` só é lido na
   inicialização, e sem isso o nome continua sem o `[1]` mesmo com o servidor
   já certo — que é exatamente a metade que este trabalho existiu para
   fechar.
3. No Senhor das Armas (prontera 151,167): o nome na vitrine tem de mostrar
   `[1]`.
4. Comprar uma, comprar uma carta de arma qualquer e **encaixar** — com a arma
   **na mochila, não equipada**: o `clif_use_card` pula item já equipado
   (`clif.cpp:7128`), e a janela não abre se a única arma compatível estiver
   no corpo. É a armadilha já registrada em `ARMADILHAS-RATHENA.md`, e aqui
   ela pareceria "a cova não pegou". A janela é montada a partir do
   `inventory_data[i]->slots`, ou seja do servidor: se ela abrir e a carta
   entrar, as duas metades estão de acordo.

**O que falta entregar: o deploy** (`implanta.sh`, do Mac), que leva o
`db/guerra/item_db.yml`. O patch 0018 já subiu o `itemInfo.lua`, e as duas
metades ficarem defasadas nesse intervalo é inofensivo por desenho: quem
receber o patch antes do deploy vê o `[1]` no nome e a carta ainda não entra —
o contrário (servidor primeiro) é que deixaria a cova invisível.

### As 16 covas em que cliente e servidor discordam — decisão do dono

Medido na mesma sessão, com o comparador que virou
`ferramentas/ajusta_covas_do_cliente.py`: dos **3396** itens das vitrines,
**16** têm `Slots:` no servidor diferente do `slotCount` no cliente. **Não é
bug novo** — é o estado desde sempre, e nenhum deles dá erro.

Em **três** quem tem a cova é o servidor e o cliente não a mostra (o jogador
não sabe que pode encaixar):

| item | servidor | cliente | loja |
|---|---|---|---|
| Morango Cristalizado (2979) | 1 | 0 | Acessorista |
| Capa Ajeitadinha (20993) | 1 | 0 | Capeiro |
| Escudo de Carvão (460046) | 1 | 0 | Escudeiro |

Nos **treze** restantes é o contrário, e é o caso delicado: **o cliente promete
cova que o servidor não dá** — 18676 Digimáculos, 18853 Chapéu de Moranguinho,
20925 Capa do Comandante, 28572 Celine's Brooch, 410130 Orelhas Fantasmagóricas,
480075 Avental de Porquinho, 480188 Asas da Valquíria Caída, 480278 Asas de
Garuda, 480446 Som do Luar, 490290 Anel de Ameretat, 490336 Núcleo de Verus e
490337 Amuleto Mitológico, todos com 1 no cliente e 0 no servidor, mais a
**Cauda Arco-Íris (26163)**, que é o único de grau: o cliente mostra **2** e o
servidor dá **1**. Esse está na vitrine do Senhor das Armas, ao lado das
Brutais.

**Não foram tocados de propósito.** Há dois consertos possíveis e eles são
opostos: alinhar o cliente ao servidor **tira da tela** uma cova que o jogador
já vê, e alinhar o servidor ao cliente **dá uma cova** a treze peças de
vitrine. Qual dos dois é decisão do dono, não consequência de script — e é por
isso que a lista `COVAS` daquela ferramenta é escrita à mão em vez de varrer as
lojas.

Escolhido o lado, o caminho é curto: `Slots:` por override em
`db/guerra/item_db.yml` (servidor) ou o ID acrescentado à `COVAS` e o script
rodado (cliente).

## 1ad. O Festival de Brasilis — falta ver em jogo e falta o deploy (2026-09-05)

O que foi feito e por quê está no `HISTORICO.md`, *"O Festival de Brasilis
existe, e as quatro Ligas com ele"*. Aqui fica só o que falta.

**O patch 0019 já está no ar** e o servidor local já carregou tudo sem erro de
parse. O que falta é o outro lado e o teste.

### O que falta, em ordem

1. **Ver em jogo.** Nada desta entrega foi jogado. O roteiro mínimo, que cobre
   os quatro caminhos novos:
   - falar com a Mãe de Santo em `brasilis 205,222`, entrar numa Liga e
     conferir que o Cartão chega com nome e ícone;
   - matar qualquer coisa em `bra_fild01` e ver a Insígnia cair com a mensagem
     do total (30% por morte — pode levar algumas);
   - abrir as quatro barracas e conferir que a janela de troca desenha **nome
     e ícone** em todas as linhas (é o §4.9: quem desenha ali é o cliente);
   - comprar uma arma de Xangô e equipar (as seis são novas no servidor);
   - comprar um Bracelete e pedir a Bênção do Orixá — conferir que o refino
     sobrevive e que a descrição mostra o Poder do orixá.
2. **Deploy.** Sai do Mac, `ferramentas/implanta.sh`. Leva os quatro arquivos
   de servidor: `db/guerra/item_db.yml`, `db/guerra/item_db_lojas.yml`,
   `npc/guerra/festival_de_brasilis.txt`, `npc/guerra/barters_guerra.yml`,
   `npc/guerra/mercado_contemporaneo.txt` e `npc/guerra/scripts_guerra.conf`.
3. **Commit.** Nada foi commitado nesta sessão — inclusive o
   `patcher/patches.txt`, que já tem a linha do 0019 **e cujo `lista.txt` já
   está publicado**. Enquanto não commitar, o registro no git está atrás do que
   o servidor serve.

### Três coisas que a sessão levantou e não resolveu

- **`nomes_pt_item_db.py` acusa 16755 trocas pendentes** nos três `item_db` do
  vendor. É estado anterior a esta sessão (a árvore estava limpa ao começar), e
  é uma sessão inteira por si. Os 12 itens do Festival foram resolvidos por
  override para não esperar por ele.
- **`instala_visual.py` para em item que não é equipamento.** Ele tira
  `view_cabeca` do `item_db_equip.yml`, e item `Etc`/`Card` não está lá — sai
  *"nao esta no item_db_equip.yml"* e não copia nada, mesmo quando os quatro
  caminhos da arte dependem só do `identifiedResourceName`. As três insígnias
  desta entrega foram copiadas por um script de fora, à parte. São umas três
  linhas na ferramenta.
- **O Logue e Ganhe está desligado desde 2026-08-31**, e ninguém pediu: o
  map-server reclama *"Node "End" date 20260831 has already passed, skipping"*
  na subida. Achado de raspão no log desta sessão. Renovar os ciclos é
  `ferramentas/monta_logue_e_ganhe.py` (`RECEITAS.md` §10).

### Uma divergência de número, levantada e não resolvida sozinha

O **Revólver de Oxum (13139)** nasceu no vendor com `Weight: 100` para uma
descrição que diz 100 — ou seja 10.0 de peso onde cabiam 100.0. As outras cinco
armas de Oxum fecham com a descrição. Como o irmão dele de Xangô entrou nesta
entrega com o peso certo, os dois pesariam 10x um do outro na mesma loja; a
correção entrou como **override de um campo** em `db/guerra/item_db.yml`, ao
lado das seis armas novas. É mudança em número de item do vendor, e por isso
está escrita aqui.

---

### Atualização de 2026-09-06 — o Festival foi refeito contra o bROWiki

O dono trouxe a página do evento no bROWiki, e boa parte do que estava escrito
acima mudou. **O roteiro de teste da seção anterior está desatualizado em três
pontos** (o drop não é mais 30%, a Mãe de Santo não é mais a única porta, e a
loja saiu dela). Vale o de baixo.

**O que mudou:**

| | antes (2026-09-05) | agora |
|---|---|---|
| inscrição | Mãe de Santo, troca livre | 4 **Agentes da Liga**, sem troca |
| loja | menu da Mãe de Santo | **Máquina da Diversidade**, NPC próprio |
| preços | nossos (30/25/40/35/30) | os do bRO (5/10/15/20/25/35/40/50) |
| conteúdo | 42 linhas | **58** — entraram papiros, malhas sombrias e amuletos |
| drop por morte | 30% | **5%** (as tarefas passam a ser a fonte) |
| capas | no Capeiro a 1 zeny | **só na Máquina**, a 40 insígnias |

Os quatro Agentes ficam em `brasilis` 125,333 (Fogo), 121,333 (Água), 117,333
(Vento) e 113,333 (Terra); a Máquina em 129,333. Os sprites são de monstro
(10071/10074/10072/10075) e foram conferidos no `npcidentity.lub` deste
cliente antes de entrar.

**Roteiro de teste que vale agora:**

- falar com um Agente e jurar — conferir que o Cartão chega **com nome e
  ícone** (é patch 0019; sem ele aparece sem nome);
- voltar ao mesmo Agente e a outro: os dois têm de **recusar a troca**, com
  textos diferentes;
- abrir a Máquina sem Liga (tem de recusar) e com Liga (tem de abrir as
  quatro gavetas);
- comprar na gaveta do **seu** elemento e tentar na de outro — a segunda tem
  de não aceitar a insígnia que você tem;
- comprar uma arma de Xangô e equipar (as seis são novas no servidor);
- matar em `bra_fild01` até cair uma insígnia (5% — leva umas 20 mortes);
- a Bênção do Orixá na Mãe de Santo, conferindo que o refino sobrevive.

### O Festival ficou inteiro em 2026-09-07

As quatro coisas que faltavam nesta seção foram escritas: as cinco tarefas
(`festival_de_brasilis_tarefas.txt`), os quatro Bonecos de Neve e o Morador
(`festival_de_brasilis_encantes.txt`), e o inventário das pedras — que era o
que decidia se a tabela do bRO cabia aqui. **Cabe: as 45 pedras existem todas
no servidor**, com nome PT e entrada de cliente, e nenhuma precisou ser criada.
A única sem equivalente é o "SP +10" do acessório físico, trocado pelo SP +50
(4800), que é onde a família começa.

Duas decisões se resolveram no caminho:

- **A Bênção do Orixá saiu da Mãe de Santo.** Era nossa, punha o Poder no
  Bracelete por 50 insígnias, e virou concorrente do sistema de verdade: no
  bRO o Poder vem do Boneco de Neve, na **capa**, na cova 2 e só no +9. Manter
  as duas deixaria a mesma carta entrando por dois caminhos, e no Bracelete
  ela ainda brigaria pela cova 4 com o encante do Morador.
- **O Coco não precisou de fonte nova.** O `Fruit Gardener#bra` (brasilis
  221,128), NPC do vendor, já o vende a 1500z — 50 Cocos = 75.000z por
  tentativa.

**O que falta é só o teste em jogo e o deploy**, para o Festival inteiro. O
roteiro da seção anterior continua valendo, mais: encantar uma capa nos quatro
refinos (+0, +7, +9), resetar por 10.000.000z, e encantar chapéu, bracelete e
arma no Morador — conferindo em todos que **o refino e a carta sobrevivem**,
que é o que o caminho `delitemidx` + `getitem2` põe em risco.

Um número continua sendo nosso e sem fonte oficial: a **chance de 25%** de sair
a pedra forte na cova 2 no +9, que o bROWiki não publica.


## A trava de conta de 2026-09-05 — falta só o deploy

A trava está escrita, compilada, **provada no servidor local**, commitada e com
o patch do cliente publicado. O caso inteiro está no `HISTORICO.md`, e a regra
na §4.23 do `CLAUDE.md`.

### O deploy — ABERTO, e sai do Mac

Tudo o mais está feito: código commitado e no GitHub (`8596da4` e `03012f7`),
e o **patch 0020 publicado em 2026-09-06**. Falta só o deploy.

Mudou `src/` (dois arquivos do vendor mais `src/custom/trava_de_conta.hpp`) e
`conf/guerra/login_guerra.txt`. É `ferramentas/implanta.sh`, do Mac. Conferido
no `atualiza_servidor.sh`: mudança dentro de `rathena/` faz recompilar, e o
recompilar dispara `systemctl restart` nos **quatro** serviços — o
`guerra-login` está entre eles, que é o que importa aqui. Como derruba quem
estiver conectado, é pedido explícito do dono (§4.20).

**E há uma janela aberta enquanto ele não sai.** O patch já está na mão dos
jogadores, e a frase nova promete "após 7 tentativas erradas a conta fica
suspensa por 15 minutos" — mas produção continua com o ban de IP até o deploy.
Nesse intervalo a promessa está errada: quem errar sete vezes ainda leva a
faixa /24 banida por 5 minutos, agora com o texto "Acesso recusado pelo
servidor". Publicar antes foi decisão do dono em 2026-09-06; a janela fecha no
deploy.

## O jogador que não consegue entrar, e os dois defeitos do site (2026-09-05)

### a) As duas contas dele — ABERTO, esperando resposta

`lucas7679` e `lucas9094`, do mesmo jogador, entraram normalmente em 02, 03 e
04/09 e **pararam de aceitar a senha em 05/09**, as duas no mesmo dia. Não é
ban, não é `state`, não é senha em texto puro — tudo isso foi descartado com
consulta ao banco.

Decisão do dono: **não tocar na conta**; ele fala com o jogador primeiro. As
duas perguntas que separam tudo:

1. **a mesma senha entra no site?** Se entra no site e não no jogo, é um dos
   dois defeitos abaixo, confirmado;
2. **quantos caracteres tem, e tem acento?** Mais de 23, ou qualquer acento →
   causa achada.

Se for isso, o conserto para ele é reset de senha — não há como recuperar,
porque o que está guardado é o MD5 de uma senha que o cliente não consegue
enviar.

### b) O site aceita senha que o cliente NÃO CONSEGUE MANDAR — ABERTO

```go
// site/api.go:22
maxSenha = 32
```
```cpp
// rathena/src/common/packets.hpp:111 + mmo.hpp:154
char password[NAME_LENGTH];   // NAME_LENGTH = 23 + 1
```

Senha de **24 a 32 caracteres** é aceita e guardada inteira pelo site, mas o
pacote `CA_LOGIN` corta em 23 — o MD5 nunca bate. A conta funciona no site e é
**impossível de logar no jogo**, sem erro em lugar nenhum.

### c) O site não exige ASCII na senha — só no usuário — ABERTO

O `validaCadastro` (`site/api.go:63`) rejeita acento no **nome de usuário**, com
um comentário que explica exatamente o motivo ("o cliente de RO manda o usuário
num campo de bytes"). O mesmo raciocínio nunca foi aplicado à senha, três linhas
abaixo. O `md5hex` hasheia os bytes **UTF-8** que vieram do navegador; o cliente
manda os bytes **cp1252** do que foi digitado. Senha com `á`, `ç` ou emoji gera
hashes diferentes — mesmo sintoma, mesma mudez.

### Como fechar (b) e (c)

Duas linhas em `site/api.go`: `maxSenha = 23` e a mesma varredura de ASCII do
usuário aplicada à senha, com mensagem de formulário à altura. **Não conserta
quem já cadastrou senha inválida** — para esses, só reset. Vale uma consulta
antes, para saber quantas contas estão nessa situação; não dá para descobrir
pelo hash, só perguntando a quem não consegue entrar.

## O painel de novidades está no ar — falta vê-lo na tela de um jogador (2026-09-06)

Publicado no mesmo dia: `Jogar-4.exe` mais o `patcher.txt` que o aponta, e o
`novidades.txt` ao lado da `lista.txt`. Quem tem o Atualizador 3 troca sozinho
na próxima abertura e só então vê o painel — **ele mora no exe, não no
cliente**, então patch comum não o entrega e não há nada a fazer do lado do
servidor de jogo.

O que fica em aberto:

- **falta ver o painel na tela de um JOGADOR**, e não na desta máquina: o teste
  aqui foi contra um servidor HTTP local. O que muda lá é só a origem do
  arquivo, mas é o mesmo tipo de conferência que a §1u pediu para o Atualizador
  3 — e a troca de exe pelo canal próprio é a parte que nunca foi vista de
  fora daqui com uma versão nova.
- **os vinte blocos antigos não têm pontos.** São anteriores ao arquivo, e a
  data de cada um veio do `git log`. Se algum patch de loja merecer a lista dos
  itens em retrospecto, é editar o bloco à mão e rodar o `publica_patch.sh` —
  não precisa de patch novo.

## 1ae. A tradução de monstros não chega à tela (achado em 2026-09-07)

`db/guerra/mob_db.yml` traduz **1061 monstros** e é gerado por
`traduz_ptbr.py monstros`. Em jogo, quase nada dele aparece.

**A causa** está no `ARMADILHAS-SCRIPT.md` e no gatilho da §5: com
`override_mob_names: 0` (o nosso, em `conf/battle/monster.conf:123`), quem
nomeia o monstro na tela é a **terceira coluna da linha de spawn**
(`npc.cpp:5371`); o `mob_db` só é consultado quando essa coluna é `--en--` ou
`--ja--` (`mob.cpp:456`). **Medido: 3546 linhas do vendor escrevem o nome à
mão, 32 usam `--ja--`.**

### A decisão é do dono, e são duas linhas de trabalho diferentes

- **Ligar `override_mob_names: 2`** em `conf/guerra/battle_guerra.txt` — uma
  linha, e a tradução inteira passa a valer de uma vez, em todo o servidor.
- **O preço:** ela passa a valer onde está errada também. O arquivo gerado
  chama a Piranha (2070) de *"Espírito da Água"*, o Jaguar (2072) de *"Espírito
  da Terra"* e o Toucan (2073) de *"Espírito do Vento"* — nomes que o bRO usou
  durante o Festival e que não descrevem os sprites (são uma piranha, uma
  onça e um tucano). Com a chave ligada, os três passam a aparecer assim.
- **Antes de ligar**, portanto, vale uma varredura do `mob_db.yml` gerado
  atrás de nomes de evento como esses três. Quantos são é desconhecido.

### O que JÁ foi feito

Nada disso foi ligado. O único monstro consertado foi o **2081**, e por
caminho pontual (linha do vendor comentada + spawn nosso com `--ja--`), porque
a tarefa do Festival precisava do nome certo. Ver `CLAUDE.md` §2.

## 1af. O Festival está pronto e o deploy DESTRAVOU — falta rodá-lo (2026-09-07)

O Festival de Brasilis está inteiro e testado em jogo: sete NPCs, cinco
tarefas, a Máquina e os dois sistemas de encante. O que foi feito está no
`HISTORICO.md`, *"O Festival de Brasilis vira evento de verdade"*.

**A condição que segurava o deploy foi cumprida no mesmo dia.** O dono queria
subir o Festival junto com a tradução dos NPCs de Brasilis, e ela está feita —
diálogo e nome de NPC, os três arquivos do vendor, ver `HISTORICO.md`,
*"Brasilis inteira em português"*. Não há mais motivo para segurar.

**O que falta é só rodar o deploy, e ele não sai do Windows.** O
`ferramentas/implanta.sh` roda no **Mac** (`CLAUDE.md` §9, `IMPLANTACAO.md`).
Ele leva de uma vez o Festival, a trava de conta por senha errada e a tradução
de Brasilis — tudo que está commitado e ainda não implantado.

Depois do deploy, e só depois, o Festival passa a existir para quem joga: o
lado do cliente **já saiu** (patches 0019 e 0021), e é inofensivo por desenho —
são entradas de item e sprites que ninguém alcança enquanto o servidor não
tiver os NPCs.

**Não há patch a montar por causa da tradução.** Diálogo e nome de NPC são os
dois do lado do servidor.


## 1ag. Os cinco relatos de 2026-09-07 — só falta o deploy

**Os cinco estão dados como resolvidos**, por decisão do dono em 2026-09-08:
*"marca como resolvido, se tiver algum problema em prd eu te reporto
futuramente."* Ou seja, a conferência em tela deixou de ser uma pendência
nossa e passou a ser observação em produção. O que foi feito está no
`HISTORICO.md`, *"Cinco correções de relato"*.

Sobram **duas** coisas, e nenhuma delas é conferência.

### a) O lado do SERVIDOR ainda não foi implantado

O que saiu já saiu pelo cliente — patch 0022 (nomes de Shura e o padrão do
`/showname`) e o bloco 0023 do painel, que é só anúncio. Mas as três correções
de servidor desta leva só existem aqui até o deploy rodar:

- `rathena/db/guerra/item_db.yml` — as duas covas (28572 e 2979);
- `rathena/db/guerra/status.yml` + o rodapé de `rathena/db/status.yml` — a
  Runa Nauthiz, com os dezesseis efeitos;
- `rathena/conf/guerra/char_guerra.txt` — o `_` no nome de grupo. **Este
  exige reiniciar o char-server**, e não só o `git pull`: config de
  char-server só é lida na inicialização.

Está tudo commitado e no `main`. O deploy é o mesmo da §1af — uma rodada de
`ferramentas/implanta.sh` no **Mac** leva isto junto do Festival, da trava de
conta e da tradução de Brasilis.

**O 0023 já está publicado e fala no presente** (*"já está valendo"*). Se o
deploy demorar, o jogador lê no painel uma correção que o servidor ainda não
tem. É o único lugar em que a ordem importa aqui.

### b) Duas coisas que não são nossas, e ficam anotadas para reconhecer

Nenhuma das duas é trabalho pendente — são leituras erradas prováveis quando
alguém reclamar.

**O `/organize` com espaço não passa, e a peneira não é do servidor.** O
espaço **está** no `char_name_letters` (é o byte entre o `z` e o `A`), e essa é
a única peneira que um nome de grupo atravessa nos dois servidores
(`int_party.cpp:515`); do lado do map-server o `party_create` só recusa nome
vazio, e em silêncio. Sobra o analisador do `/organize`, dentro do
`GuerraDoEmperium.exe`. O caminho que funciona é o `_`, que passou a valer, ou
o botão de criar da janela de grupo, que digita o nome num campo em vez de
numa linha de comando.

Se voltar a aparecer, o que decide é **qual** mensagem sai: *"Já existe um
grupo com este nome"* é peneira nossa (a lista de letras); *"O personagem já
está em um grupo"* é o jogador já estar em grupo; **nada** é o exe mandando
nome vazio, e aí não há conserto pelo servidor.

**O `/showname` novo só alcança quem ainda não jogou.** Quem já abriu o jogo
uma vez tem o `savedata\OptionInfo.lua` gravado e continua na Indicação de
Nome 1 até digitar `/showname` uma vez. **Isso não é sintoma de patch que não
chegou**, que é justamente a conclusão errada mais provável. Não há conserto
limpo por patch: aquele arquivo guarda resolução, volume e teclas do jogador.

---

## 1ah. O Zodíaco está no ar pela metade — falta o deploy (2026-09-09)

**A metade de cliente já chegou ao jogador:** o patch **0024** foi montado e
publicado, com o `itemInfo.lua` (39 entradas novas e as duas covas de
Sagitário) mais 140 arquivos de arte. Quem abrir o `Jogar.exe` já baixa.

**A metade de servidor só existe nesta máquina até o deploy rodar**, e é ela
que faz os itens aparecerem na vitrine:

- `rathena/npc/guerra/mercado_contemporaneo.txt` — as oito lojas, 74 itens;
- `rathena/npc/guerra/ze_do_caixao.txt` — o Cubo Reforçado das Botas;
- `rathena/npc/guerra/mercado_de_cartas.txt` — regerado sem as onze cartas;
- `rathena/db/guerra/item_db_lojas.yml` — regerado (1835 itens a `Buy: 1`);
- `rathena/db/re/item_db_equip.yml` e `item_db_etc.yml` — os `Name:` em
  português, pelo `nomes_pt_item_db.py`.

**A ordem tem consequência aqui, e ela é a pior das duas.** O patch já está no
ar e o servidor não: quem baixar antes do deploy passa a ter no cliente o nome
e a arte de 39 itens que **nenhuma loja vende ainda**. Não quebra nada — o
sintoma é a vitrine sem os itens que o painel NOVIDADES acabou de anunciar.

É o mesmo deploy da §1af e da §1ag, e sai do **Mac**: uma rodada de
`ferramentas/implanta.sh` leva tudo junto. **Nada aqui mexeu em `src/`**, então
não há os ~67 minutos de recompilação — é `git pull` mais o reinício dos quatro.

E o reinício é o que dispensa recarregador nenhum: o `@reloaditemdb` **antes** do
`@reloadscript` só seria preciso para aplicar isto com o servidor no ar (item
novo sem o primeiro some da vitrine calado, `CLAUDE.md` §5). Pelo
`implanta.sh` os quatro sobem do zero e leem tudo.

## 1ai. A Ilusão do Labirinto — falta ver em jogo, e falta a economia (2026-09-11)

A caverna está de pé no servidor local: 14 monstros, 61 portais, 400 monstros
comuns nas 25 salas, os quatro Noviços e o Bafomé Caótico. O que foi conferido
**pelo servidor** (sonda de `debugmes`, com o mapa carregado): os catorze
carregam, os quatro Noviços nascem nas coordenadas do bRO, o mapa fica com 400
comuns, e nenhum aviso de spawn ou de script no `log/map-msg_log.log`.

**Nada disso foi visto por olho humano numa tela.** O que falta ver em jogo:

0. **A missão de acesso inteira** (escrita na tarde de 2026-09-11, depois de o
   dono entrar sem ela): a Irene na porta (`prt_fild01 136,370`), o Membro do
   Clã Irene dentro do labirinto (`prt_maze01 99,20`), a Líder do Clã
   Esmeralda em Prontera (`212,320`), os quatro Restos e as sete etapas. O que
   mais precisa de olho:
   - se a **Fenda não aparece** para quem não começou, e se **aparece** assim
     que Esmeralda a revela — e, sobretudo, se ela **continua aparecendo**
     depois de sair do mapa e voltar (é o vigia do `OnPCLoadMapEvent` que
     responde por isso, e é a armadilha nova do `ARMADILHAS-SCRIPT.md`);
   - se a **barra de conjuração** dos Restos é interrompida por dano de
     verdade, com monstro de nível 177 em volta. No código o `progressbar`
     morre no `pc_damage`, mas ninguém apanhou ainda para conferir;
   - se o teleporte de saída, ao pegar o quarto Resto, cai ao lado de
     Esmeralda (`prt_maze01 99,25`);
   - se os quatro recrutas aparecem na entrada no passo 6 e **somem para quem
     não fez a missão**;
   - os sprites, **todos passados pelo dono**: `4_F_ACOLYTE` na Irene da
     porta (ele conferiu e mandou não mexer), `4_F_ERENE` no Membro do Clã
     Irene, `4_F_08` na Líder do Clã Esmeralda e, desde 2026-09-12, os
     **sprites de NPC oficiais da missão** nos outros oito —
     `4_M_ANDREA`/`_D` (10310/10311), `4_F_ANES`/`_D` (10312/10313),
     `4_M_SILVANO`/`_D` (10314/10315) e `4_F_CECILIA`/`_D` (10316/10317),
     com os `_D` nos Restos. Conferidos no `npc.hpp`, no `npcidentity.lub` e
     no `jobname.lub` deste cliente, e os oito `.spr`/`.act` estão no nosso
     `data.grf` sem cifra — mas **arte conferida offline não é arte na
     tela** (§5);
   - os nomes na tela dos quatro, que perderam o "Recruta " no mesmo dia:
     são só "Andrea", "Agnes", "Silvano" e "Cecília".

**E esta caverna deixou de precisar de patch.** Enquanto os quatro recrutas
usavam o view id do MONSTRO (20521..20524) a arte só existia na pasta de
monstro — a armadilha dos Agentes da Liga —, e os oito `ill_*` copiados à mão
para `cliente\data\sprite\npc\` teriam de viajar num `monta_patch.py` para
existirem do lado do jogador. Com o sprite de NPC oficial os oito `.spr`/`.act`
já estão no `data.grf` que todo mundo baixou. Os oito `ill_*` soltos ficaram
órfãos e **foram apagados em 2026-09-13**, com cópia em
`C:\GuerraDoEmperium\_backups_removidos\ilusao_labirinto_sprites_orfaos_2026-09-13\`.
2. **A Fenda Retorcida** em `prt_maze01 99,23` — se o sprite
   (`4_ENERGY_WHITE`) desenha, se o texto cabe, e se a trava de nível 170
   recusa quem deve recusar;
2. **A entrada e a volta** — entrar cai em `182,88`; a greta de volta fica em
   `182,85` e devolve para `prt_maze01 99,25`. As duas são células andáveis
   pelo `map_cache`, mas ninguém pisou nelas;
3. **Os portais** — são 61, e quatro deles sorteiam o destino entre quatro. A
   ferramenta prova que origem e destino são andáveis e que as 25 salas se
   alcançam; o que ela **não** prova é que a área de toque de cada um pega
   como deve. Caminhar de uma ponta à outra é o teste;
4. **A invencibilidade do MVP** — os 10 segundos, a fala, o efeito, e se o "1
   de dano" fica legível como mecânica e não como defeito. É o ponto da §4.21
   e o que mais depende de ver na tela;
5. **O renascimento de uma hora** dos Noviços e a reposição uma hora depois da
   queda do MVP. São os dois prazos que ninguém vai esperar de propósito —
   conferir pelo NPC, que lista quantos recrutas estão vagando;
6. **O nome dos monstros na tela** — as linhas de spawn usam `--ja--`, então o
   que deve aparecer é o `JapaneseName` (Bafinho Caótico, Sorrateiro Caótico,
   Louva-Caos...). Se aparecer em inglês, é a armadilha da §5.

E falta o **deploy**, como todo o resto — isto é servidor puro, não precisa de
patch de cliente.

### A segunda rodada: a economia

Decidida com o dono no começo desta: primeiro a caverna, depois a economia.
Fica para ela, e os números já estão medidos:

- **o drop de mapa.** No bRO cada monstro do `prt_mz03_i` derruba, além do
  drop normal, uma peça ilusional a **0,25%**, a **Pedra Ilusional** (25271) a
  **0,1%** e o **Cubo do Labirinto** (100423) a **0,05%**. Cada monstro tem a
  sua peça: Bafinho e Talo derrubam o Brilho Ilusional, Sorrateiro e Poporing
  o Bazerald, os dois Mantis a Retalhadora, Mosca e Ghostring a Tae Goo Lyeon.
  Isso mora em `map_drops.yml`, e aqui tem uma dobra: **drop de mapa não passa
  pela taxa do servidor** (§5), e o nosso `db/guerra/map_drops.yml` é gerado
  por `escala_drops_de_mapa.py` como espelho 50x do arquivo do vendor — que
  não tem o `prt_mz03_i`. Ou seja: **não basta acrescentar, é preciso decidir
  onde o nosso lado do mapa vive** antes de escrever a primeira linha;
- **as missões diárias e semanais.** O Andrea dá as diárias
  (`prt_maze01 97,21`), a Agnes as semanais (`97,25`) e o Silvano recebe o
  relato (`101,25`). As doze missões e as recompensas estão na página do
  bROwiki, e o dono tem os prints;
- **a fabricação.** A Esmeralda (`prt_fild01 141,367`) troca equipamento +9
  mais Pedras Ilusionais pelas oito peças ilusionais. Exige refino +9 e, em
  alguns casos, cova;
A **missão de acesso saiu desta lista**: foi escrita na tarde do mesmo dia, a
pedido do dono, e está no `HISTORICO.md`.

**Os quatro Noviços estão sem habilidade nenhuma.** Eles não têm monstro
original de onde copiar, e o divine-pride publica a lista deles (a Agnes tem
Pneuma, Chain Heal, Heal, Silêncio, Diminuir Agilidade, Muralha Sagrada,
Teleporte e Golpe Fatal) — falta transcrever as colunas de taxa e estado para
o `mob_skill_db`. Não impede nada: hoje eles batem e só.

### E há uma ponta solta do vendor, que não é nossa

A quest **3465** ("Illusion of Labyrinth 100 Kills") está **comentada** no
`db/re/quest_db.yml` do rAthena, porque os alvos dela eram monstros que não
existiam. Agora existem. Enquanto ela estiver comentada, o **Terrian**
(`prt_fild01 131,364`, arquivo do vendor, hoje no ar) dá uma missão que faz
`setquest 3465` de uma quest que o servidor não conhece. Descomentá-la é uma
linha do nosso lado (`db/guerra/quest_db.yml`), mas **quest que o cliente não
conhece derruba o cliente** (§5) — então antes disso é preciso passar pelo
`monta_missoes_da_ordem.py`, ou confirmar que este cliente já tem a 3465.


## 1aj. A Coroa da Fé Plena — falta o patch, o deploy e ver em jogo (2026-09-12)

Pedido do dono: dois itens. **Entrou um**, e o que falta dele são os três
passos de sempre. O outro está parado por falta de arte, logo abaixo.

**Pronto e no git:** a entrada do `itemInfo.lua` (`instala_item.py`), o `Name`
do servidor em português (`nomes_pt_item_db.py`), a linha do Chapeleiro em
`npc/guerra/mercado_contemporaneo.txt` e o `Buy: 1` do
`db/guerra/item_db_lojas.yml`. Os 8 arquivos de arte já estavam no cliente.

**Falta, na ordem:**

1. **os dois recarregadores, nesta ordem** — `@reloaditemdb` e **depois**
   `@reloadscript`. Invertido, o item novo some da vitrine sem erro nenhum
   (§5);
2. **fechar e reabrir o cliente** — o `itemInfo.lua` só é lido na
   inicialização, e sem isso a peça aparece sem nome na própria loja;
3. **o deploy** (`implanta.sh`, do Mac), para a linha da loja e o `item_db`.
   É o único passo que falta para a peça aparecer na vitrine — o lado do
   cliente já está no ar.

**O patch JÁ FOI**, a pedido do dono no mesmo dia: **patch 0026**, *"Coroa da
Fe Plena no Chapeleiro"*, 2.576.947 bytes, sha256 `0826ad03…`, publicado e
conferido no ar — `lista.txt`, `novidades.txt` e o zip respondendo 200. Se a
Stella Gratia for destravada depois, ela sai num patch novo: número não se
reaproveita.

**O nome e a frase de sabor são invenção nossa, e é o único ponto aberto de
gosto.** *"Coroa da Fé Plena"* para o `FullFaith_Crown_US`. O bRO não tem o ID
e o ROenglishRE também não — não havia entrada em língua nenhuma para
traduzir, e é a primeira vez que isso acontece (ver `HISTORICO.md`). Os bônus
da descrição saíram do `Script:` do vendor e não são gosto: cada linha foi
escrita com a expressão que o bRO usa para aquele bônus.

### A Stella Gratia (480503) está parada, e a decisão é do dono

Ela é `Costume_Garment` (iria para o Manteleiro) e **não tem um arquivo de
arte em GRF nenhum desta máquina** — nem o manto, nem os 4 arquivos de item.
O bRO conhece só o nome da pasta (`ROBE_Stellar_Gratia`, View 248) e não tem a
pasta. Pôr assim entrega caixa de erro ao jogador (§4.4).

Sobram duas saídas, e as duas são decisão dele:

- **dar a ela o desenho de outro manto** — é o que o `View:` de
  `db/guerra/item_db.yml` já faz para os doze mantos reapontados, e o custo é
  um dos 28 slots doadores que restam. A peça deixaria de parecer o que o nome
  diz;
- **deixá-la fora**, como está a Ferramenta Mágica de Gelo (490029) desde
  2026-08-20, pelo mesmo motivo.

Não há terceira: a arte não existe ao nosso alcance, e trazê-la de fora do bRO
é o que a §4.3 proíbe.

## 1ak. Oito itens com o nome em inglês só no servidor (achado em 2026-09-12)

Achados de passagem ao rodar o `nomes_pt_item_db.py`. **Nenhum foi tocado** —
mexer neles é decidir o nome de oito peças, e não era o pedido.

Nos oito o cliente desenha português e o `item_db` responde inglês, então
`getitemname()` num diálogo de NPC diz uma coisa e a bolsa do jogador diz
outra:

| id | servidor | cliente |
|---|---|---|
| 6814 | `Swordman Soul` | Alma de Espadachim |
| 6815 | `Merchant Soul` | Alma de Mercador |
| 6816 | `Thief Soul` | Alma de Gatuno |
| 6817 | `Mage Soul` | Alma de Mago |
| 6818 | `Archer Soul` | Alma de Arqueiro |
| 6819 | `Acolyte Soul` | Alma de Noviço |
| 13139 | `Blue Gun` | Revólver de Oxum |
| 2979 | `Strawberry Decoration` | Morango Cristalizado |

**A causa é a mesma do Amuleto de Ziegfried**, que foi consertado no mesmo dia
(ver `HISTORICO.md` e a §5): os oito têm bloco em `db/guerra/item_db.yml` sem
`Name:`, e o `nomes_pt_item_db.py` pula todo id daquele arquivo. O conserto é
uma linha `Name:` em cada bloco — ou ensinar o script a pular só quem
**declara** `Name:`, que resolveria os oito de uma vez e é a saída mais limpa.

## 1al. A leva de 2026-09-13 — falta ver em jogo, o patch e o deploy

Tres itens consertados, doze fora das lojas e dez dentro (ver `HISTORICO.md`).
**Tudo escrito, o map-server local subiu limpo e o `valida_visual.py` da 0
faltando nos treze** — o que falta e o que esta maquina nao alcanca sozinha.

### 1) Ver em jogo (no cliente de DEV, `GuerraDoEmperium.exe`)

O que vale a pena conferir, em ordem de risco:

- **Escudo de Carvao (460046)**: abrir a janela de encaixe de carta com ele
  equipado ou na mochila. Nao deve mais aceitar carta. Lembrar da §4.7 — a
  conta de teste e grupo 99 e ignora travas de item, mas cova nao e trava, e
  aqui ela nao existe mais.
- **Luvas Militares (490183)**: cacar um pouco com [Isca Magica] nv.5 e nao ver
  diamante nenhum. A ausencia e dificil de provar, entao o sinal mais barato e
  o outro lado: o resto do item tem de continuar funcionando (VIT +7, os tres
  bonus de habilidade).
- **Epitafio (450222)**: os bonus mudaram de familia inteira. O que se ve na
  janela de status e o `bAllStats,10` no +7 e a velocidade no +5.
- **Elmo de Detale (400019)**: e chapeu de topo com View 1917, e View novo e o
  que costuma falhar. **Se ele nao desenhar na cabeca**, o caminho e
  `estende_accessoryid.py --id 400019 --grf <bRO>` e depois
  `instala_visual.py` — a arte esta 8 de 8, entao o que faltaria seria a
  entrada de tabela.
- **Os quatro Selos (420210, 420213, 420220, 420269)**: equipar os quatro. Tres
  deles ganharam View novo nesta rodada (2374, 2383 e 2448).
- **Os quatro calcados Fantasma (470294, 470298, 470320, 470322)**: nome e
  icone certos na loja, e o `[1]` no nome.

### 2) O patch de cliente — montado nao, so conferido

**Seis mudancas desta rodada moram em `C:\GuerraDoEmperium\cliente\` e nao vao
pelo deploy** (§4.18). O ensaio ja foi rodado e sao **35 arquivos, 23,6 MB
crus**: o `itemInfo.lua` (cinco entradas novas), o `accessoryid.lub` e o
`accname.lub` (os tres View novos) e 32 arquivos de arte.

O comando esta pronto, com as notas que a §4.24 exige:

```
python ferramentas/monta_patch.py --nome "Dez itens novos nas lojas de Prontera" \
    --nota "Elmo de Detale [1]" \
    --nota "Selo de Copas, Selo de Espadas, Selo de Ouros e Selo de Bastoes" \
    --nota "Bota Fantasma [1], Sapatilha Fantasma [1], Caneleira Fantasma [1] e Sapato Fantasma [1]" \
    --nota "Adereco da Celine [1]" \
    --desde 2026-09-13
ferramentas/publica_patch.sh
```

**Nao foi montado de proposito**: a receita §11 manda testar em jogo antes, e o
numero de um patch nunca se reaproveita. O ensaio (`--verificar`) nao gastou o
0027.

**O que NAO precisa de patch, e vale saber**: o Escudo de Carvao. Ele foi o
unico dos tres consertos em que o cliente ja estava certo — o
`ajusta_covas_do_cliente.py --conferir` confirma as duas metades de acordo com
zero byte gravado.

### 3) O deploy — tentado daqui, e parado pelos dois motivos de sempre

Servidor: `db/guerra/item_db.yml`, `db/guerra/item_combos.yml`,
`db/guerra/item_db_lojas.yml`, `db/re/item_db_equip.yml` (os nomes do
`nomes_pt_item_db.py`) e `npc/guerra/mercado_contemporaneo.txt`. **Tudo
commitado e no `main`** (`e484570` e `8c7d1cb`), entao no Mac e so
`ferramentas/implanta.sh`.

O `implanta.sh` foi chamado daqui em 2026-09-13 e parou **antes de tocar no
servidor**, nos dois pontos que o `ARMADILHAS-INFRA.md` ja descreve:

1. **o pre-voo reprovou 24 arquivos por `\r`** — falso positivo do Windows. Ele
   mede o diretorio de trabalho, e com `* text=auto` o checkout daqui entrega
   CRLF de proposito. O que o Linux recebe e o **indice**, e ele e LF: o
   `git ls-files --eol` responde `i/lf w/crlf` para os 24. Conferido item a
   item nesta rodada, inclusive no `mercado_contemporaneo.txt`.
2. **e mesmo passando, a chave desta maquina e `ragnarok`, nao `root`** — ela
   existe so para o `publica_patch.sh`. O deploy sai do Mac, com a chave de la.

Nada foi enviado, e nenhum deploy parcial aconteceu.

### 4) ~~Uma decisao que ficou para o dono~~ — resolvida em 2026-09-17

O Pingente da Celine (490482) **voltou ao Acessorista** por pedido do dono,
na leva de 2026-09-17 (`HISTORICO.md`), e o conjunto com o Broche (28572)
volta a estar inteiro na mesma vitrine. Sai com o deploy da §1ap.

---

## 1am. As cores de roupa — patches 0028 e 0029 no ar, falta o deploy (2026-09-14)

Estado por destino (§0 do `RECEITAS.md`), depois das duas rodadas
(`HISTORICO.md`, seções de 2026-09-13 e 2026-09-14):

| o quê | onde mora | estado |
|---|---|---|
| 4116 palettes (pastel), tabela do estilista, exe destravado | cliente | **patch 0029 publicado** |
| `max_cloth_color: 15` | `conf/guerra/battle_guerra.txt` | commitado (ontem); **falta `implanta.sh` (Mac) + `@reloadbattleconf`** |
| `db/guerra/stylist.yml` + rodapé em `db/re/stylist.yml` | servidor | commitado; **falta `implanta.sh` + `@reloadscript`** |
| Edgard `.teto = 3` + dica do Xanin | `npc/guerra/xanin_e_edgard.txt` | commitado; **falta `implanta.sh` + `@reloadscript`** |

**Os dois recarregadores são obrigatórios e são dois.** O `@reloadscript`
recarrega o NPC **e** o `stylist_db` (o `npc_reload` chama os dois), mas não
o `battle_guerra.txt`; sem o `@reloadbattleconf` o `pc_changelook` capa em 7
calado — cor 8..12 sairia igual à 7.

**Enquanto o deploy não sai**, quem já baixou o 0029 vê a estilista listar
13 cores e o servidor recusar as 8..12 (não existem no yml de produção):
cobra nada, muda nada. O Edgard de produção ainda oferece 0..15 de graça
(o script de lá é o do 0028) — é o único efeito colateral, e some no deploy.

## 1an. Quest das cores nobres — branco, cinza e preto (2026-09-14)

Decisão do dono em 2026-09-14: as cores de roupa **13 (branco), 14 (cinza)
e 15 (preto)** são as "cores nobres" e **não se compram** — vão ser
conquistadas por uma quest que ainda não existe. As palettes já estão no
cliente (patch 0028/0029), o `max_cloth_color` já é 15, e nada as oferece:
o Edgard para na 3 e a estilista na 12 (`db/guerra/stylist.yml` e
`ferramentas/estende_estilista.py`, `CORES_NOVAS = range(8, 13)`).

O que a quest precisa entregar é só um `setlook LOOK_CLOTHES_COLOR, 13`
(ou 14, 15) no fim — o resto é história. Duas ressalvas para quem escrever:
- **a cor não é item**: quem tinge de outra cor depois (Edgard, estilista)
  perde a nobre e não tem como voltar sozinho. A quest precisa decidir se
  é conquista permanente (uma variável de personagem que um NPC consulta
  para retingir de graça) ou um prêmio de uma vez;
- a §4.21: o jogador precisa saber que conquistou — a cor aparece na hora
  pelo `setlook`, então esse caso é o fácil.

Falta o dono desenhar a quest. Sem prazo.

## 1ao. Habilidades — o que sobrou da varredura de nomes (2026-09-16)

Os patches 0030 (nomes) e 0031 (descrições) levaram a tradução (ver
`HISTORICO.md`, 2026-09-16). Ficou uma coisa, mais o deploy do item 2:

1. ~~A descrição~~ — feito no mesmo dia, patch 0031 (`HISTORICO.md`).
2. ~~O diálogo dos NPCs~~ — feito no mesmo dia: só dois nomes apareciam
   (`Signum Crusis`, `Mind Blaster`), corrigidos nos `.cat` e reaplicados;
   falta o **deploy** (`HISTORICO.md`).
3. **Relatório de números por habilidade** (o pedido de "funcionam da mesma
   forma"). O servidor do bRO não se lê; o que se lê é a tabela por nível
   da descrição do bRO (área, alcance, SP, nível máximo) contra o
   `skill_db.yml`. Pega diferença de número, não de comportamento — modo de
   mira (cursor vs. instantâneo vs. chão) mora no **exe** de cada cliente,
   sem tabela, e o nosso exe é kRO 2021-11-03 enquanto o rAthena implementa
   rebalanceamentos posteriores. Só a tela decide esses.

E uma sobra menor: 22 títulos de dica discordam da janela **fora** do
conjunto do bRO (4ª classe do ROenglishRE, `CR_ALCHEMY` "Alquimia" ×
"Alchemy"). Não vieram do bRO, então a ferramenta não os toca; ficam.

## 1ap. Sete itens nas lojas — patch 0032 no ar, falta o deploy e ver em jogo (2026-09-17)

A leva dos dez (`HISTORICO.md`, 2026-09-17): sete entraram, três já estavam.
Estado por destino (§0 do `RECEITAS.md`):

| o quê | onde mora | estado |
|---|---|---|
| entrada do Chicote Vibrato no `itemInfo.lua` + 4 arquivos de arte | cliente | **patch 0032 publicado** |
| 580069 e 18795 em `db/guerra/item_db.yml` | servidor | commitado; **falta `implanta.sh` (Mac) + `@reloaditemdb`** |
| `db/guerra/item_db_lojas.yml` (o `Buy: 1` dos sete) | servidor | commitado; **falta `implanta.sh` + `@reloaditemdb`** |
| as quatro linhas de `shop` do `mercado_contemporaneo.txt` | servidor | commitado; **falta `implanta.sh` + `@reloadscript`** |

**Os dois recarregadores são obrigatórios, e nesta ordem:** `@reloaditemdb`
antes do `@reloadscript`. Ao contrário, o `npc_parse_shop` descarta o 580069 e
o 18795 da vitrine por não estarem no `item_db` em memória (`CLAUDE.md` §5),
calado.

**Enquanto o deploy não sai**, quem já baixou o 0032 não vê nada de diferente:
os sete só existem na vitrine de produção depois do `@reloadscript`, e o
Chicote Vibrato só existe no servidor depois do `@reloaditemdb`. É a
assimetria segura — patch antes do deploy não quebra nada.

### O que olhar em jogo (cliente de DEV, `GuerraDoEmperium.exe`)

- **Chicote Vibrato (580069)** — o único que faltava dos três lados. Comprar
  no Senhor das Armas, equipar numa Andarilha e ver o desenho na mão (o
  recurso é `Woe_Whip2_Z`, o mesmo do bRO). O `[Investigar]` da descrição
  virou `bDefRatioAtkClass`, o mesmo do Arame Farpado (1993): não há como
  ver na tela, só no dano contra alvo de DEF alta.
- **Boné com Asinhas (18795)** — o servidor não o conhecia; o cliente já
  tinha tudo. Equipar e ver se a cabeça desenha (View 913).
- **Viola (32108) e Banjo Negro (32107)** — são de Menestrel (`Gender:
  Male` no vendor); a conta de teste do sexo errado não equipa, e isso é o
  esperado, não defeito.

## 1aq. Os sete relatos de 2026-09-22 — só falta o deploy, e uma varredura aberta

Os sete estão decididos. O relato e a medição de cada um estão no
`HISTORICO.md` (2026-09-22); aqui fica o que ainda não chegou ao jogador.

### O que espera o `implanta.sh` (Mac)

Quatro mudanças de **servidor**, nenhuma de cliente — nada disto precisa de
patch novo.

| o quê | onde mora | recarregador |
|---|---|---|
| Mitra do Florescer (400566): o `bonus bAllStats,10` sai do refino | `db/guerra/item_db.yml` | `@reloaditemdb` |
| Mente Maligna (7583): as sete travas de comércio vão a `false` | `db/guerra/item_db.yml` | `@reloaditemdb` |
| Suplemento Alimentar (100371): passa a dar um grau de intimidade | `db/guerra/item_db.yml` | `@reloaditemdb` |
| Abyss Lakes 4 sai do menu da Teletransportadora | `npc/guerra/teletransportadora.txt` | `@reloadscript` |

**O patch 0033 já está no ar** e resolve a Fragrant Flowers sozinho — aquele
lado não depende do deploy.

### O que olhar em jogo (cliente de DEV, `GuerraDoEmperium.exe`)

- **Mitra do Florescer** — equipar no **+0** e conferir que os seis atributos
  sobem 10. No **+9** eles têm de continuar subindo 10, e **não 20**: a
  correção *move* a linha, não a duplica, e 20 seria o sinal de que alguém a
  duplicou.
- **Mente Maligna** — os quatro caminhos, porque são guardas diferentes no
  C++: pôr na Kafra, trocar com outro personagem, **pôr no carrinho** e abrir
  loja de mercador com ela. Os dois últimos são o pedido, e falham por motivos
  separados se só uma das bandeiras tiver pegado.
- **Suplemento Alimentar** — usar com homúnculo invocado e ler o `dispbottom`
  com os dois números; o "depois" tem de cair **exatamente** num dos seis
  degraus (400, 1100, 10100, 25100, 75100, 91100) ou em 100000. Usar **sem**
  homúnculo tem de devolver o item com a recusa escrita.
- **Teletransportadora** — o menu de Abyss Lakes tem de mostrar **três**
  opções, e a 3ª continuar indo para `abyss_03` 116,27. Se aparecer quatro, o
  `@reloadscript` não rodou.

### 1aq-f. Os 31 itens obteníveis que ainda derrubam o cliente

`python ferramentas/varre_arte_de_item.py` lista os que sobraram depois do
patch 0033. **Nenhum deles tem arte no GRF do bRO** — os ids ou não existem
lá, ou existem sem arte. São três famílias:

- **os dezessete de conteúdo novo do kRO** (1001077, 1001078, 1001079, 1001085
  e os treze 1001424..1001436): gemas e cristais elementais. Caem de monstro,
  e o `identifiedResourceName` deles é o próprio AegisName em ASCII
  (`Hot_Water_Drop_Gem`) — sinal de entrada gerada pelo `completa_iteminfo.py`
  sobre id que o bRO não tem;
- **as oito caixas de arma** (16424..16431) mais as duas de 16418 e 16419,
  que aparecem em linha de loja;
- **os avulsos**: Bronze Coin (7915), Silver Coin (7916), Crimson Poncho
  (2597) e o Cabelo de Pipoca (5054, este só o ícone grande — não é modal).

A saída é a mesma da flor: apontar o `resourceName` para uma arte que o
cliente já tem. **São 31 escolhas de desenho, e é por isso que estão aqui e
não feitas** — cada uma é uma substituição, e substituir 31 de uma vez sem
alguém olhar produz item com desenho errado em série.

Uma alternativa mais barata para a família das gemas: como são todos
minério/cristal, uma arte só serve para os dezessete, e a diferença entre
eles já está no nome.

## 1ar. Os sete itens do pedido do jogador — só falta o deploy (2026-09-22)

**Conferido em jogo pelo dono em 2026-09-22**, e o patch 0034 está no ar. O
caso inteiro está no `HISTORICO.md` (2026-09-22); aqui fica só o que ainda
não chegou ao jogador.

### O que espera o `implanta.sh` (Mac)

Três mudanças de **servidor**. Nada de cliente — o patch 0034 já levou o
`itemInfo.lua`, e a arte dos sete foi na base de 2026-08-16.

| o quê | onde mora | recarregador |
|---|---|---|
| Guitarra Vibrato (570069) + os seis `Name:` dos Manuscritos | `db/guerra/item_db.yml` | `@reloaditemdb` |
| o `Buy: 1` dos sete | `db/guerra/item_db_lojas.yml` | `@reloaditemdb` |
| as duas linhas de `shop` (Senhor das Armas e Acessorista) | `npc/guerra/mercado_contemporaneo.txt` | `@reloadscript` |

**Os dois recarregadores são obrigatórios, e nesta ordem:** `@reloaditemdb`
antes do `@reloadscript`. Ao contrário, o `npc_parse_shop` descarta o 570069 da
vitrine do Senhor das Armas por ele não estar no `item_db` em memória
(`CLAUDE.md` §5), calado. Os seis Manuscritos já existem no vendor e sobrevivem
à ordem errada, mas apareceriam com o nome em inglês do servidor.

---

## As três habilidades de Sobrevivente — falta a missão, o NPC e a trava (2026-09-22)

A mecânica está pronta e **fechada para o jogador de propósito**: as três
passivas existem no servidor, funcionam, e não há como obtê-las sem GM. Foi o
pedido do dono — *"os jogadores ainda nao podem saber"*. O que foi feito está no
`HISTORICO.md` (2026-09-22) e a regra que saiu dali é a §4.27 do `CLAUDE.md`.

| Id | Habilidade | O que dá |
|---|---|---|
| 239 | Sobrevivente Pragmático | AGI +20, peso +2000 |
| 240 | Sobrevivente Astuto | INT +20, ATQM +100 |
| 241 | Sobrevivente Caótico | todos os atributos +10, ATQ +100 |

Testar hoje: `@questskill 239` (ou 240, 241) concede; `@lostskill 239` tira.

### 1. A missão e o NPC que ensina

O dono disse que virão numa conversa seguinte, e que aí as duas pontas se ligam.
Nada a fazer até lá — **mas duas coisas precisam estar na mesa quando for**:

- **a trava de exclusividade.** A decisão é que o jogador escolhe **uma** das
  três. Essa trava **não está no C++**, e é decisão consciente: ela pertence a
  quem concede. Hoje, quem receber duas soma as duas — que é o que permite testar
  cada uma isolada. O NPC da missão é que tem de recusar a segunda, e a pergunta
  que vem junto é se a escolha pode ser refeita depois (e a que custo).
- **a §4.26**, se a missão for trazida do bRO: conteúdo que o bRO tranca atrás
  de missão de acesso entra trancado.

### 2. Nada disso chegou ao jogador, e não deve chegar ainda

O nome, a descrição e o ícone das três estão **só no cliente desta máquina**,
instalados por `ferramentas/instala_habilidades_sobrevivente.py`. **Nenhum patch
foi publicado**, e é o que mantém as três invisíveis: um jogador que abrisse o
`skillinfolist.lub` do próprio cliente leria os três nomes.

Quando a missão sair, o patch precisa levar `data\luafiles514\lua files\
skillinfoz\` (os dois `.lub`) e os seis `.bmp` de ícone — e a ferramenta tem de
ser rodada **antes** de montar o patch, porque qualquer `traduz_ptbr.py skills`
no meio do caminho desfaz as três calado (`ARMADILHAS-CLIENTE.md`).

### 3. O que o deploy espera

Só servidor, e só quando a missão existir — não há pressa, porque sem NPC
ninguém obtém as três:

| o quê | onde mora | recarregador |
|---|---|---|
| o cadastro das três | `db/guerra/skill_db.yml` + o rodapé de `db/skill_db.yml` | `@reloadskilldb` |
| o efeito | `src/custom/habilidades_sobrevivente.hpp` + 2 chamadas em `src/map/status.cpp` | **recompilar** |

### 4. Sobram duas vagas de habilidade

`MAX_SKILL` é 1641 (`src/common/mmo.hpp:92`) e há 1639 em uso. A quarta
habilidade própria exige aumentar o define e recompilar os **quatro** binários —
`mmo_charstatus::skill[MAX_SKILL]` é estrutura compartilhada. Vale saber antes de
prometer a quarta, não depois.
