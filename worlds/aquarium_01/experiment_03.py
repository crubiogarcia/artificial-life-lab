import random
from datetime import datetime, timezone

from . import config
from .setup import create_organism
from .species import assign_species


def restore_biodiversity(world):

    experiment_id = "specialization_03"

    events = world.properties.setdefault(
        "experiment_events", []
    )

    if any(
        e.get("id") == experiment_id
        for e in events
    ):
        return

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    targets = [
        "explorer",
        "social",
        "solitary"
    ]

    missing = [
        name for name in targets
        if not any(
            e.properties.get("species") == name
            for e in organisms
        )
    ]

    requested = len(missing) * 5

    gatherers = [
        e for e in organisms
        if e.properties.get("species") == "gatherer"
    ]

    required = max(
        0,
        len(organisms) + requested
        - config.MAX_POPULATION
    )

    # Preserve at least 10 evolved Gatherers

    removal_count = min(
        required,
        max(0, len(gatherers) - 10)
    )

    removed = random.sample(
        gatherers, removal_count
    )

    available = max(
        0,
        config.MAX_POPULATION
        - len(organisms)
        + removal_count
    )

    newcomers = []
    introduced = {}

    for i in range(5):

        for name in missing:

            if available <= 0:
                break

            agent = create_organism(world)

            assign_species(agent, name)

            p = agent.properties

            p["energy"] = config.MAX_ENERGY
            p["generation"] = 0
            p["age"] = 0

            p["birth_tick"] = world.tick
            p["last_reproduction"] = world.tick

            p["food_memory"] = []

            p["introduced"] = True
            p["experiment"] = experiment_id

            newcomers.append(agent)

            introduced[name] = (
                introduced.get(name, 0) + 1
            )

            available -= 1

    for agent in removed:
        world.entities.remove(agent)

    for agent in newcomers:
        world.add_entity(agent)

    event = {
        "id": experiment_id,
        "tick": world.tick,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "introduced": introduced,
        "immigrants": len(newcomers),
        "removed": len(removed),
        "population_before": len(organisms),
        "population_after": (
            len(organisms)
            - len(removed)
            + len(newcomers)
        )
    }

    events.append(event)

    world.properties["experiment"] = experiment_id

    print("Experiment 03:", event)

