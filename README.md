# Artificial Life Lab

<img width="1918" height="1028" alt="imagen" src="https://github.com/user-attachments/assets/2b650c00-55a8-493d-b9c4-7605d209e0fa" />


A computational laboratory for designing, simulating and observing artificial worlds.

## 1. Architecture

A modular Python simulation engine running continuously on a Raspberry Pi within a Docker container, with an independent, read-only web visualisation interface.

## 2. Project structure

| File or directory | Description |
|---|---|
| engine/world.py | World state and spatial dimensions |
| engine/entity.py | Entities and individual properties |
| engine/rule_engine.py | Definition and execution of rules |
| engine/simulation.py | Simulation clock and evolution |
| engine/simulation_manager.py | Multi-world scheduling |
| engine/persistence.py | State storage and restoration |
| worlds/ | Custom world definitions |
| data/ | Persistent simulation states |
| viewer/ | Axonometric web visualisation |
| main.py | Application entry point |
| server.py | Read-only HTTP API |
| compose.yaml | Docker configuration |
| Dockerfile | Python environment |

## 3. World definition

Each world is defined through three Python files:

- config.py: spatial dimensions and simulation frequency.
- setup.py: initial entities, environmental properties and conditions, through initialize(world).
- rules.py: collection of rules governing the evolution of the world, exposed as RULES.

The engine is independent of the creative definition of each world.

## 4. Simulation lifecycle

1. Load the world definition.
2. Initialise or restore its state.
3. Register the simulation.
4. Execute rules at each tick.
5. Update the world state.
6. Save periodic checkpoints.
7. Expose the state through the read-only API.

Multiple simulations can evolve independently within the same engine.

## 5. Commands

Start the laboratory:

`docker compose up -d`

Stop the laboratory:

`docker compose stop`

Restart the laboratory:

`docker compose restart`

List available worlds:

`docker compose exec artificial-life-lab python main.py --list`

Monitor logs:

`docker compose logs -f`

Monitor computational resources:

`docker stats artificial-life-lab`

To select which worlds run automatically, specify their names after `python main.py` in compose.yaml and recreate the container.

## 6. Persistence

- JSON checkpoints stored in data/.
- Automatic saving every 10 mins.
- Final save during graceful shutdown.
- Restoration of saved states during startup.
- World and entity properties must be JSON-compatible.
- Exact stochastic reproducibility is not currently supported.

## 7. Visualisation

Local web interface:

http://localhost:8000/

The viewer allows observation and selection of active simulations without modifying their evolution.

## 8. Hardware and environment

- Raspberry Pi 4
- 4 GB RAM
- ARM64 architecture
- Python 3.12
- Docker
- Memory allocation: 512 MiB
- CPU allocation: 1 CPU

## 9. Security

- Local network access.
- Read-only source code.
- Writable data directory.
- Non-root container user.
- No additional Linux capabilities.
- Read-only HTTP API.
- No privilege escalation.

Authentication and HTTPS are not implemented. Do not expose the service directly to the internet.

## 10. Design principles

- Separation between engine and world definitions.
- Independent world states.
- Extensible rules and entities.
- Continuous simulation.
- Persistent evolution.
- Separation between simulation and observation.
- Computational efficiency.
- Creative freedom.
