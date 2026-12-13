
import random

SPECIES = {
    "social": {
        "count": 8,
        "social_drive": 0.65,
        "exploration_drive": 0.15,
        "nutrient_drive": 0.20,
        "max_speed": 2.0
    },
    "explorer": {
        "count": 7,
        "social_drive": 0.10,
        "exploration_drive": 0.75,
        "nutrient_drive": 0.15,
        "max_speed": 2.5
    },
    "gatherer": {
        "count": 6,
        "social_drive": 0.10,
        "exploration_drive": 0.20,
        "nutrient_drive": 0.70,
        "max_speed": 2.8
    },
    "solitary": {
        "count": 5,
        "social_drive": 0.0,
        "exploration_drive": 0.80,
        "nutrient_drive": 0.20,
        "max_speed": 2.2
    },
    "settler": {
        "count": 4,
        "social_drive": 0.15,
        "exploration_drive": 0.35,
        "nutrient_drive": 0.50,
        "max_speed": 0.8
    }
}


def assign_species(agent, name):

    profile = SPECIES[name]
    p = agent.properties

    p["species"] = name

    keys = [
        "social_drive",
        "exploration_drive",
        "nutrient_drive"
    ]

    values = [
        profile[key] * random.uniform(0.85, 1.15)
        for key in keys
    ]

    total = sum(values)

    for key, value in zip(keys, values):
        p[key] = value / total

    p["max_speed"] = (
        profile["max_speed"] *
        random.uniform(0.9, 1.1)
    )

    p["attached"] = False


def initialize_species(world):

    if world.properties.get("species_version") == 1:
        return

    from .setup import create_organism

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    roster = [
        name
        for name, profile in SPECIES.items()
        for _ in range(profile["count"])
    ]

    while len(organisms) < len(roster):
        agent = create_organism(world)
        world.add_entity(agent)
        organisms.append(agent)

    while len(organisms) > len(roster):
        agent = organisms.pop()
        world.remove_entity(agent)

    random.shuffle(roster)

    for agent, name in zip(organisms, roster):
        assign_species(agent, name)

    for entity in world.entities:
        if entity.type == "nutrient_source":
            entity.properties["feeding_capacity"] = 6

    world.properties["species_version"] = 1

