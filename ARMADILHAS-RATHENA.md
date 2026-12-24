# Armadilhas: db/, conf/ e C++ do rAthena

Bancos em YAML, recarregadores, item_db, guardas do C++, operação dos quatro servidores.

**Este arquivo é um dos seis cadernos de armadilhas do projeto.** O índice de
todos eles — uma linha de gatilho por armadilha, com o caderno onde o caso
está contado por inteiro — está na §5 do `CLAUDE.md`. **Leia aqui a entrada
que o gatilho apontar**; ler o caderno inteiro não é para ser preciso.

As entradas abaixo produziram diagnóstico falso e custaram retrabalho. Cada
uma traz o sintoma, a causa medida (com arquivo e linha, quando existe) e a
saída — e a medição é o que separa esta lista de um palpite. **Armadilha
nova se escreve nas duas pontas:** o caso aqui, o gatilho na §5.

---

- **Em `db/refine.yml`, `Level:` é 1-based e NÃO é o refino do item.** O leitor
  faz `refine_level -= 1` — comentário *"Database is 1 based, code is 0 based"*
  em `status.cpp:189` — e compara com o refino **atual**. `Level: 7` é a
  tentativa de sair do +6 para o +7. Ler o número como refino atual erra por um
  na tabela inteira, e o erro não se denuncia: a tabela continua fazendo
  sentido, só está deslocada. Foi por isso que a Bênção do Ferreiro pareceu
  "desativada" em 2026-08-07.

- **`invalidWarning` no leitor de YAML diz "skipping" e descarta o registro
  inteiro.** No `RefineDatabase::parseBodyNode` (`status.cpp:183`), um nível de
  refino acima do `MAX_REFINE` emite *"Refine level %hu is invalid, skipping"*
  e cai num `return 0` que joga fora o **grupo todo**, não a linha. Baixar o
  `MAX_REFINE` sem cortar os níveis do `.yml` desliga o refino de Armor e
  Weapon inteiros, com um aviso no log que parece inofensivo. O mesmo padrão
  aparece nos outros `parseBodyNode`.

- **Em `conf/groups.yml`, `false` não desliga nada.** Herança de grupo é um OU
  binário aplicado **depois** do parse (`pc_groups.cpp:275`,
  `permissions |= otherGroup->permissions`). Permissão que o pai concede, o
  filho não consegue tirar — `attendance: false` no `Super Player` é letra
  morta, porque ele herda do `Player`, que a concede. Ler a linha e concluir
  "esse grupo não tem" dá diagnóstico invertido.

- **Equipamento ilusional não está no `Drops:` do monstro: é DROP DE MAPA — e
  drop de mapa NÃO passa pela taxa do servidor.** São dois enganos em fila, e o
  segundo é o caro. O primeiro: procurar a Espada Ilusional (13469) no
  `mob_db` do Congelador Ominoso devolve **zero**, o que parece item que não
  cai de nada; ela mora em `db/re/map_drops.yml`, um banco separado, indexado
  por **mapa** e processado no fim do `mob_dead` (`mob.cpp:3372`, "Process map
  specific drops") — e para monstro dentro de instância a busca é pelo
  `instance_src_map`, o mapa-molde. O segundo: o `mob_getdroprate` chamado ali
  (`mob.cpp:3388`) só aplica bônus de LUK e de equipamento do jogador. Os
  `item_rate_*: 5000` de `conf/guerra/battle_guerra.txt` **não alcançam campo
  nenhum daquele arquivo**, e o cabeçalho do próprio `map_drops.yml` diz isso
  numa linha em inglês: *"These drops are unaffected by server drop rate"*.
  Consequência medida em 2026-08-18: num servidor de 50x, o ramo ilusional
  inteiro rodava a **1x** — a espada a 0,025% por Congelador Ominoso (549.071
  de HP) e a Pedra da Ilusão a 0,010%, com a troca oficial pedindo **cem**
  pedras. Nada estava quebrado, então nada aparecia no log; o sintoma é
  indistinguível de azar. Corrigido por `db/guerra/map_drops.yml`, gerado por
  `ferramentas/escala_drops_de_mapa.py`.
  **E o teto de `Rate` não é cortado, é recusado:** acima de 100000 o
  `parseDrop` devolve `false` e o `parseBodyNode` descarta o **mapa inteiro**
  (`mob.cpp:7072`) — com os drops já lidos daquele mapa aplicados, ou seja um
  override pela metade. Quem multiplicar taxa daquele arquivo põe o `min()` no
  gerador.

- **`Drops:` num override de `mob_db` só ACRESCENTA — os drops do vendor
  continuam todos, e `Rate: 0` é recusado.** O `MobDatabase::parseDropNode`
  (`src/map/mob.cpp`) só sobrescreve uma entrada quando ela traz `Index`; sem
  `Index`, cada item do nosso `Drops:` vira entrada **nova** no fim da lista
  (até `MAX_MOB_DROP`). Então um override que "troca" os drops de um monstro
  por um item só entrega o item novo **mais** todos os antigos, e nada no log
  avisa. A saída que parece óbvia — redeclarar cada `Index` com `Rate: 0` —
  não passa: o `asUInt16Rate` (`src/common/database.cpp:321`) diz *"needs to
  be at least 1"* e devolve `false`, e o registro do monstro inteiro cai.
  Redeclarar com o item novo em todo `Index` daria N sorteios do mesmo item.
  **O jeito é o `db/mob_item_ratio.yml`**, e é por isso que ele ganhou
  enxerto em 2026-12-23: `Ratio: 0` com o monstro na `List` faz o
  `mob_db.loadingFinished` apagar o drop (*"remove the item if the rate of
  item_dropratio_adjust is 0"*), antes de qualquer sorteio ou roubo. Ele roda
  depois do `mob_db` no `mob_load`, por isso funciona. Cuidado com a chave,
  que é o **item**: uma entrada por item, um `Ratio` para todos os monstros da
  `List` — e item sem `List` vale para o servidor inteiro. Caso vivo: o
  Poring Noel do Evento de Natal, que tinha oito drops e devia ter um.

- **Monstro de nível BAIXO dropa pela METADE para jogador de nível alto, e
  nada avisa.** Com `RENEWAL_DROP` ligado (`src/config/renewal.hpp:45`) o
  `mob_dead` multiplica todo drop pelo `pc_level_penalty_mod`
  (`src/map/pc.cpp:13341`), que lê a tabela `Type: Drop` de
  `db/re/level_penalty.yml` pela diferença *nível do monstro − nível do
  jogador*. A tabela para em −16 = **50%**, e o `PenaltyDatabase::loadingFinished`
  repete o último valor para todo o resto — então um bicho de nível 3 morto
  por qualquer um acima do 19 dropa a metade do que a conta "taxa × Rate"
  promete. A conta continua parecendo certa, e o sintoma é indistinguível de
  azar. Caso vivo: o Poring Noel (2026-12-24) foi desenhado para 20% e dava
  10%; o dono relatou *"matei 10 e nada"*. A saída é o modo
  `FixedItemDrop: true` no override do monstro, que é a única coisa que o
  `pc_level_penalty_mod` olha para pular a tabela — **não** desliga a taxa de
  50x do servidor. O leitor de `Modes:` mescla bit a bit
  (`mob.cpp`, `MobDatabase::parseBodyNode`), então acrescentar o modo não
  apaga os outros. O `@mobinfo` já mostra a taxa com a penalidade de quem
  pergunta (`atcommand.cpp:8150`) — é a sonda mais barata.

- **Em `TimeLimit` de quest, o `+` é o que decide o significado.** `+3h` é
  intervalo (três horas a partir de agora); `6h`, sem o sinal, é **hora
  exata** — o `quest_time()` (`quest.cpp:554`) devolve o próximo 06:00, hoje
  ou amanhã. Os dois caminhos saem do mesmo campo (`quest.cpp:71`), e trocar
  um pelo outro dá um prazo plausível e errado. Reset diário não precisa de
  temporizador: é a forma sem `+`.

- **`MAX_QUEST_OBJECTIVES` é 3** (`src/common/mmo.hpp:111`). Um quarto alvo
  numa quest emite *"Targets list exceeds the maximum"* e cai no mesmo
  `return 0` de sempre, que descarta a **quest inteira** — não o alvo a mais.
  O mesmo vale para `Mob:` com AegisName inexistente (`quest.cpp:132`).

- **A descrição do item na tela discorda do script do servidor — no NÚMERO, não
  só na presença.** A descrição vem do `itemInfo` do cliente, que é a tradução
  do kRO de 2021; o efeito vem do `Script:` do `item_db` do nosso rAthena, que é
  outra revisão. Caso vivo em 2026-08-09: a **Capa do Comandante** (20925) diz
  na tela *"Resistência as raças Humano e Doram +5%"* e o script dá
  `bonus2 bSubRace,RC_Player_Human,3` — 3, e nada para Doram. Somar resistência
  lendo a tela dá um total plausível e errado, e a diferença não aparece em
  lugar nenhum. **Conta de efeito se fecha no `item_db`.**
  *Esta capa foi consertada em 2026-08-10* (override no `db/guerra/item_db.yml`,
  do lado do servidor) — quem for conferir hoje acha 5, e a armadilha continua
  valendo para todo o resto do `item_db`.
  **O caso mais caro dessa família já tem trava própria: o "Indestrutível".**
  Ali a diferença não é de número — a peça quebra e some. Ver §4.19 e
  `ferramentas/marca_indestrutiveis.py`.

- **Desligar um arquivo de castelo do rAthena leva 17 BANDEIRAS junto, e nada
  no log diz isso.** Cada `npc/guild/<castelo>.txt` define, além do Emperium e
  do Gerente, **quatro bandeiras no feudo, doze dentro do castelo e uma na
  cidade** — nos dezenove que desligamos em 2026-08-13 eram **279 bandeiras em
  27 mapas**, incluindo Prontera, Geffen, Payon e Al De Baran. Bandeira que
  some não emite aviso; quem percebeu foi o dono, na tela. **Ao comentar
  qualquer `npc:` de castelo, contar o que mais estava naquele arquivo.** A
  boa notícia é que bandeira **não é atrelada ao castelo**: o que a prende é
  uma linha, o `FlagEmblem GetCastleData("<mapa>", CD_GUILD_ID)`, e trocar o
  mapa ali faz a bandeira hastear outro clã (ver
  `npc/guerra/bandeiras_do_feudo.txt`).

- **`DropEffect: CLIENT` no `item_db` NÃO é "sem efeito" nem "o padrão" — é
  uma escolha que este cliente resolve desenhando NADA, e ela já está em 1882
  itens do vendor.** O campo tem sete valores, e o 1 (`CLIENT`) quer dizer
  literalmente *"decide voce, cliente"*; os outros nomeiam um pilar de cor.
  O `db/re/` do nosso rAthena declara `DropEffect: CLIENT` em 1882 itens —
  **quase toda carta entre eles** —, e o cliente de 2021-11-03 decide não
  desenhar. Consequência que engana sozinha: código que trate "campo diferente
  de `NONE`" como "o item já escolheu" desliga a própria regra em silêncio,
  para exatamente os itens que mais importam. A guarda certa é
  `> DROPEFFECT_CLIENT`, nunca `!= DROPEFFECT_NONE`. Custou três hipóteses
  erradas em 2026-08-17 (`src/custom/brilho_da_carta.hpp`).

- **`ShowInfo` NÃO chega ao `log/map-msg_log.log`.** O `console_msg_log` deste
  servidor é **3** (`conf/import/map_conf.txt`), e a escala é 1 = Warning,
  2 = Error/SQL, 4 = Debug — **informação não tem bit**, em nenhum valor. Ou
  seja: sonda escrita com `ShowInfo` imprime só na **janela** do map-server, e
  quem for ler o arquivo conclui que a sonda não rodou — diagnóstico invertido
  sobre código que está funcionando. Sonda que precise ir para o arquivo usa
  `ShowWarning`.
  **E dá para ler a janela sem pedir print:** `AttachConsole(<pid do
  map-server>)` mais `ReadConsoleOutputCharacterW` sobre o `CONOUT$` devolve o
  buffer de tela inteiro. Foi o que fechou o caso do brilho de carta em
  2026-08-17, depois de o arquivo de log ter vindo vazio duas vezes.

- **Trocar `Locations` de um item com o servidor NO AR deixa o item
  INEQUIPÁVEL até o jogador relogar — e a mensagem culpa o item.** O cliente
  guarda o `location` de cada item do inventário de quando a lista lhe foi
  enviada (`clif_inventorylist` manda `pc_equippoint`, `clif.cpp:3092`), e ao
  equipar ele **manda essa posição de volta** (`clif_parse_EquipItem` repassa o
  `p->position` cru). O `pc_equipitem` então testa `!(pos & req_pos)`
  (`pc.cpp:12064`): com o servidor já dizendo `Acc. Direito` e o cliente ainda
  pedindo `Acc. Esquerdo`, a conta dá zero e sai *"You can't put this item
  on."*, uma por clique. **O `@reloaditemdb` não desfaz isso**: o
  `itemdb_reload` chama `pc_setinventorydata`, não `clif_inventorylist`
  (`itemdb.cpp:4992`). Quem reenvia a lista é o `clif_parse_LoadEndAck`
  (`clif.cpp:10795`) — ou seja **login ou troca de mapa**, e só isso.
  Duas consequências: em DEV, depois de mexer em `Locations`, **relogar antes
  de testar** — senão a própria conferência acusa um defeito que não existe;
  e em PRODUÇÃO o problema não aparece, porque o deploy reinicia o map-server e
  todo mundo reconecta. Isto vale para o item na MOCHILA; o que já está
  equipado tem o mesmo gatilho, e ali o `pc_checkitem` desequipa sozinho
  (`pc.cpp:12623`).

- **As duas caixas de acessório da janela de equipamentos NÃO estão
  invertidas — a etiqueta só parece trocada porque o personagem está de
  frente.** `Acc. Right` fica à **nossa esquerda** e `Acc. Left` à nossa
  direita, que é o correto: a direita do personagem é a nossa esquerda. Então
  "acessório direito caindo na caixa escrita Left" **não** é defeito de
  cliente, de etiqueta nem de pacote — é o `Locations:` do nosso vendor
  discordando da descrição que o jogador lê, que vem do `itemInfo.lua`, ou
  seja do bRO (a mesma família da §4.14). A leitura errada é cara: leva a
  inverter `EQP_ACC_R`/`EQP_ACC_L` no `mmo.hpp`, o que mudaria **todo** item
  do servidor para consertar três. **A medição que decide é a população**, e
  ela é barata: cruzar todo acessório de lado único do `item_db` com a linha
  `Tipo: Aces. Direito/Esquerdo` da descrição do bRO. Em 2026-08-17 deu 76
  acordos contra 3 divergências — inversão geral daria 79 a 0.

- **`@reloadscript` sem `@reloaditemdb` FAZ O ITEM NOVO SUMIR DA VITRINE.** O
  `npc_parse_shop` descarta todo item que não está no `item_db` em memória
  (`npc.cpp:4142`, *"Invalid sell item ... (id 'N')"*) — então recarregar o
  script de uma loja que ganhou item novo **antes** de recarregar o `item_db`
  publica a vitrine sem ele. A linha de aviso existe, e some sob centenas de
  `[Warning]` inofensivos dos mercados. **Item novo em loja: `@reloaditemdb`
  primeiro, `@reloadscript` depois.** Num boot completo o problema não existe
  (o `item_db` carrega antes dos NPCs), o que o torna exclusivo do
  recarregamento parcial — e faz o mesmo servidor se comportar de dois jeitos.
  Medido em 2026-08-17 com dois placeholders novos.

- **`LOOK_BODY2` não é mais uma bandeira 0/1: guarda o Id do TRABALHO do visual
  alternativo — e o `db/re/stylist.yml` do vendor não foi atualizado.** O
  arquivo ainda traz `Look: Body2` com `Value: 0` e `Value: 1`, do tempo em que
  estilo de corpo era liga/desliga; hoje o valor certo é `Rune_Knight_2nd` e
  irmãos, a faixa **4332..4349** (`JOB_SECOND_JOB_START = 4331`,
  `src/common/mmo.hpp`), listados por trabalho em `db/re/job_outfits.yml`. O
  próprio rAthena sabe do desencontro e não conserta: a validação de faixa do
  Body2 no `StylistDatabase::parseBodyNode` (`src/map/npc.cpp`) está dentro de um
  `#if 0` com o comentário *"TODO: Unsupported for now => This is job specific
  now"*.
  **A falha é calada e cobra:** o `clif_parse_stylist_buy_sub`
  (`src/map/clif.cpp`) chama `pc_delitem` **antes** do `switch` que muda o
  visual, então o Cupom de Roupa some; o `pc_changelook` aceita 0 e 1 porque
  `job_db.exists()` os conhece (Aprendiz e Espadachim); e o pacote de aparência
  reduz tudo a `p.body = (look > 4331 && < 4350) ? 1 : 0`, ou seja **0**. O
  servidor responde sucesso, o cliente não erra, e o único rastro é um cupom a
  menos. Consertado em 2026-08-17 por `src/custom/estilo_de_corpo.hpp` (§2).
  Duas consequências que valem para o resto: **valor de `db/` do vendor pode
  estar semanticamente vencido sem dar aviso** — o `#if 0` é o sinal a procurar
  —, e **override de `stylist.yml` não resolveria**, porque a tabela tem um valor
  por índice e o certo depende do trabalho de quem clicou (o `parseBodyNode`
  mescla por `Look`+`Index` e não sabe remover entrada nem zerar custo já
  existente).

- **A janela de encaixe de carta não abre quando o único equipamento compatível
  está EQUIPADO — e o servidor não manda pacote nenhum.** O `clif_use_card`
  (`src/map/clif.cpp`) monta a lista pulando o que já está no corpo
  (`if( sd->inventory.u.items_inventory[i].equip > 0 ) continue;`), o não
  identificado, o `itemdb_isspecial` e o que não tem cova livre; se sobrar zero
  ele faz `if( !c ) return;`. Não há erro, não há log, não há janela — o duplo
  clique na carta simplesmente não faz nada, o que parece carta quebrada.
  Some-se a isso que o `Locations:` de uma carta pode não ser o que o jogador
  lembra de outro servidor: a **Carta Senhor das Trevas (4168) é de CALÇADO**
  aqui, e o nosso `item_db` e a descrição do bRO concordam nisso (medido em
  2026-08-17).

- **Arquivo de `db/` do vendor pode estar ÓRFÃO — formato certo, conteúdo
  certo, e ninguém o lê.** É um degrau além do "valor semanticamente vencido"
  do `stylist.yml`: lá o dado era lido e estava velho; aqui o dado está certo e
  **não é carregado por código nenhum**. O `db/re/job_outfits.yml` viveu assim
  no nosso vendor: cabeçalho `JOB_STATS` válido, os treze `AlternateOutfits` do
  estilo de corpo dentro, e o `JobDatabase::getDefaultLocation()`
  (`src/map/pc.cpp:13819`) apontando **só** para `db/re/job_stats.yml`, que não
  tinha rodapé. Resultado: `job->alternate_outfits` vazio para **todo**
  trabalho. Falha calada e enganosa — o recado que sai é *"This job has no
  alternate body styles"*, que soa como "esta classe não tem", e não como "o
  arquivo inteiro não foi lido". **A sonda é `getDefaultLocation()` mais um
  `grep` pelo nome do arquivo em `src/` e `conf/`: arquivo de `db/` que não
  apareça em nenhum dos dois e não tenha rodapé apontando para ele não está
  sendo carregado.** O conserto é o mesmo `Footer: Imports:` do `quest_db.yml`.

- **Guarda de validação do rAthena pode reprovar 100% dos valores válidos, e o
  chamador ainda relatar sucesso.** No `pc_changelook`, `case LOOK_BODY2:`, o
  `if( !job_db.exists( val ) ) return;` foi escrito quando aquele campo valia 0
  ou 1 (Aprendiz e Espadachim, dois trabalhos que o `job_db` conhece). Hoje o
  campo guarda o Id do visual alternativo — 4332..4344 —, e **nenhum arquivo do
  vendor declara esses ids num `Jobs:`**: o `job_outfits.yml` só os cita em
  `AlternateOutfits`, que preenche o vetor do trabalho *pai* e não cria entrada.
  Como `job_db.exists()` é `find(key) != nullptr` (`src/common/database.hpp:103`),
  a guarda reprova sempre, o `clif_changelook` do fim da função nunca roda e
  nenhum pacote sai. E como `pc_changelook` é **`void`**, o `@bodystyle` imprime
  *"Aparência alterada"* logo depois, incondicionalmente. **Função `void` que
  desiste no meio é indistinguível de função que trabalhou** — ao depurar um
  "mudou e não mudou", ler o corpo da função e não a mensagem de quem a chamou.
  Consertado por dado (`db/guerra/job_estilo_de_corpo.yml`, §2), nunca por
  substituir a linha.

- **Padrão idêntico numa coluna do banco é evidência, e não se parece com
  erro.** O que denunciou a guarda acima foi uma consulta ao `char` em que
  **todo** personagem tinha `body` igual a `class` — 4060/4060, 1/1, 14/14. Não
  havia valor "errado" à vista: era o único ramo do nosso código que sobrevivia
  à guarda (`val == 0` → `sd->status.class_`), e o outro morria antes de gravar.
  **Coluna inteira com o mesmo relacionamento entre dois campos é sintoma**, do
  mesmo jeito que tabela de tamanho 1 é sintoma de chave não resolvida. Vale a
  pena olhar o banco cedo: ele mostra o que ficou gravado, que é diferente do
  que a tela mostra e do que o log conta.

- **Varredura por `nome_db.` NÃO acha quem itera o banco de dentro da própria
  classe.** Um `grep "job_db\."` filtrando `find|exists|load|clear` devolveu
  "ninguém enumera" — e o `JobDatabase::loadingFinished()` (`src/map/pc.cpp:14277`)
  itera `*this` e avisa sobre trabalho sem tabela de EXP. Método da classe usa
  `*this`, `this->`, ou nada; o nome da variável global não aparece. **Antes de
  concluir que acrescentar entrada num banco é inócuo, ler o `loadingFinished()`
  dele.** No caso do estilo de corpo o risco era real e não se concretizou: o
  laço faz `continue` quando `!pcdb_checkid(job_id)`, e nenhuma faixa do
  `pcdb_checkid` (`src/map/pc.hpp:1219`) cobre 4331+ — a última é
  `JOB_SKY_EMPEROR2 = 4316`.

- **O corpo de uma habilidade NÃO está mais no `skill.cpp` — cada uma tem
  classe própria em `src/map/skills/`.** Um `grep` por `case AL_HEAL` no
  `skill.cpp` devolve duas ocorrências e **nenhuma das duas é a cura**: uma é o
  desvio para dano em morto-vivo, a outra é a validação de alvo. Quem parar aí
  conclui que a habilidade não é tratada — e ela é, em
  `src/map/skills/acolyte/heal.cpp`, achada pelo `default:` do
  `skill_castend_nodamage_id` (`skill.cpp:4587`), que faz
  `skill->impl->castendNoDamageId(...)` e só imprime *"missing code case"* se
  não houver classe. Medido em 2026-08-26, ao apurar se dava para curar
  monstro. **Ao investigar o que uma habilidade faz, procurar primeiro em
  `src/map/skills/<classe>/<nome>.cpp`**; o switch grande hoje só guarda as
  que sobraram.

- **Parar SÓ o map-server para recompilar deixa o jogador travado no login, e a
  mensagem culpa o cliente.** O char-server mantém o personagem em memória e a
  coluna `online` em 1 (a entrada do `UPDATE` na tabela `char`, acima, é a
  mesma armadilha por outro ângulo); quem a destrava é o
  `char_set_all_offline_sql`, que roda **na subida do char-server** e em mais
  lugar nenhum. Quem tentar entrar recebe *"The game server still recognizes
  your last log-in. Please try again after about 30 seconds.(8)"* — que soa
  como problema de cliente ou de rede, e não é. **Depois de linkar, reiniciar o
  char-server junto**, não só o map. Medido em 2026-08-27.

- **Subir o servidor a partir de um shell que pode ser encerrado deixa os
  quatro processos órfãos — e a subida seguinte cria DUPLICATA em vez de
  reaproveitar.** O `servidor.py subir` é idempotente, mas a idempotência
  depende de o processo anterior estar **vivo** para ele reconhecer; processo
  morto não é pulado, é recriado. Rodado de dentro de um shell de ferramenta
  (ou de qualquer coisa que o sistema possa coletar), os servidores morrem
  junto com o pai e a próxima subida sobe um segundo de cada.
  **E o sintoma aparece três passos depois da causa:** dois char-servers
  brigando pelo login-server enchem o log de `Connection to Char Server lost`
  em laço, e o volume de conexões de `127.0.0.1` dispara o anti-DDoS
  (`connect_check: DDoS Attack detected from 127.0.0.1!`), que então recusa
  **todo mundo** — inclusive quem nunca teve nada a ver com o problema. Um bot
  de openkore reconectando a cada 40s alimenta o mesmo contador.
  A saída é subir **desacoplado** (`Start-Process` no PowerShell, ou o `.bat`
  fora do shell da ferramenta) e **conferir a contagem por serviço**, não só o
  `status`: `Get-Process -Name map-server,char-server,login-server,web-server |
  Group-Object ProcessName` tem de dar 1 em cada. O `status` do `servidor.py`
  responde pela **porta**, e porta ocupada por uma das duas cópias parece
  saudável. Medido em 2026-08-27.

- **Mais de 5 conexões em 3 segundos do mesmo IP e o rAthena fecha a conexão
  SEM MANDAR PACOTE NENHUM, por 10 minutos.** É o `connect_check` do
  `src/common/socket.cpp`, configurado em `conf/packet_athena.conf`:
  `ddos_count: 5`, `ddos_interval: 3000` (ms) e `ddos_autoreset: 600000` (ms).
  O IP entra numa tabela **em memória** — reiniciar o login-server é o que a
  limpa; não há linha em banco para consultar nem para apagar.

  **O que torna isto caro é a mudez.** Não sai mensagem para o cliente, não
  entra linha no `loginlog` (a conexão morre antes de o `login_log` rodar) e o
  jogador não vê recusa nenhuma — vê o cliente pendurado ou um "falha ao
  conectar", que é o que se diz quando a internet caiu. Do lado de cá, o
  `loginlog` mostra as tentativas anteriores e simplesmente **para**, o que
  parece o jogador ter desistido.

  Achado em 2026-09-05 ao testar a trava de conta: um script que abria sete
  conexões em um segundo levava `[Errno 10054]` na sétima, e a leitura
  imediata foi "o login-server caiu" — ele não tinha caído, e o processo
  seguia no ar com o mesmo PID. A prova só passou com **3,3 segundos entre as
  tentativas**.

  Vale para teste automatizado e vale para gente: quem clica em Entrar em
  sequência depois de uma senha errada bate nisso, e a partir daí não
  consegue mais nem chegar à tela de erro. É primo da entrada acima, que
  chega no mesmo `connect_check` pelo outro lado — lá quem enche o contador
  são dois char-servers duplicados.

- **O rAthena CALCULA a data do desbloqueio e a JOGA FORA.** O
  `logclif_auth_failed` de `src/login/loginclif.cpp` recebe `unblock_time` do
  chamador — que o formatou com `timestamp2string` logo antes, de propósito —
  e escreve no pacote outra coisa:

  ```cpp
  static void logclif_auth_failed( int32 fd, int32 result, const char* unblock_time = "" ){
      ...
      safestrncpy( p.unblock_time, "", sizeof( p.unblock_time ) );  // o parametro nunca e usado
  ```

  O erro 6 (*"You are prohibited to log in until %s"*) é a **única** recusa de
  login que o cliente desenha com data. Sem o campo, o `%s` sai vazio e a
  frase aparece pela metade: o jogador é informado de que está bloqueado e não
  de até quando — que é a única informação que ele precisava.

  Não dá erro, não dá aviso, e o código do chamador *parece* correto: ele
  calcula a data e passa adiante. A divergência está uma função abaixo.
  Corrigido em 2026-09-05, e é a **segunda substituição de linha do rAthena**
  do projeto (`CLAUDE.md` §2) — se um merge do vendor trouxer o `""` de volta,
  a frase volta a sair truncada calada.

- **Toda recusa de nome de GRUPO chega ao jogador como "já existe um grupo com
  este nome", inclusive quando o nome está livre.** O
  `mapif_parse_CreateParty` (`src/char/int_party.cpp:505`) tem três saídas de
  erro — nome repetido (linha 510), letra fora do `char_name_letters` (linha
  523) e falha ao gravar no banco — e as **três** chamam o mesmo
  `mapif_party_created(fd, …, nullptr)`. O map-server traduz esse `nullptr`
  num `clif_party_created(sd, 1)`, e o 1 é o índice fixo da
  `msgstringtable` 78, *"Já existe um grupo com este nome."*

  O diagnóstico que isso induz é o pior possível: procura-se o nome repetido.
  Em 2026-09-07 o `SELECT name FROM party` tinha duas linhas, nenhuma parecida
  com a que o dono tentava — o que fazia a mensagem parecer defeito do banco.
  A causa era o `_`, que não estava na lista de letras permitidas.

  Duas coisas para lembrar:

  - **a lista é a MESMA do nome de personagem** (`char_name_letters`, em
    `conf/guerra/char_guerra.txt`), e ela vale para personagem, clã, grupo e
    homúnculo — quatro pontos de checagem lendo uma variável só.
  - **a checagem é byte a byte, por `strchr`** — não é regex e não tem
    conceito de intervalo. Símbolo que não esteja escrito ali, literalmente,
    derruba a criação.

  Quando alguém relatar "diz que o grupo já existe" e o nome **não** existir,
  a primeira medição é comparar os bytes do nome com essa lista, não consultar
  a tabela `party`.

- **`login.state` e `login.unban_time` são colunas INDEPENDENTES, e o prazo
  barra primeiro — então mexer só numa deixa o jogador de fora.** O
  `login_mmo_auth` testa o `unban_time` (`src/login/login.cpp:365`) **antes**
  do `state` (`:372`), e uma conta pode ter as duas coisas ao mesmo tempo:
  bloqueada *e* com prazo. Dois estragos de tamanhos diferentes saem daí, e
  nenhum dá erro:
  - o pequeno: bloquear quem já estava suspenso responde sucesso e a ficha
    continua marcada como suspensa, porque é o prazo que ainda barra — parece
    que o comando não funcionou;
  - o grande: **suspender por um dia quem estava bloqueado não solta ninguém
    no dia seguinte.** O prazo vence, o `state = 5` continua lá, e o jogador
    segue de fora — com o painel dizendo que a punição dele acabou.
  A saída adotada no painel de usuários (2026-09-10) é escrever **sempre as
  duas colunas**, deixando a conta num estado só: bloquear zera o prazo,
  suspender zera o `state`, liberar zera os dois (`site/banco_admin.go`).
  Visto na tela no mesmo dia.

- **Escrever na `login` NÃO expulsa quem já está jogando — a punição só vale do
  login seguinte em diante.** Quem derruba a sessão aberta é o pacote `0x2731`,
  que o login-server manda aos outros servidores depois de gravar
  (`src/login/loginchrif.cpp:335` e `:395`), e é isso que o `@block` e o `@ban`
  fazem de diferente. Por `UPDATE` direto não há pacote nenhum: o `state = 5`
  fica gravado e o jogador continua dentro até sair por conta própria. Falha
  calada e do pior tipo, porque tudo do lado de cá indica sucesso — quem
  bloqueia pelo site precisa dar `@kick` no jogo em seguida.
  **E o mesmo caminho tem um tiro no pé maior:** a conta de **sexo `S`** é a
  que o char-server e o map-server usam para falar com o login-server
  (`login.cpp:310`), e suspendê-la ou bloqueá-la derruba o jogo para todo
  mundo. É a mesma guarda que o `trava_de_conta.hpp` já precisou ter (§4.23) —
  quem escrever qualquer coisa naquela tabela precisa dela também, e no
  `WHERE` do próprio `UPDATE`, não só na leitura de antes.

- **Uma conta suspensa pode ser castigo de gente OU trava de máquina, e as
  duas moram na MESMA coluna.** Desde 2026-09-06 a trava de senha errada
  (§4.23) grava no `unban_time` — de propósito, porque era o que dispensava
  tabela e migração. O preço aparece na hora de **ler**: não há marca nenhuma
  que diga qual das duas foi, e um painel que mostre só "suspensa" faz o
  operador punir de novo quem apenas esqueceu a senha.
  Não há como saber ao certo; dá para palpitar bem, e é o que o
  `travaAutomatica` de `site/banco_admin.go` faz, com os dois sinais que só
  coincidem na trava: prazo **curto** (ela escreve exatamente 15 minutos) e
  erros de senha recentes o bastante para terem chegado ao limite. **Errar
  para o lado seguro importa**: administrador que suspenda alguém por 15
  minutos vê o rótulo de trava e sabe o que fez; o contrário é que custa caro.

- **Copiar as habilidades de um monstro para outro leva o ESCRAVO ERRADO
  junto, e o mapa enche de bicho de outra era.** A linha de
  `NPC_SUMMONSLAVE` no `mob_skill_db.txt` traz o **id do escravo** na coluna
  `val1`, e quem copia a tabela de habilidades de um monstro base para uma
  versão nova dele copia essa coluna sem pensar.

  Medido em jogo em 2026-09-11, na estreia da Ilusão do Labirinto: o
  Ghostring Caótico (20529, nível 173) herdou do Ghostring comum um
  `idle,196,5,...,onspawn,0,1186` — cinco Cochichos (`WHISPER_BOSS`, nível
  66, 2.570 de HP) **por Ghostring, no instante em que ele nasce**. Com 50
  Ghostrings no mapa, **250 Cochichos**. O mapa tinha 654 monstros no lugar
  dos 404 planejados.

  **Nada denuncia.** Não há erro, não há aviso, e o `mobcount` do mapa conta
  os invocados junto — o número só fica estranho para quem sabia quantos
  monstros pôs lá. O sintoma para o jogador é pior que o número: um calabouço
  de nível 170 povoado de monstro de campo.

  A pergunta a fazer ao copiar habilidade é **"quem é o escravo, e ele existe
  na versão nova?"**. Na Ilusão do Labirinto a regra ficou: escravo com
  contraparte ilusional vira a contraparte (o Bafomé passou a invocar o
  **nosso** Bafinho, 20525 e 20533, em vez do Bafinho comum); escravo sem
  contraparte tem a linha **descartada** — e isso bateu com a aba Skills do
  kRO nos três casos, que dá invocação ao MVP e nenhuma ao Ghostring e ao
  Mantis ilusionais.

- **Contar monstro de um mapa VAZIO devolve um número menor, e ele não é o do
  mapa.** Com `dynamic_mobs: yes` (o padrão, e o nosso), as **128 primeiras**
  linhas de spawn de cada mapa (`MAX_MOB_LIST_PER_MAP`, `src/map/map.hpp:72`)
  vão para uma lista que só nasce quando um jogador entra; o que passar de
  128 nasce na hora e fica (`npc.cpp:5392`). Num mapa com 200 linhas de
  spawn, um `mobcount` sem jogador ali mede as 72 sobrantes e mais nada.

  Medido em 2026-09-11 no `prt_mz03_i`: 234 com o mapa vazio, 400 — o número
  certo — com `dynamic_mobs: no`. **Não é defeito**: é o que faz o servidor
  não pagar por 400 monstros que ninguém está caçando. Mas quem for conferir
  povoamento por sonda precisa saber disso, ou vai "consertar" spawn que está
  certo.

- **O divine-pride publica a faixa de ataque JÁ CALCULADA, e não o campo
  `Attack` do `mob_db`.** Quem copiar o "Physical Attack: 3.767 - 5.466" da
  página para o campo põe um número entre 1,4 e 1,5 vez maior que o certo, e
  o monstro nasce batendo mais forte do que devia — sem nada para denunciar,
  porque não existe valor "inválido" ali.

  Para monstro, em renewal, o que a página mostra é:

      faixa física mín = (Str + Level) + Attack  * 80/100   (`status.cpp:2524`)
      faixa física máx = (Str + Level) + Attack  * 120/100  (`status.cpp:2543`)
      faixa mágica mín = (Int + Level) + Attack2 * 70/100   (`status.cpp:2560`)
      faixa mágica máx = (Int + Level) + Attack2 * 130/100

  O `(Str + Level)` é o `status_base_atk` no ramo `default` de renewal
  (`status.cpp:2487`), que é por onde monstro passa. **Dá para inverter**, e a
  inversão é exata: as duas divisões inteiras só fecham juntas num valor, então
  cada monstro tem **um único inteiro** que satisfaz as duas pontas. Foi assim
  que saíram os `Attack` dos catorze da Ilusão do Labirinto, e a fórmula foi
  conferida antes num monstro que existe dos dois lados (o `ILL_MERMAN`
  20805, `Attack: 2801`: a fórmula prevê 2.547–3.668 e a página mostra
  2.547–3.668).

  **E a coluna "Element" daquela página é a tabela de resistência do kRO, não
  a do rAthena** — ela não bate com o `db/re/attr_fix.yml` em nenhum nível,
  então não serve para conferir o elemento de um monstro. O que serve é o
  chip com o nome e o nível ("Dark 3", "Ghost 2"), e como segunda opinião o
  elemento do monstro original: nos nove da Ilusão do Labirinto os dois
  concordaram em sete.

- **`max_cloth_color` capa CALADO, e o sintoma parece palette que falta — mas
  com a cor errada.** O `pc_changelook` faz `val = cap_value(val,
  MIN_CLOTH_COLOR, MAX_CLOTH_COLOR)` (`src/map/pc.cpp`, `case
  LOOK_CLOTHES_COLOR`), sem log e sem retorno de erro; o `setlook` do script
  devolve sucesso, o NPC mostra "cor 12" e o cliente recebe 7. Distinguir é
  olhar **qual** cor aparece: palette ausente desenha a cor **padrão** (0);
  teto do servidor desenha a **última permitida**. Em 2026-09-13 as cores
  8..15 saíram todas verdes (a 7) no primeiro teste — o override
  `max_cloth_color: 15` estava escrito em `conf/guerra/battle_guerra.txt` e o
  map-server ainda tinha o 7 em memória, porque o `@reloadscript` do NPC não
  recarrega config de batalha. É `@reloadbattleconf`, e são dois comandos
  quando os dois lados mudam. O mesmo teto vale no `buildin_changelook` (ali
  com `ShowError`) e no `status_calc_pc` (`status.cpp:14120`, outro
  `cap_value` mudo).
- **O "M" do rank N/M de PvP é um contador INCREMENTAL, e todo status com
  `Options: Invisible: true` o desregula para sempre.** O `mapdata->users_pvp`
  não é contado: é somado no `clif_parse_LoadEndAck` e descontado no
  `unit_remove_map`, no `pc_reg_received` e no `ACMD_FUNC(hide)`, cada um
  olhando o `pc_isinvisible` naquele instante. A Cópia Explosiva
  (`SC__FEINTBOMB`) liga e desliga o MESMO bit 0x40 pelo
  `status_change_start/end`, que não sabem do contador — sair do mapa dentro
  dos 1,5s, ou dar `@hide` com ela ligada, deixa um a mais que nunca volta
  (só no reinício do map-server). O fantasma da arena faz as duas coisas por
  rotina, e em 2026-09-26 o dono viu **1/43** com dois jogadores dentro. Não
  há log, e o N continua certo — só o número depois da barra cresce.
  Corrigido recontando onde é lido (`src/custom/rank_da_arena.hpp`, no
  `pc_calc_pvprank`); a armadilha continua valendo para qualquer outro
  contador do rAthena mantido por `++`/`--` em volta de um bit que status
  também mexe.
