---
name: create-rule
description: Design, implement or modify simulation rules,
  entity behaviours, interactions and environmental
  processes within an Artificial Life Lab world.
---

# Create Rule

## Objective

Translate a behavioural description into a modular,
configurable simulation rule.

## Workflow

1. Identify the target world.
2. Inspect its existing rules and entity properties.
3. Inspect engine/rule_engine.py.
4. Define the rule's inputs and expected effects.
5. Identify interactions with existing rules.
6. Choose an appropriate execution priority.
7. Define configurable parameters in config.py.
8. Implement and register the rule.
9. Validate in an isolated simulation.
10. Document behaviour and limitations.

## Design principles

- Keep rules independent where possible.
- Prefer local interactions.
- Avoid hardcoded experimental parameters.
- Preserve unrelated existing behaviours.
- Consider rule execution order.
- Avoid unintended creation or loss of resources.
- Support previously saved entity properties.
- Avoid unbounded memory or population growth.
- Use configurable execution intervals.

## Safety

Never reset or modify a running experiment
without explicit approval.

Do not introduce changes into the generic
engine unless specifically requested.

Check for conflicts with existing rules.

## Deliverable

A registered, tested and documented simulation
rule compatible with the target world.
