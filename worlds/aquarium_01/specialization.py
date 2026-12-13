import math
import random

from . import config


def update_energy_sharing(world):

    interval = config.NICHE_UPDATE_INTERVAL

    if world.tick % interval != 0:
        return

    socials = [
        e for e in world.entities
        if e.type == "organism"
        and e.properties.get("species") == "social"
    ]

    dt = interval / config.TICKS_PER_SECOND

    donors = [
        e for e in socials
        if e.properties["energy"] >
            config.SOCIAL_DONOR_ENERGY
    ]

    receivers = [
        e for e in socials
        if e.properties["energy"] <
            config.SOCIAL_RECEIVER_ENERGY
    ]

    receivers.sort(
        key=lambda e: e.properties["energy"]
    )

    for donor in donors:

        p = donor.properties

        candidates = [
            e for e in receivers
            if e.properties["energy"] <
                config.SOCIAL_RECEIVER_ENERGY
            and math.dist(
                donor.position, e.position
            ) <= config.SOCIAL_SHARING_RADIUS
        ]

        if not candidates:
            continue

        receiver = candidates[0]
        r = receiver.properties

        amount = min(
            config.SOCIAL_SHARING_RATE * dt,
            p["energy"] - config.SOCIAL_DONOR_ENERGY,
            config.SOCIAL_RECEIVER_ENERGY - r["energy"]
        )

        if amount > 0:

            p["energy"] -= amount
            r["energy"] += amount


def can_feed_during_recovery(agent):

    return (
        agent.properties.get("species") == "solitary"
    )


def recovery_feeding(source, organisms, nutrients, dt):

    p = source.properties

    radius = p.get(
        "feeding_radius",
        config.FEEDING_RADIUS
    )

    capacity = p.get(
        "feeding_capacity",
        config.FEEDING_CAPACITY
    )

    feeders = [
        e for e in organisms
        if can_feed_during_recovery(e)
        and math.dist(
            e.position, source.position
        ) <= radius
    ]

    feeders.sort(
        key=lambda e: math.dist(
            e.position, source.position
        )
    )

    feeders = feeders[:capacity]

    p["feeding_count"] = len(feeders)

    if not feeders:
        return nutrients

    demand = (
        len(feeders)
        * config.NUTRIENT_CONSUMPTION
        * config.SOLITARY_RECOVERY_CONSUMPTION
        * dt
    )

    # Preserve at least half the regeneration rate

    budget = (
        config.NUTRIENT_REGENERATION * dt * 0.5
    )

    consumed = min(
        demand,
        budget,
        nutrients
    )

    gain = (
        consumed
        * config.NUTRIENT_ENERGY_GAIN
        / len(feeders)
    )

    for agent in feeders:

        agent.properties["energy"] = min(
            config.MAX_ENERGY,
            agent.properties["energy"] + gain
        )

    return nutrients - consumed


def reproduction_probability(species, organisms):

    population = len(organisms)

    if not population:
        return 1.0

    count = sum(
        e.properties.get("species") == species
        for e in organisms
    )

    frequency = count / population

    return max(
        0.05,
        1.0 - config.FREQUENCY_SELECTION_STRENGTH
        * frequency
    )

