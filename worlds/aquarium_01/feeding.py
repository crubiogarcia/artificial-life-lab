from .specialization import can_feed_during_recovery
from .ecology import perception_factor
import math
from . import config


def survival_velocity(agent, sources, world, feeding_slots):

    p = agent.properties
    energy = p.get("energy", config.MAX_ENERGY)
    memory = p.setdefault("food_memory", [])

    # Increase food perception when starving

    perception = config.FOOD_PERCEPTION_RADIUS

    if energy <= config.CRITICAL_ENERGY:
        perception = max(
            perception,
            config.CRITICAL_PERCEPTION_RADIUS
        )


    perception *= perception_factor(agent)

    if (
        config.EXPLORER_GLOBAL_PERCEPTION
        and p.get("species") == "explorer"
    ):
        perception = math.sqrt(
            sum(d ** 2 for d in world.dimensions)
        )

    candidates = []
    current_target = p.get("feeding_target")

    for source in sources:

        sid = str(source.id)
        props = source.properties

        d = math.dist(agent.position, source.position)

        # Remember discovered sources

        if world.tick % config.FOOD_SEARCH_INTERVAL == 0:
            if d <= perception:
                if sid not in memory:
                    memory.append(sid)

        if d > perception and sid not in memory:
            continue

        if (
            props.get("recovering", False)
            and not can_feed_during_recovery(agent)
        ):
            continue

        if props["nutrients"] <= 0:
            continue

        slots = feeding_slots[source.id]

        if (
            len(slots["occupants"]) >= slots["capacity"]
            and agent.id not in slots["occupants"]
        ):
            continue

        score = d / max(
            0.1,
            props["nutrients"] / props["capacity"]
        )

        if sid == current_target:
            score *= 0.5

        candidates.append((score, source, d))

    del memory[:-config.FOOD_MEMORY_CAPACITY]

    # Stop feeding when recovered

    if energy >= config.FEEDING_TARGET_ENERGY:
        p.pop("feeding_target", None)
        return None

    if energy >= config.HUNGER_THRESHOLD and not current_target:
        return None

    if not candidates:
        p.pop("feeding_target", None)
        return None

    _, target, d = min(candidates, key=lambda x: x[0])

    p["feeding_target"] = str(target.id)

    radius = target.properties.get(
        "feeding_radius",
        config.FEEDING_RADIUS
    )

    # Remain within feeding zone

    if d <= radius * 0.8:
        return [
            v * config.FEEDING_SPEED_FACTOR
            for v in p["velocity"]
        ]

    # Move towards food

    level = max(0.0, min(1.0, energy / config.MAX_ENERGY))

    speed = p["max_speed"] * (
        config.MIN_SPEED_FACTOR
        + (1.0 - config.MIN_SPEED_FACTOR) * level
    )

    return [
        (target.position[i] - agent.position[i])
        / max(d, 1e-9) * speed
        for i in range(3)
    ]

