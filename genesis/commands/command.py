# genesis/commands/command.py


class Command:
    """
    Uma ação atômica que um agente executa ao longo de ticks.

    `start` roda uma vez; `tick` roda a cada passo e retorna True
    quando o comando terminou. Comandos mutam o mundo apenas por
    componentes e eventos — nunca chamam sistemas.
    """

    def start(self, world, entity_id):
        pass

    def tick(self, world, entity_id):
        return True
