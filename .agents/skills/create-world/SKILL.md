---
name: create-world
description: Create new artificial life worlds and
  computational simulations from natural language
  descriptions using the Artificial Life Lab framework.
  Use when designing a new ecosystem, environment,
  simulation or collection of interacting entities.
---

# Create World

## Objective

Transform a natural language description into a
self-contained simulation world compatible with
Artificial Life Lab.

## Architecture

Each world must be independent of other worlds.

Keep world-specific implementations inside:

    worlds/<world_name>/

Do not introduce world-specific logic into the
generic engine, server or viewer.

## Required files

- config.py: world dimensions and parameters.
- setup.py: initial conditions and entities.
- rules.py: simulation rules and behaviour.

## Optional files

- visuals.js: world-specific visual representation.
- statistics.js: live statistical indicators.
- history.py: historical data recording.
- charts.js: historical chart definitions.

Additional modules may be created when needed.

## Workflow

### 1. Understand the world

Identify:

- World dimensions and spatial constraints.
- Entity types.
- Environmental conditions.
- Initial population.
- Entity properties.
- Interactions between entities.
- Resources and constraints.
- Expected emergent behaviour.

Ask for clarification only when a missing decision
prevents meaningful implementation.

### 2. Inspect the framework

Read the relevant implementation files in:

- engine/
- main.py
- server.py
- viewer/

Inspect aquarium_01 as a reference implementation.

Verify actual class signatures and interfaces.
Do not invent engine methods or assumptions.

### 3. Design the world

Define entity properties, configurable parameters,
initial conditions and behavioural rules.

Separate independent behaviours into modules
when appropriate.

Prefer local interactions over centrally
orchestrated behaviour.

### 4. Implement

Create a new directory under worlds/.

Never overwrite an existing world without
explicit approval.

Use the existing engine interfaces.

Keep configuration parameters separate from
behavioural implementations.

### 5. Visualise

Provide world-specific visuals when appropriate.

Use the existing axonometric renderer and
its supported drawing interfaces.

Do not modify the generic renderer for
world-specific visual requirements.

### 6. Define observations

Identify measurable indicators that describe
the evolution of the system.

Implement world-specific statistics and
historical charts when relevant.

### 7. Validate

Check Python syntax and imports.

Verify world discovery and initialisation.

Run a short isolated simulation.

Check entity properties, spatial boundaries,
population limits and numerical stability.

Do not modify live simulation data during testing.

### 8. Document

Explain:

- World concept.
- Entity types.
- Behavioural rules.
- Configuration parameters.
- Expected emergent behaviour.
- Performance considerations.
- How to run the world.
- Known limitations.

## Performance constraints

The framework targets lightweight simulations,
including Raspberry Pi deployments.

- Limit unbounded population growth.
- Avoid unnecessary pairwise interactions.
- Use spatial indexing when appropriate.
- Run expensive rules at configurable intervals.
- Avoid external dependencies unless necessary.
- Keep visualisation calculations in the browser.
- Never require live LLM inference during simulation.

## Deliverable

A functional, independently configurable world
that can run using the existing simulation engine.
