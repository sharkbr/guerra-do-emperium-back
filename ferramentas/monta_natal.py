# -*- coding: utf-8 -*-
u"""Gera a metade de MAPA do Evento de Natal: a neve e os Poring Noel.

    python monta_natal.py             # gera rathena/npc/guerra/natal_mapas.txt
    python monta_natal.py --conferir  # so relata; sai 1 se o arquivo divergir

Python 2.7, como o resto de ferramentas/.

O QUE SAI DAQUI

Duas listas de linha de script, num arquivo so:

  - `<mapa>  mapflag  snow` para TODO mapa que o map-server carrega. Pedido
    do dono em 2026-12-23: "todos os mapas estao nevando". O mapflag e do
    proprio rAthena (MF_SNOW) e quem desenha a neve e o cliente, ao entrar
    no mapa - nao ha nada a instalar do lado de la.

  - `<mapa>,0,0  monster  Poring Noel  1062,50,...` para todo mapa que tem
    pelo menos UMA linha de spawn de monstro carregada. "Vamos colocar poring
    noel em todo mapa que tenha monstro. 50 por mapa."

POR QUE E GERADO, E NAO ESCRITO A MAO

Sao ~1260 mapas e algumas centenas de mapas com monstro. A lista a mao
envelheceria no primeiro mapa ligado ou desligado - e o erro seria calado:
mapa novo sem neve, ou spawn num mapa que nao carrega mais (o que o
map-server reclama no console, mas so de quem ler o console).

As duas fontes sao as mesmas que o map-server le:

  - MAPAS CARREGADOS: conf/maps_athena.conf, seguindo os `import:` (e e por
    eles que entra o conf/guerra/mapas_guerra.txt, com os tres andares do
    Labirinto das Valquirias).
  - SPAWNS CARREGADOS: a arvore de NPC a partir de npc/re/scripts_main.conf,
    que e o que o map.cpp abre (`map_reloadnpc_sub`), seguindo `import:` e
    `npc:`. Linha comentada nao conta - e por isso que os eventos de Natal do
    vendor (npc/events/christmas_*.txt, desligados) nao poem mapa nenhum aqui.

O QUE FICA DE FORA DO SPAWN, E POR QUE

  - mapa de MOLDE DE INSTANCIA (`1@xxx`, `2@xxx`...). Spawn no molde nao vai
    para a copia que o jogador entra, e o molde ninguem visita.
  - o proprio arquivo gerado, para a segunda rodada nao se contar.

O spawn usa `0,0`, que sorteia celula andavel no mapa inteiro. Mapa com chao
partido em pedacos (CLAUDE.md secao 5) pode por alguns porings num pedaco
que o jogador nao alcanca; com 50 por mapa isso nao muda o evento.

O NOME na terceira coluna e o que aparece na tela (CLAUDE.md secao 5: com
`override_mob_names: 0` a coluna vence o mob_db). Ela e `--ja--`, que manda o
servidor usar o JapaneseName do mob_db (mob.cpp:458) - e o "Poring Noel" mora
no db/guerra/mob_db_guerra.yml, o mesmo arranjo do Carrapato de Brasilis.
Escrever o nome aqui seria a segunda copia, e a que um @monster nao veria.

O DROP NAO MORA AQUI: a Meia Furada e o fim dos outros oito drops do Poring
Noel estao em db/guerra/mob_db_guerra.yml e db/guerra/mob_item_ratio.yml.

DESLIGAR O EVENTO e comentar a linha deste arquivo no
npc/guerra/scripts_guerra.conf: a neve e os porings somem no proximo
@reloadscript (ou reinicio do map-server).
"""

import os
import re
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     '..', 'rathena'))
SAIDA_REL = 'npc/guerra/natal_mapas.txt'

MOB_ID = 1062            # PORING_, o Santa Poring do vendor
MOB_NOME = '--ja--'       # o nome mora no JapaneseName, db/guerra/mob_db_guerra.yml
QUANTOS = 50
# Renascimento: 60s mais ate 30s sorteados. Com nivel 3 e 69 de HP o Poring
# Noel morre num golpe, entao o que segura o evento vivo e voltar logo.
RENASCE = 60000
RENASCE_VAR = 30000

RE_SPAWN = re.compile(r'^([A-Za-z0-9_@\-]+),\d+,\d+(?:,\d+){0,2}\t+'
                      r'(?:monster|boss_monster|miniboss_monster)\t')
RE_MOLDE = re.compile(r'^\d@')


class Erro(Exception):
    pass


def abre(rel):
    p = os.path.join(RAIZ, rel.replace('/', os.sep))
    if not os.path.exists(p):
        return None
    fh = open(p, 'rb')
    dados = fh.read()
    fh.close()
    return dados


def linhas_vivas(dados):
    u"""As linhas fora de comentario.

    Bloco `/* */` so e reconhecido quando ABRE no comeco da linha: e assim
    que o vendor comenta spawn, e procurar `/*` no meio da linha acharia o
    `/*` que mora dentro de string de dialogo e engoliria o resto do arquivo.
    """
    dentro = False
    for bruta in dados.split('\n'):
        ln = bruta.rstrip('\r')
        s = ln.strip()
        if dentro:
            if '*/' in s:
                dentro = False
            continue
        if s.startswith('/*'):
            if '*/' not in s[2:]:
                dentro = True
            continue
        if s.startswith('//'):
            continue
        yield ln


def mapas_carregados():
    u"""Os `map:` de conf/maps_athena.conf e de tudo que ele importa."""
    vistos, mapas = set(), []

    def segue(rel):
        if rel in vistos:
            return
        vistos.add(rel)
        dados = abre(rel)
        if dados is None:
            return              # o import opcional (conf/import/) pode faltar
        for ln in linhas_vivas(dados):
            m = re.match(r'^\s*(map|import)\s*:\s*(\S+)', ln)
            if not m:
                continue
            if m.group(1) == 'map':
                if m.group(2) not in mapas:
                    mapas.append(m.group(2))
            else:
                segue(m.group(2))

    segue('conf/maps_athena.conf')
    if not mapas:
        raise Erro('nenhum map: lido de conf/maps_athena.conf')
    return mapas


def mapas_com_monstro():
    u"""Mapa -> quantas linhas de spawn carregadas ele tem."""
    vistos, contagem = set(), {}

    def segue_conf(rel):
        if rel in vistos:
            return
        vistos.add(rel)
        dados = abre(rel)
        if dados is None:
            raise Erro('a arvore de NPC cita %s, que nao existe' % rel)
        for ln in linhas_vivas(dados):
            m = re.match(r'^\s*(npc|import)\s*:\s*(\S+)', ln)
            if not m:
                continue
            if m.group(1) == 'import':
                segue_conf(m.group(2))
            else:
                le_npc(m.group(2))

    def le_npc(rel):
        if rel == SAIDA_REL or rel in vistos:
            return
        vistos.add(rel)
        dados = abre(rel)
        if dados is None:
            return              # o map-server so avisa; aqui tambem nao conta
        for ln in linhas_vivas(dados):
            m = RE_SPAWN.match(ln)
            if m:
                contagem[m.group(1)] = contagem.get(m.group(1), 0) + 1

    segue_conf('npc/re/scripts_main.conf')
    return contagem


def monta():
    carregados = mapas_carregados()
    spawns = mapas_com_monstro()

    fora = sorted(m for m in spawns if m not in carregados)
    alvo = [m for m in carregados if m in spawns and not RE_MOLDE.match(m)]

    L = []
    L.append('//===== Guerra do Emperium ==================================')
    L.append('//= Evento de Natal - a neve e os Poring Noel')
    L.append('//===== GERADO por ferramentas/monta_natal.py ================')
    L.append('//= NAO EDITAR A MAO: a proxima rodada reescreve o arquivo.')
    L.append('//= Rodar de novo depois de ligar ou desligar mapa ou spawn.')
    L.append('//=')
    L.append('//= %d mapas com neve (todo mapa carregado).' % len(carregados))
    L.append('//= %d mapas com Poring Noel, %d em cada = %d porings.'
             % (len(alvo), QUANTOS, len(alvo) * QUANTOS))
    L.append('//= O porque de cada escolha esta no cabecalho do gerador.')
    L.append('//============================================================')
    L.append('')
    L.append('// --- A neve ------------------------------------------------')
    for m in carregados:
        L.append('%s\tmapflag\tsnow' % m)
    L.append('')
    L.append('// --- Os Poring Noel ----------------------------------------')
    for m in alvo:
        L.append('%s,0,0\tmonster\t%s\t%d,%d,%d,%d'
                 % (m, MOB_NOME, MOB_ID, QUANTOS, RENASCE, RENASCE_VAR))
    L.append('')
    return '\r\n'.join(L), carregados, alvo, fora


def main():
    conferir = '--conferir' in sys.argv[1:]
    try:
        texto, carregados, alvo, fora = monta()
    except Erro as e:
        print 'ERRO: %s' % e
        return 2

    print '%d mapas carregados (neve)' % len(carregados)
    print '%d mapas com monstro (Poring Noel x%d = %d)' % (
        len(alvo), QUANTOS, len(alvo) * QUANTOS)
    if fora:
        print ('%d mapa(s) com spawn mas fora do maps_athena (ignorados): %s'
               % (len(fora), ', '.join(fora[:10]) + (' ...' if len(fora) > 10 else '')))

    caminho = os.path.join(RAIZ, SAIDA_REL.replace('/', os.sep))
    atual = abre(SAIDA_REL)
    if conferir:
        if atual == texto:
            print 'OK: %s em dia' % SAIDA_REL
            return 0
        print 'DIVERGE: %s nao e o que o gerador produz hoje' % SAIDA_REL
        return 1
    if atual == texto:
        print 'nada mudou em %s' % SAIDA_REL
        return 0
    fh = open(caminho, 'wb')
    fh.write(texto)
    fh.close()
    print 'gravado %s' % SAIDA_REL
    return 0


if __name__ == '__main__':
    sys.exit(main())
