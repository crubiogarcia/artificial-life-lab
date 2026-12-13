---
name: create-entity
description: Design new entity types, organisms, species,
  agents and resources with configurable properties,
  behaviours and visual representations.
---

# Create Entity

## Objective

Introduce a new type of entity into an existing
Artificial Life Lab world.

## Workflow

1. Identify the target world.
2. Inspect engine/entity.py and engine/world.py.
3. Inspect the world's setup and existing rules.
4. Define the entity type and properties.
5. Define its initialisation procedure.
6. Define its interactions with existing entities.
7. Implement its visual representation.
8. Extend world-specific statistics if relevant.
9. Validate creation and simulation behaviour.
10. Document its properties and parameters.

## Entity design

Consider:

- Spatial position and dimensions.
- Physical or abstract properties.
- Perception.
- Movement.
- Resource consumption.
- Interactions.
- Lifecycle.
- Memory.
- Inheritance and mutation, where appropriate.

Only implement properties relevant to the
requested simulation.

## Constraints

- Use existing entity interfaces.
- Keep properties JSON-serialisable.
- Preserve compatibility with persistence.
- Keep entity-specific logic inside the world.
- Avoid modifying the generic viewer.
- Limit memory usage and computational cost.

## Deliverable

A functional entity type integrated into the
world's initialisation, rules and visualisation.
