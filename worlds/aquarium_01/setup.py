import random

from engine.entity import Entity
from . import config


def create_organism(world):

    radius = config.INITIAL_RADIUS

    # Random position within the aquarium

    position = [
        random.uniform(radius, dimension - radius)
        for dimension in world.dimensions
    ]

    # Individual motivations

    drives = [random.random() for _ in range(3)]
    total = sum(drives)
    drives = [value / total for value in drives]

    # Individual properties

    properties = {
        "velocity": [0.0, 0.0, 0.0],
        "radius": radius,
        "energy": config.INITIAL_ENERGY,
        "age": 0,
        "perception_radius": config.PERCEPTION_RADIUS,
        "max_speed": config.MAX_SPEED,
        "attached": False,
        "connections": [],
        "social_drive": drives[0],
        "exploration_drive": drives[1],
        "nutrient_drive": drives[2]
    }

    organism = Entity(
        position=position,
        entity_type="organism",
        properties=properties
    )

    return organism


def initialize(world):

    for _ in range(config.INITIAL_POPULATION):

        organism = create_organism(world)

        world.add_entity(organism)

    initialize_nutrients(world)

def create_nutrient_source(position):

    return Entity(
        position=position,
        entity_type="nutrient_source",
        properties={
            "radius": config.NUTRIENT_SOURCE_RADIUS,
            "capacity": config.NUTRIENT_CAPACITY,
            "nutrients": config.NUTRIENT_CAPACITY,
            "regeneration_rate": config.NUTRIENT_REGENERATION,
            "feeding_radius": config.FEEDING_RADIUS,
            "feeding_capacity": config.FEEDING_CAPACITY,
            "color": "#D6B56A"
        }
    )

def initialize_nutrients(world):

    for position in config.NUTRIENT_POSITIONS:

        source = create_nutrient_source(position)

        world.add_entity(source)

