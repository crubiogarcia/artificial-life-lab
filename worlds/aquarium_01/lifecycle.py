from .specialization import reproduction_probability
import random

from . import config
from .setup import create_organism


def mutate(value):

    return value * random.uniform(
        1.0 - config.MUTATION_RATE,
        1.0 + config.MUTATION_RATE
    )


def reproduce(parent, world):

    child = create_organism(world)

    p = parent.properties
    c = child.properties

    # Inherit species

    c["species"] = p.get("species", "social")

    # Genetic mutations

    keys = [
        "social_drive",
        "exploration_drive",
        "nutrient_drive"
    ]

    values = [mutate(p[key]) for key in keys]

    total = sum(values)

    for key, value in zip(keys, values):
        c[key] = value / total

    c["max_speed"] = mutate(p["max_speed"])

    # Transfer energy

    c["energy"] = config.OFFSPRING_ENERGY
    p["energy"] -= config.OFFSPRING_ENERGY

    # Position near parent

    radius = c["radius"]

    child.position = [
        max(
            radius,
            min(
                world.dimensions[i] - radius,
                parent.position[i]
                + random.uniform(-3.0, 3.0)
            )
        )
        for i in range(3)
    ]

    # Genealogy

    c["age"] = 0
    c["birth_tick"] = world.tick
    c["generation"] = p.get("generation", 0) + 1
    c["parent_id"] = str(parent.id)

    # Reproduction cooldown

    c["last_reproduction"] = world.tick
    p["last_reproduction"] = world.tick

    # Initial behaviour

    c["attached"] = False
    c["connections"] = []

    # Inherit limited knowledge of food

    c["food_memory"] = list(
        p.get("food_memory", [])
    )[:config.FOOD_MEMORY_CAPACITY]

    return child



def update_starvation(world, organisms):

    survivors = []
    deaths = []

    for agent in organisms:

        p = agent.properties

        if p.get("energy", 0) <= 0:

            since = p.setdefault(
                "starvation_since",
                world.tick
            )

            if (
                world.tick - since
                >= config.STARVATION_TICKS
            ):
                deaths.append(agent)
                continue

        else:
            p.pop("starvation_since", None)

        survivors.append(agent)

    for agent in deaths:
        world.entities.remove(agent)

    return survivors, len(deaths)


def update_lifecycle(world):

    if world.tick % config.LIFECYCLE_INTERVAL != 0:
        return

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    organisms, deaths = update_starvation(
        world, organisms
    )

    population = len(organisms)

    stats = world.properties.setdefault(
        "lifecycle",
        {"births": 0, "deaths": 0}
    )

    # Initialise lifecycle properties

    for agent in organisms:

        p = agent.properties

        p.setdefault("birth_tick", world.tick)
        p.setdefault("generation", 0)
        p.setdefault("last_reproduction", world.tick)

    # Reproduction

    births = []

    if population < config.MAX_POPULATION:

        random.shuffle(organisms)

        for agent in organisms:

            if population >= config.MAX_POPULATION:
                break

            p = agent.properties

            if p.get("energy", 0) < config.REPRODUCTION_ENERGY:
                continue

            age_seconds = (
                world.tick - p["birth_tick"]
            ) / config.TICKS_PER_SECOND

            if age_seconds < config.REPRODUCTION_MIN_AGE:
                continue

            if (
                world.tick - p["last_reproduction"]
                < config.REPRODUCTION_COOLDOWN_TICKS
            ):
                continue

            last_attempt = p.get(
                "last_reproduction_attempt",
                -config.FREQUENCY_SELECTION_INTERVAL
            )

            if (
                world.tick - last_attempt
                < config.FREQUENCY_SELECTION_INTERVAL
            ):
                continue

            p["last_reproduction_attempt"] = world.tick

            probability = reproduction_probability(
                p.get("species"),
                organisms + births
            )

            if random.random() > probability:
                continue

            child = reproduce(agent, world)

            births.append(child)
            population += 1

    for child in births:
        world.add_entity(child)

    stats["births"] += len(births)
    stats["deaths"] += deaths
    stats["population"] = population

