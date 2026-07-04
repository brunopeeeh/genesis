# Genesis

Engine de simulação sistêmica baseada em ECS. Não é um jogo: não há
protagonista. Agentes e ambiente obedecem ao mesmo conjunto de leis físicas
e temporais — se todos os agentes morrerem, as árvores continuam crescendo,
o clima continua mudando, a água continua evaporando.

Leia o [Manifesto](docs/MANIFESTO.md) e a [Arquitetura](docs/ARCHITECTURE.md).

## Rodando

Requer Python ≥ 3.10. A engine usa apenas a biblioteca padrão.

```bash
# demo narrada (5 agentes, 30 dias, observabilidade total)
py main.py

# CLI com perfis de escala
py app.py --profile micro  --ticks 3000
py app.py --profile medium --ticks 2000
py app.py --profile macro  --ticks 500     # headless: somente evolução

# exemplos de observabilidade
py examples/example_causality.py           # "por que isso aconteceu?"
py examples/example_replay.py              # mesma seed, mesma história

# testes (pip install pytest)
py -m pytest tests/ -q
```

## Em uma frase

> Toda nova mecânica entra na simulação adicionando componentes, recursos ou
> sistemas — nunca modificando o cérebro existente.

## O que existe hoje

- **ECS determinístico** — World, Query ordenada, RandomSource com seed única
- **Índice espacial** — bucket por célula no Grid2D; percepção e difusão
  social custam O(raio²) por agente, não O(mundo)
- **Ciclos** — árvore → fruto → podridão → solo fértil → nova árvore;
  agente → cadáver → ossos → solo; chuva → lama → evaporação
- **Cérebro matemático** — Needs → Drives → Utility → Planner → Executor
  (sem LLM, sem texto: números competindo)
- **Cadeia alimentar** — dieta é dado (`Diet`), não código: lobos caçam
  humanos, humanos fogem, cadáveres viram carniça; zero `if wolf`
- **Memória, crenças e reflexão** — o que o agente vê vira memória; memórias
  viram crenças numéricas; crenças modulam a utility e se difundem entre
  vizinhos (embrião de cultura)
- **Genética e evolução** — genomas mistos com mutação a cada nascimento
- **Observabilidade** — EventBus, EventHistory, CausalGraph, Snapshot,
  Replay, Manifest
- **Três escalas** — micro (debug), medium (ecossistema), macro (headless)
