# Manifesto Genesis

> Genesis é uma engine de simulação sistêmica baseada em ECS, cujo objetivo é
> modelar leis físicas, ecológicas, cognitivas e sociais de forma desacoplada,
> permitindo que comportamentos complexos emerjam naturalmente da interação
> entre agentes e ambiente. O foco da arquitetura não é implementar
> comportamentos específicos, mas construir um conjunto de regras universais
> onde novas mecânicas possam ser adicionadas por composição, preservando
> determinismo, observabilidade e escalabilidade.

## As leis

### 1. Não é um jogo

O Genesis não possui protagonista. Se um agente morrer, a simulação continua.
Se todos morrerem, o mundo continua: as árvores continuam crescendo, o clima
continua mudando, a água continua evaporando.

**Agentes autônomos e o ambiente obedecem ao mesmo conjunto de leis físicas e
temporais. Nenhum dos dois possui privilégio arquitetural.** O mundo não
existe para os agentes; os agentes existem dentro do mundo.

### 2. A unidade básica é o ciclo, não o agente

Tudo tem ciclo de vida:

    Árvore → Fruto → Podridão → Composto → Solo fértil → Nova árvore
    Chuva → Lama → Solo seco → Grama
    Agente → Cadáver → Ossos → Solo

Na engine, isso é o componente `Lifecycle` + `LifecycleSystem`: um avançador
genérico de estágios que não sabe o que está avançando. O significado
ecológico (frutos nascem, solo fertiliza) vem de sistemas de domínio reagindo
a eventos.

### 3. O cérebro é matemático — jamais um LLM

O pipeline cognitivo é:

    Needs → Drives → Utility → Goal → Planner → Executor

O agente não pensa em linguagem. Ele pensa em números: fome ao quadrado
multiplicada por uma crença aprendida compete com cansaço ao quadrado; o
maior número vence. Motivos:

- **determinismo** — mesma seed, mesma história
- **replay** — qualquer execução é reproduzível pelo Manifest
- **evolução** — genes numéricos sofrem seleção real
- **escala** — milhares de agentes
- **causalidade** — cada decisão é explicável

LLMs poderão existir futuramente **apenas como camada externa** (gerar
personalidade, crenças, objetivos longos — que a Utility continua arbitrando).
Jamais no loop de decisão.

### 4. A regra de ouro: composição, nunca modificação

**Toda nova mecânica deve entrar na simulação adicionando componentes,
recursos ou sistemas — e não modificando o cérebro existente.**

Exemplos nesta base de código:

- Clima não alterou o Planner — a chuva vira umidade no terreno.
- Lama não alterou o movimento planejado — o custo vive no `Grid2D`,
  o `MovementSystem` o consome, o planner nunca soube.
- Genética não alterou a Utility — genes modulam taxas, a decisão é a mesma.
- Predação não alterou o cérebro — a dieta é dado (`Diet`); "caçar" é o
  planner de comer quando só há presa lembrada, "fugir" é mais uma função
  de utilidade competindo. Nenhum `if wolf` em lugar algum.
- Ciclo biológico não alterou a cognição — cadáver é só outra entidade
  com `Lifecycle`.
- Replay não alterou a simulação — é reconstrução por seed.
- Causalidade não alterou nenhum sistema — eventos carregam `cause_id`.

Isto é proibido:

```python
if wolf:  run()
if hungry: eat()
if rain:  shelter()
```

Tudo deve surgir por composição.

### 5. O espaço é apenas um Resource

Hoje o espaço é um grid 2D (`Grid2D`). Amanhã pode ser hex, navegação
contínua, regiões ou planetas — sem alterar o cérebro. Nenhum sistema
cognitivo conhece a implementação do espaço.

### 6. O produto real é a observabilidade

O verdadeiro produto do Genesis não é a simulação — é a capacidade de
entendê-la:

- **EventBus** — tudo que acontece é um evento
- **EventHistory** — a crônica completa do mundo
- **CausalGraph** — responde "por que isso aconteceu?"
- **SnapshotSystem** — censo e hash do estado a cada N ticks
- **Replay** — reconstrução exata de qualquer execução
- **Manifest** — a certidão de nascimento de cada mundo

A simulação **não depende** de nenhum deles: no perfil macro, todos são
desligados e o mundo continua idêntico (mesmo hash).

### 7. Três escalas de operação

| Perfil | Agentes  | Uso                          | Observabilidade |
|--------|----------|------------------------------|-----------------|
| micro  | ~5       | debug, replay, observação    | total           |
| medium | ~300     | ecossistema, gameplay        | história + snapshots |
| macro  | 10.000+  | headless, somente evolução   | nenhuma         |

### 8. Determinismo é contrato, não feature

- Toda aleatoriedade vem do `RandomSource` (seed única).
- Toda iteração sobre entidades é ordenada por id.
- Nada lê relógio de parede, rede ou disco durante o tick.
- `tests/test_determinism.py` guarda esse contrato — se ele quebrar,
  o replay, a causalidade e a evolução quebram junto.
