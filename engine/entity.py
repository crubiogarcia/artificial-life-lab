from uuid import uuid4


class Entity:

    def __init__(self, position, entity_type="generic", properties=None):

        self.id = str(uuid4())
        self.type = entity_type
        self.position = list(position)
        self.properties = dict(properties or {})
