class World:

    def __init__(self, dimensions):

        self.dimensions = dimensions
        self.entities = []
        self.properties = {}
        self.tick = 0

    def add_entity(self, entity):
        self.entities.append(entity)

    def remove_entity(self, entity):
        self.entities.remove(entity)
