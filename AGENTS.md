# Artificial Life Lab

## Purpose

A lightweight, AI-extensible framework for artificial
life, emergent behaviour and computational experimentation.

AI agents assist in designing simulations.
Simulations run independently of AI models.

## Architecture

- engine/: generic simulation infrastructure.
- viewer/: generic web visualisation.
- worlds/: independent simulation worlds.
- data/: local simulation states and history.
- .agents/skills/: reusable agent skills.
- docs/: technical documentation.
- tests/: automated validation.

## Development principles

- Keep the engine and viewer world-independent.
- Encapsulate world-specific logic inside worlds/.
- Prefer modular rules and emergent behaviour.
- Keep parameters configurable.
- Maintain Raspberry Pi compatibility.
- Avoid unnecessary external dependencies.
- Inspect existing interfaces before implementing changes.
- Use relevant skills from .agents/skills/.
- Validate new worlds in isolated simulations.

## Data safety

- Never overwrite existing simulation states.
- Never modify running experiments without approval.
- Preserve historical data.
- Never commit credentials or private configuration.
- Do not require AI inference during simulation.

All source code and documentation should be in English.
