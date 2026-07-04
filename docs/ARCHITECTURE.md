# Arquitetura do Genesis

## Mapa de módulos

```
genesis/
├── ecs/            núcleo: World, Entity, Component, System, Query, Resource
├── events/         EventBus, EventHistory, CausalGraph, eventos de domínio
├── resources/      estado global: Clock, RandomSource, Grid2D, Weather,
│                   SimulationConfig, Stats
├── components/     dados puros: Position, Body, Needs, Brain, MemoryStore,
│                   Beliefs, Emotion, Genome, Lifecycle, Food, Species...
├── commands/       ações atômicas: Move, Eat, Sleep, Attack, Remember
│                   + CommandExecutor
├── systems/        as leis do mundo (ver pipeline abaixo)
├── observability/  Snapshot, Manifest, Replay — fora do estado simulado
└── simulation/     Simulation (loop) e builder (montagem dos perfis)
```

## O pipeline de um tick

Ordem canônica (definida em `simulation/builder.py`):

```
 1. ClockSystem         o tempo passa
 2. WeatherSystem       chuva/sol; umidade no terreno; evaporação
 3. LifecycleSystem     todo ciclo avança (árvores, frutos, cadáveres)
 4. FloraSystem         ecologia vegetal: frutos, fertilidade, sementes
 5. FaunaSystem         ecologia animal: cadáver é carniça até virar ossos
 6. NeedsSystem         fisiologia: fome cresce, energia cai
 7. SpatialIndexSystem  reconstrói o índice espacial (cache derivado)
 8. PerceptionSystem    Observation → Knowledge (comida, presas, ameaças)
 9. PlanningSystem      Needs → Drives → Utility → Goal → Planner
10. ActionSystem        Executor: consome o plano, um comando por tick
11. MovementSystem      aplica MoveOrder; custo vem do terreno (lama)
12. AgingSystem         envelhecimento; senescência corrói a saúde
13. ReproductionSystem  adultos saudáveis adjacentes geram filhos (genética)
14. MemorySystem        memórias decaem; as fracas são esquecidas
15. ReflectionSystem    diário: memórias viram crenças; crenças se difundem
16. EmotionSystem       valência/ativação reagem a eventos e decaem
17. DeathSystem         saúde zero → cadáver (que é só outro ciclo)
18. SnapshotSystem      censo + hash (desligado no perfil macro)
```

Física primeiro, cognição no meio, consequências no fim.

## O cérebro (PlanningSystem)

```
Needs(hunger, energy) + Memories(threat_seen)
  → Drives      hunger² , (1-energy)² , medo   [urgência não-linear]
  → Beliefs     drive × food_priority          [aprendizado modula]
                medo × danger_priority
  → Utility     max(eat, sleep, flee, wander)  [competição matemática]
  → Planner     goal → [MoveCommand, EatCommand]
                hunt: sem comida lembrada, predadores caçam presas
                lembradas → [MoveCommand, AttackCommand]
  → Executor    um comando por tick
```

O planner só conhece **memórias** (o agente vai até onde *lembra* que havia
comida — que pode não estar mais lá). O conhecimento é falível por design.

A dieta (`Diet`) é dado, não código: `food_kinds` diz o que o agente colhe
(humano: fruta; lobo: carniça) e `prey` quem ele caça. Na percepção, quem
está na minha dieta vira memória `prey_seen`; quem me tem na dieta dele vira
`threat_seen`. Nenhum sistema contém `if wolf`.

## Fluxos de composição (a regra de ouro em ação)

**Chuva → lama → lentidão**, sem tocar no cérebro:
`WeatherSystem` escreve umidade no `Grid2D` → `Grid2D.move_cost()` cresce →
`MovementSystem` anda menos células por tick. O planner nunca soube.

**Árvore → fruto → podridão → solo → nova árvore**, sem regra especial:
`LifecycleSystem` avança estágios e publica eventos → `FloraSystem` reage
("fruiting" gera `Food`, "soil" gera fertilidade, ciclo completo gera
semente). O `LifecycleSystem` não sabe o que é uma árvore.

**Memória → crença → decisão**, matemática pura:
`PerceptionSystem` grava `food_seen` → `ReflectionSystem` conta avistamentos
recentes e ajusta `food_priority` → `PlanningSystem` multiplica o drive de
fome por essa crença. Escassez percebida muda comportamento sem um único if
de domínio.

**Predador → presa → carniça → ossos**, só dados e eventos:
`Diet` no lobo lista `prey=("human",)` → a percepção grava `prey_seen` no
lobo e `threat_seen` no humano → no lobo, o planner de `eat` sem comida
lembrada vira caça; no humano, o medo (`flee`) compete na Utility e
`danger_priority` cresce na reflexão → o ataque mata → o `DeathSystem` cria
o cadáver com `Food` (carniça) → o `FaunaSystem` retira o `Food` quando o
ciclo chega em "bones". Nenhum sistema conhece "lobo".

## Determinismo

Regras obrigatórias para qualquer sistema novo:

1. Aleatoriedade **somente** via `RandomSource` (resource).
2. Iteração sobre entidades **somente** via `Query` (ordenada por id).
3. Proibido: `random`, `time`, `datetime.now()`, ordem de dict não
   determinística, I/O durante o tick.
4. Estado da simulação vive em componentes e recursos serializáveis —
   `observability/snapshot.py` calcula o hash de tudo.

## Como adicionar uma mecânica nova

1. Modele o **estado** como componente(s) e/ou resource(s) novos.
2. Modele a **lei** como um sistema novo (posição no pipeline importa:
   física antes da cognição, consequências depois).
3. Comunique-se por **eventos**, nunca chamando outro sistema.
4. Se um agente precisa *decidir* sobre a mecânica, adicione uma função de
   utilidade candidata no `PlanningSystem` — nunca um if de espécie/clima.
5. Rode `tests/test_determinism.py`. Se quebrou, a mecânica leu estado fora
   do contrato.

## Escalas e custo

- `micro`/`medium`: tudo ligado; `medium` desliga o grafo causal.
- `macro`: sem história, sem causalidade, sem snapshot — o `EventBus`
  continua existindo (sistemas publicam normalmente; custa quase nada
  sem assinantes de observabilidade).
- O `Grid2D` mantém um índice espacial (bucket por célula), reconstruído
  a cada tick pelo `SpatialIndexSystem` antes da percepção. `PerceptionSystem`
  e a difusão do `ReflectionSystem` consultam `entities_within(x, y, r)` —
  O(raio²) por agente em vez de varrer o mundo inteiro. O índice é cache
  derivado: fica fora do hash de estado (`test_spatial_index.py` garante)
  e o cérebro nunca soube que ele existe.
- Próximo gargalo conhecido para 10k+: o rebuild O(N) por tick pode virar
  atualização incremental no `MovementSystem` se um dia doer — de novo,
  sem alterar o cérebro.
