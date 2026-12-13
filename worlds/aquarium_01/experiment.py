import random
from datetime import datetime, timezone

from . import config
from .setup import create_organism
from .species import assign_species


def reintroduce_species(world):

    experiment_id = "ecological_niches_01"

    events = world.properties.setdefault(
        "experiment_events", []
    )

    # Prevent repeated intervention

    if any(
        e.get("id") == experiment_id
        for e in events
    ):
        return

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    species_names = [
        "social",
        "explorer",
        "solitary",
        "settler"
    ]

    missing = [
        name for name in species_names
        if not any(
            e.properties.get("species") == name
            for e in organisms
        )
    ]

    requested = len(missing) * 5

    # Remove only enough Gatherers to make room

    gatherers = [
        e for e in organisms
        if e.properties.get("species") == "gatherer"
    ]

    required_removals = max(
        0,
        len(organisms) + requested
        - config.MAX_POPULATION
    )

    removal_count = min(
        required_removals,
        max(0, len(gatherers) - 30)
    )

    removed = random.sample(
        gatherers,
        removal_count
    )

    newcomers = []

    available = max(
        0,
        config.MAX_POPULATION
        - len(organisms)
        + removal_count
    )

    introduced = {}

    # Prepare newcomers before modifying the world

    for i in range(5):

        for name in missing:

            if available <= 0:
                break

            agent = create_organism(world)

            assign_species(agent, name)

            p = agent.properties

            p["energy"] = config.MAX_ENERGY
            p["age"] = 0
            p["generation"] = 0
            p["birth_tick"] = world.tick
            p["last_reproduction"] = world.tick
            p["food_memory"] = []

            p["introduced"] = True
            p["experiment"] = experiment_id

            newcomers.append(agent)

            introduced[name] = introduced.get(name, 0) + 1

            available -= 1

    for agent in removed:
        world.entities.remove(agent)

    for agent in newcomers:
        world.add_entity(agent)

    event = {
        "id": experiment_id,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "tick": world.tick,
        "removed": removal_count,
        "introduced": introduced,
        "immigrants": len(newcomers),
        "population_before": len(organisms),
        "population_after": (
            len(organisms)
            - removal_count
            + len(newcomers)
        )
    }

    events.append(event)

    world.properties["experiment"] = experiment_id

    print("Ecological experiment:", event)

