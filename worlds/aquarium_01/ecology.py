import math
from . import config


def update_ecology(world):

    if world.tick % config.NICHE_UPDATE_INTERVAL != 0:
        return

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    radius_squared = config.NICHE_RADIUS ** 2

    for agent in organisms:

        p = agent.properties
        species = p.get("species")

        factor = 1.0

        # Social organisms benefit from groups

        if species == "social":

            neighbours = 0

            for other in organisms:

                if other is agent:
                    continue

                d2 = sum(
                    (a - b) ** 2
                    for a, b in zip(
                        agent.position,
                        other.position
                    )
                )

                if d2 <= radius_squared:
                    neighbours += 1

                if neighbours >= config.SOCIAL_MIN_NEIGHBOURS:
                    factor = config.SOCIAL_METABOLISM_FACTOR
                    break

        # Solitary organisms benefit from isolation

        elif species == "solitary":

            isolated = True

            for other in organisms:

                if other is agent:
                    continue

                d2 = sum(
                    (a - b) ** 2
                    for a, b in zip(
                        agent.position,
                        other.position
                    )
                )

                if d2 <= radius_squared:
                    isolated = False
                    break

            if isolated:
                factor = config.SOLITARY_METABOLISM_FACTOR

        # Settlers benefit from the seabed

        elif species == "settler":

            if agent.position[2] <= config.SETTLER_NICHE_HEIGHT:

                factor = config.SETTLER_METABOLISM_FACTOR

        p["niche_factor"] = factor


def food_efficiency(agent):

    if agent.properties.get("species") == "gatherer":
        return config.GATHERER_FOOD_EFFICIENCY

    return 1.0


def perception_factor(agent):

    if agent.properties.get("species") == "explorer":
        return config.EXPLORER_PERCEPTION_FACTOR

    return 1.0

