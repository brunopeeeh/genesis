# genesis/events/causal.py

from genesis.ecs.resource import Resource


class CausalGraph(Resource):
    """
    Grafo de causalidade: cada evento aponta para o evento que o
    causou. Permite responder "por que isso aconteceu?" — a pergunta
    central da observabilidade do Genesis.
    """

    def __init__(self):
        self.events = {}      # id -> Event
        self.parent = {}      # id -> cause_id
        self.children = {}    # id -> [ids]

    def record(self, event):
        self.events[event.id] = event
        if event.cause_id is not None:
            self.parent[event.id] = event.cause_id
            self.children.setdefault(event.cause_id, []).append(event.id)

    def chain(self, event):
        """Cadeia causal completa, da raiz até o evento dado."""
        eid = event.id if hasattr(event, "id") else event
        chain = []
        while eid is not None:
            found = self.events.get(eid)
            if found is None:
                break
            chain.append(found)
            eid = self.parent.get(eid)
        return list(reversed(chain))

    def effects(self, event):
        """Eventos diretamente causados pelo evento dado."""
        eid = event.id if hasattr(event, "id") else event
        return [self.events[c] for c in self.children.get(eid, [])]

    def to_dot(self):
        """Exporta em formato Graphviz DOT."""
        lines = ["digraph causality {"]
        for eid, event in sorted(self.events.items()):
            label = f"{type(event).__name__}@{event.tick}"
            lines.append(f'  e{eid} [label="{label}"];')
        for child, parent in sorted(self.parent.items()):
            lines.append(f"  e{parent} -> e{child};")
        lines.append("}")
        return "\n".join(lines)
