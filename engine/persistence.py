import json
import os

from pathlib import Path
from engine.entity import Entity


class Persistence:

    def __init__(self, directory="data"):

        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def get_path(self, name):

        if not name.isidentifier():
            raise ValueError("Invalid simulation name")

        return self.directory / f"{name}.json"

    def save(self, name, simulation):

        world = simulation.world

        state = {
            "version": 1,
            "name": name,
            "dimensions": world.dimensions,
            "tick": world.tick,
            "paused": simulation.paused,
            "properties": world.properties,
            "entities": [
                vars(entity)
                for entity in world.entities
            ]
        }

        path = self.get_path(name)
        temporary = path.with_suffix(".tmp")

        with temporary.open("w", encoding="utf-8") as file:

            json.dump(
                state,
                file,
                indent=2,
                allow_nan=False
            )

            file.flush()
            os.fsync(file.fileno())

        temporary.replace(path)

    def restore(self, name, simulation):

        path = self.get_path(name)

        if not path.exists():
            return False

        with path.open("r", encoding="utf-8") as file:
            state = json.load(file)

        if state["version"] != 1:
            raise ValueError("Unsupported save version")

        if state["name"] != name:
            raise ValueError("Simulation name mismatch")

        entities = []

        for item in state["entities"]:

            entity = Entity(
                position=item["position"],
                entity_type=item["type"],
                properties=item["properties"]
            )

            entity.id = item["id"]

            entities.append(entity)

        world = simulation.world

        world.dimensions = state["dimensions"]
        world.tick = state["tick"]
        world.properties = state["properties"]
        world.entities = entities

        simulation.paused = state["paused"]

        return True

    def save_all(self, manager):

        with manager.lock:

            for name in manager.list():

                simulation = manager.get(name)

                self.save(name, simulation)
