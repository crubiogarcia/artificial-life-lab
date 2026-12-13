import json
from pathlib import Path
from datetime import datetime, timezone

from . import config


HISTORY_PATH = Path("data/aquarium_01_history.jsonl")

GENETIC_PROPERTIES = [
    "social_drive",
    "exploration_drive",
    "nutrient_drive",
    "max_speed"
]


def summarize(values):

    if not values:
        return None

    return {
        "mean": round(sum(values) / len(values), 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4)
    }


def record_history(world):

    if not config.HISTORY_ENABLED:
        return

    if world.tick % config.HISTORY_INTERVAL != 0:
        return

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    sources = [
        e for e in world.entities
        if e.type == "nutrient_source"
    ]

    groups = {}

    for agent in organisms:

        p = agent.properties
        species = p.get("species", "unknown")

        groups.setdefault(species, []).append(p)

    species_stats = {}

    for species, agents in groups.items():

        species_stats[species] = {
            "population": len(agents),

            "energy": summarize([
                p.get("energy", 0)
                for p in agents
            ]),

            "max_generation": max(
                p.get("generation", 0)
                for p in agents
            ),

            "genetics": {
                key: summarize([
                    p[key]
                    for p in agents
                    if key in p
                ])
                for key in GENETIC_PROPERTIES
            }
        }

    lifecycle = world.properties.get(
        "lifecycle", {}
    )

    record = {
        "experiment": world.properties.get(
            "experiment", "original"
        ),

        "experiment_events": world.properties.get(
            "experiment_events", []
        ),

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "tick": world.tick,

        "population": len(organisms),

        "births": lifecycle.get("births", 0),

        "deaths": lifecycle.get("deaths", 0),

        "max_generation": max(
            (
                e.properties.get("generation", 0)
                for e in organisms
            ),
            default=0
        ),

        "average_energy": summarize([
            e.properties.get("energy", 0)
            for e in organisms
        ]),

        "species": species_stats,

        "resources": [
            {
                "id": str(source.id),

                "nutrients": round(
                    source.properties["nutrients"], 2
                ),

                "capacity": source.properties["capacity"],

                "recovering": source.properties.get(
                    "recovering", False
                )
            }
            for source in sources
        ]
    }

    try:

        HISTORY_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with HISTORY_PATH.open("a") as file:

            file.write(
                json.dumps(record, separators=(",", ":"))
                + "\n"
            )

    except OSError as error:

        print("History recording error:", error)

