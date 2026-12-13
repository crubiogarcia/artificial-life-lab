from .experiment_03 import restore_biodiversity
from .specialization import update_energy_sharing, recovery_feeding
from .experiment import reintroduce_species
from .ecology import update_ecology, food_efficiency
from .history import record_history
from .lifecycle import update_lifecycle
from .feeding import survival_velocity
import math
import random

from engine.rule_engine import Rule
from . import config
from .species import initialize_species


# ========================================
# VECTOR OPERATIONS
# ========================================

def add(a, b):

    return [
        a[0] + b[0],
        a[1] + b[1],
        a[2] + b[2]
    ]


def subtract(a, b):

    return [
        a[0] - b[0],
        a[1] - b[1],
        a[2] - b[2]
    ]


def multiply(v, scalar):

    return [
        v[0] * scalar,
        v[1] * scalar,
        v[2] * scalar
    ]


def distance_squared(a, b):

    dx = a[0] - b[0]
    dy = a[1] - b[1]
    dz = a[2] - b[2]

    return dx * dx + dy * dy + dz * dz


def length(v):

    return math.sqrt(
        v[0] * v[0] +
        v[1] * v[1] +
        v[2] * v[2]
    )


def normalize(v):

    magnitude = length(v)

    if magnitude < 1e-9:
        return [0.0, 0.0, 0.0]

    return multiply(v, 1.0 / magnitude)


def random_direction():

    return normalize([
        random.gauss(0, 1),
        random.gauss(0, 1),
        random.gauss(0, 1)
    ])


# ========================================
# SPATIAL INDEX
# ========================================

class SpatialHash:

    def __init__(self, entities, cell_size):

        self.cell_size = cell_size
        self.cells = {}

        for entity in entities:

            key = self.get_key(entity.position)

            self.cells.setdefault(key, []).append(entity)


    def get_key(self, position):

        return tuple(
            math.floor(v / self.cell_size)
            for v in position
        )


    def query(self, position, radius):

        x, y, z = self.get_key(position)

        reach = math.ceil(
            radius / self.cell_size
        )

        for dx in range(-reach, reach + 1):

            for dy in range(-reach, reach + 1):

                for dz in range(-reach, reach + 1):

                    key = (
                        x + dx,
                        y + dy,
                        z + dz
                    )

                    yield from self.cells.get(key, ())


# ========================================
# PERCEPTION
# ========================================

def perceive(agent, spatial_index):

    radius = agent.properties["perception_radius"]

    radius_squared = radius * radius

    return [
        other
        for other in spatial_index.query(
            agent.position,
            radius
        )
        if other.id != agent.id
        and distance_squared(
            agent.position,
            other.position
        ) <= radius_squared
    ]


# ========================================
# SOCIAL BEHAVIOUR
# ========================================

def social_attraction(agent, neighbours):

    force = [0.0, 0.0, 0.0]

    preferred = config.PREFERRED_SOCIAL_DISTANCE

    perception = agent.properties["perception_radius"]

    count = 0

    for other in neighbours:

        offset = subtract(
            other.position,
            agent.position
        )

        d = length(offset)

        if d < 1e-9:
            continue

        # Repulsion below preferred distance

        if d < preferred:

            strength = -config.SOCIAL_REPULSION * (
                1.0 - d / preferred
            )

        # Attraction above preferred distance

        else:

            span = perception - preferred

            if span <= 0:
                continue

            t = (d - preferred) / span

            strength = 4.0 * t * (1.0 - t)

        direction = multiply(
            offset,
            1.0 / d
        )

        force = add(
            force,
            multiply(direction, strength)
        )

        count += 1

    if count:

        force = multiply(
            force,
            1.0 / count
        )

    return force


# ========================================
# EXPLORATION
# ========================================

def exploration(agent, world):

    p = agent.properties

    memory = p.setdefault("memory", [])

    # Record spatial memory

    if world.tick % config.MEMORY_INTERVAL == 0:

        memory.append(list(agent.position))

        if len(memory) > config.EXPLORATION_MEMORY:

            memory.pop(0)

    # Reuse previous exploration direction

    if (
        "exploration_direction" in p
        and world.tick % config.EXPLORATION_INTERVAL != 0
    ):

        return p["exploration_direction"]

    best_direction = [0.0, 0.0, 0.0]
    best_score = -1.0

    # Evaluate candidate directions

    for _ in range(config.EXPLORATION_CANDIDATES):

        direction = random_direction()

        target = add(
            agent.position,
            multiply(
                direction,
                p["perception_radius"]
            )
        )

        inside = all(
            0 <= target[i] <= world.dimensions[i]
            for i in range(3)
        )

        if not inside:
            continue

        score = min(
            distance_squared(target, previous)
            for previous in memory
        ) if memory else 1.0

        if score > best_score:

            best_score = score
            best_direction = direction

    p["exploration_direction"] = best_direction

    return best_direction


# ========================================
# NUTRIENT ATTRACTION
# ========================================



# ========================================
# NUTRIENT LIFECYCLE
# ========================================


# ========================================
# ORGANISM METABOLISM
# ========================================

def energy_level(agent):

    energy = agent.properties.get(
        "energy", config.MAX_ENERGY
    )

    return max(
        0.0,
        min(1.0, energy / config.MAX_ENERGY)
    )


def update_metabolism(world):

    dt = 1.0 / config.TICKS_PER_SECOND

    for agent in world.entities:

        if agent.type != "organism":
            continue

        p = agent.properties

        species = p.get("species", "social")

        multiplier = config.METABOLIC_MULTIPLIERS.get(
            species, 1.0
        )

        speed = length(
            p.get("velocity", [0.0, 0.0, 0.0])
        )

        metabolism = (
            config.BASE_METABOLISM * multiplier
        )

        movement_cost = (
            config.MOVEMENT_ENERGY_COST * speed
        )

        cost = (
            (metabolism + movement_cost)
            * dt
            * p.get("niche_factor", 1.0)
        )

        p["energy"] = max(
            0.0,
            min(
                config.MAX_ENERGY,
                p.get("energy", config.MAX_ENERGY) - cost
            )
        )


def update_nutrients(world):

    dt = 1.0 / config.TICKS_PER_SECOND

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    sources = [
        e for e in world.entities
        if e.type == "nutrient_source"
    ]

    for source in sources:

        p = source.properties

        capacity = p["capacity"]
        nutrients = p["nutrients"]
        regeneration = config.NUTRIENT_REGENERATION

        feeding_radius = p.get(
            "feeding_radius",
            config.FEEDING_RADIUS
        )

        feeding_capacity = p.get(
            "feeding_capacity",
            config.FEEDING_CAPACITY
        )

        recovering = p.setdefault("recovering", False)
        recovery_until = p.setdefault("recovery_until", 0)

        # Regenerate nutrients

        nutrients = min(
            capacity,
            nutrients + regeneration * dt
        )

        # Recovery phase

        if recovering:

            nutrients = recovery_feeding(
                source, organisms, nutrients, dt
            )

            if (
                world.tick >= recovery_until
                and nutrients >= capacity *
                    config.NUTRIENT_RECOVERY_THRESHOLD
            ):
                p["recovering"] = False

            p["nutrients"] = nutrients
            continue

        # Find organisms within feeding radius

        nearby = [
            agent for agent in organisms
            if distance_squared(
                agent.position,
                source.position
            ) <= feeding_radius ** 2
        ]

        nearby.sort(
            key=lambda agent: distance_squared(
                agent.position,
                source.position
            )
        )

        feeders = nearby[:feeding_capacity]

        p["feeding_count"] = len(feeders)

        # Nutrient consumption

        consumption = (
            len(feeders)
            * config.NUTRIENT_CONSUMPTION
            * dt
        )

        consumed = min(nutrients, consumption)

        nutrients = max(
            0.0,
            nutrients - consumed
        )

        if feeders:

            energy_gain = (
                consumed
                * config.NUTRIENT_ENERGY_GAIN
                / len(feeders)
            )

            for agent in feeders:

                p_agent = agent.properties

                p_agent["energy"] = min(
                    config.MAX_ENERGY,
                    p_agent.get("energy", config.MAX_ENERGY)
                    + energy_gain * food_efficiency(agent)
                )

        p["nutrients"] = nutrients

        # Start recovery when depleted

        if nutrients <= capacity * config.NUTRIENT_EXHAUSTION_THRESHOLD:

            p["recovering"] = True

            p["recovery_until"] = (
                world.tick
                + config.NUTRIENT_RECOVERY_TICKS
            )

            p["feeding_count"] = 0


def calculate_feeding_slots(sources, spatial_index):

    feeding_slots = {}

    for source in sources:

        capacity = source.properties.get(
            "feeding_capacity",
            config.FEEDING_CAPACITY
        )

        radius = config.FEEDING_COMPETITION_RADIUS

        nearby = [
            agent
            for agent in spatial_index.query(
                source.position,
                radius
            )
            if distance_squared(
                agent.position,
                source.position
            ) <= radius ** 2
        ]

        nearby.sort(
            key=lambda agent: (
                distance_squared(
                    agent.position,
                    source.position
                ),
                str(agent.id)
            )
        )

        feeding_slots[source.id] = {
            "capacity": capacity,
            "occupants": {
                agent.id
                for agent in nearby[:max(0, capacity)]
            }
        }

    return feeding_slots


def nutrient_attraction(agent, sources, feeding_slots):

    perception = agent.properties["perception_radius"]

    perception_squared = perception * perception

    force = [0.0, 0.0, 0.0]

    for source in sources:

        d_squared = distance_squared(
            agent.position,
            source.position
        )

        if (
            d_squared > perception_squared
            or d_squared < 1e-18
        ):
            continue

        if source.properties.get("recovering", False):
            continue

        available = source.properties["nutrients"]
        capacity = source.properties["capacity"]

        if available <= 0 or capacity <= 0:
            continue

        d = math.sqrt(d_squared)

        slots = feeding_slots[source.id]

        full = (
            len(slots["occupants"]) >= slots["capacity"]
        )

        if full and agent.id not in slots["occupants"]:

            direction = normalize(
                subtract(agent.position, source.position)
            )

            strength = config.FEEDING_REPULSION * (
                1.0 - d / perception
            )

            force = add(
                force,
                multiply(direction, strength)
            )

            continue

        concentration = available / capacity

        strength = concentration * (
            1.0 - d / perception
        )

        offset = subtract(
            source.position,
            agent.position
        )

        direction = multiply(
            offset,
            1.0 / d
        )

        force = add(
            force,
            multiply(direction, strength)
        )

    return force


# ========================================
# PHYSICAL SEPARATION
# ========================================

def separation(agent, neighbours):

    force = [0.0, 0.0, 0.0]

    radius = agent.properties["radius"]

    for other in neighbours:

        minimum = (
            radius + other.properties["radius"]
        )

        interaction_distance = max(
    		minimum * 1.5,
    		config.PERSONAL_SPACE
	)

        d_squared = distance_squared(
            agent.position,
            other.position
        )

        if d_squared >= interaction_distance ** 2:
            continue

        d = math.sqrt(d_squared)

        strength = (
            interaction_distance - d
        ) / interaction_distance

        if d > 1e-9:

            offset = subtract(
                agent.position,
                other.position
            )

            direction = multiply(
                offset,
                1.0 / d
            )

        else:

            direction = random_direction()

        force = add(
            force,
            multiply(direction, strength)
        )

    return force


# ========================================
# AUTONOMOUS DECISION
# ========================================


def species_behaviour(agent, neighbours, world):

    species = agent.properties.get("species")

    if species == "solitary":

        force = [0.0, 0.0, 0.0]
        radius = agent.properties["perception_radius"]

        for other in neighbours:

            offset = subtract(
                agent.position,
                other.position
            )

            d = length(offset)

            if 1e-9 < d < radius:

                strength = 1.0 - d / radius

                force = add(
                    force,
                    multiply(
                        normalize(offset),
                        strength
                    )
                )

        return multiply(force, 2.0)

    if species == "settler":

        z = agent.position[2]
        target = agent.properties["radius"]

        strength = min(
            1.0,
            max(0.0, (z - target) / 10.0)
        )

        return [0.0, 0.0, -strength * 1.5]

    return [0.0, 0.0, 0.0]


def decide(agent, neighbours, sources, world, feeding_slots):

    survival = survival_velocity(
        agent,
        sources,
        world,
        feeding_slots
    )

    if survival is not None:
        return survival



    p = agent.properties

    # Individual motivations

    social = multiply(
        social_attraction(agent, neighbours),
        p["social_drive"] * (
            0.4 + 0.6 * energy_level(agent)
        )
    )

    explore = multiply(
        exploration(agent, world),
        p["exploration_drive"]
    )

    nutrients = multiply(
        nutrient_attraction(agent, sources, feeding_slots),
        p["nutrient_drive"] * (
            1.0 + config.HUNGER_FACTOR *
            (1.0 - energy_level(agent))
        )
    )

    # Physical constraint

    repel = multiply(
        separation(agent, neighbours),
        config.SEPARATION_WEIGHT
    )

    # Combine behavioural vectors

    direction = add(
        add(social, explore),
        add(nutrients, repel)
    )

    # Limit speed without forcing maximum speed

    direction = add(
        direction,
        species_behaviour(agent, neighbours, world)
    )

    magnitude = length(direction)

    desired_velocity = multiply(
        direction,
        p["max_speed"] * (
            config.MIN_SPEED_FACTOR
            + (1.0 - config.MIN_SPEED_FACTOR)
            * energy_level(agent)
        ) / max(1.0, magnitude)
    )

    # Smooth changes in velocity

    current_velocity = p["velocity"]

    factor = config.STEERING_FACTOR

    return add(
        multiply(current_velocity, 1.0 - factor),
        multiply(desired_velocity, factor)
    )


# ========================================
# MOVEMENT
# ========================================

def move(agent, velocity, world):

    dt = 1.0 / config.TICKS_PER_SECOND

    radius = agent.properties["radius"]

    position = add(
        agent.position,
        multiply(velocity, dt)
    )

    # Aquarium boundaries

    for i in range(3):

        lower = radius
        upper = world.dimensions[i] - radius

        if position[i] < lower:

            position[i] = lower
            velocity[i] = abs(velocity[i])

        elif position[i] > upper:

            position[i] = upper
            velocity[i] = -abs(velocity[i])

    agent.position = position

    agent.properties["velocity"] = velocity

    agent.properties["age"] += dt


# ========================================
# SIMULATION UPDATE
# ========================================


def enforce_feeding_capacity(world):

    organisms = [
        e for e in world.entities
        if e.type == "organism"
    ]

    sources = [
        e for e in world.entities
        if e.type == "nutrient_source"
    ]

    radius = config.FEEDING_COMPETITION_RADIUS
    capacity = config.FEEDING_CAPACITY

    for source in sources:

        nearby = [
            agent for agent in organisms
            if distance_squared(
                agent.position,
                source.position
            ) <= radius ** 2
        ]

        if len(nearby) <= capacity:
            continue

        nearby.sort(
            key=lambda agent: distance_squared(
                agent.position,
                source.position
            )
        )

        # Only the closest organisms can remain.

        excess = nearby[capacity:]

        for agent in excess:

            direction = normalize(
                subtract(
                    agent.position,
                    source.position
                )
            )

            if length(direction) < 1e-9:
                direction = random_direction()

            body_radius = agent.properties["radius"]

            # Find a valid position outside the zone.

            directions = [direction] + [
                random_direction()
                for _ in range(64)
            ]

            for outward in directions:

                candidate = add(
                    source.position,
                    multiply(outward, radius + body_radius)
                )

                inside = all(
                    body_radius <= candidate[i]
                    <= world.dimensions[i] - body_radius
                    for i in range(3)
                )

                if not inside:
                    continue

                # Avoid entering another nutrient zone.

                if any(
                    distance_squared(
                        candidate, other.position
                    ) <= radius ** 2
                    for other in sources
                ):
                    continue

                agent.position = candidate

                agent.properties["velocity"] = multiply(
                    outward,
                    agent.properties["max_speed"]
                )

                agent.properties["exploration_direction"] = outward

                break


def update_organisms(world):

    initialize_species(world)

    organisms = [
        entity
        for entity in world.entities
        if entity.type == "organism"
    ]

    sources = [
        entity
        for entity in world.entities
        if entity.type == "nutrient_source"
    ]

    # Build spatial index once per tick

    spatial_index = SpatialHash(
        organisms,
        config.SPATIAL_CELL_SIZE
    )

    feeding_slots = calculate_feeding_slots(
        sources,
        spatial_index
    )

    decisions = {}

    # Phase 1: Perception and decisions

    for agent in organisms:

        if agent.properties["attached"]:
            continue

        neighbours = perceive(
            agent,
            spatial_index
        )

        decisions[agent.id] = decide(
            agent,
            neighbours,
            sources,
            world,
            feeding_slots
        )

    # Phase 2: Movement

    for agent in organisms:

        if agent.id in decisions:

            move(
                agent,
                decisions[agent.id],
                world
            )


# ========================================
# REGISTER RULES
# ========================================

RULES = [

    Rule(
        "Experiment 03",
        restore_biodiversity,
        priority=35
    ),


    Rule(
        "Social energy sharing",
        update_energy_sharing,
        priority=5
    ),


    Rule(
        "Species reintroduction",
        reintroduce_species,
        priority=30
    ),


    Rule(
        "Ecological niches",
        update_ecology,
        priority=25
    ),


    Rule(
        "Historical recording",
        record_history,
        priority=-100
    ),


    Rule(
        "Life cycle",
        update_lifecycle,
        priority=-5
    ),


    Rule(
        "Organism metabolism",
        update_metabolism,
        priority=20
    ),


    Rule(
        "Nutrient lifecycle",
        update_nutrients,
        priority=10
    ),


    Rule(
        "Autonomous movement",
        update_organisms,
        priority=0
    ),

    Rule(
        "Strict feeding capacity",
        enforce_feeding_capacity,
        priority=-10
    )

]
