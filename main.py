import argparse
import importlib
import threading
import signal

from pathlib import Path

from engine.world import World
from engine.rule_engine import Rule, RuleEngine
from engine.simulation import Simulation
from engine.simulation_manager import SimulationManager
from engine.persistence import Persistence


ROOT = Path(__file__).resolve().parent
WORLDS_DIR = ROOT / "worlds"
SAVE_INTERVAL = 600


def list_worlds():

    return sorted(
        folder.name
        for folder in WORLDS_DIR.iterdir()
        if folder.is_dir()
        and folder.name.isidentifier()
        and (folder / "config.py").is_file()
        and (folder / "setup.py").is_file()
        and (folder / "rules.py").is_file()
    )


def load_world(name):

    if name not in list_worlds():
        raise ValueError(f"World '{name}' not found")

    config = importlib.import_module(
        f"worlds.{name}.config"
    )

    setup = importlib.import_module(
        f"worlds.{name}.setup"
    )

    rules = importlib.import_module(
        f"worlds.{name}.rules"
    )

    world = World(config.DIMENSIONS)

    setup.initialize(world)

    rule_engine = RuleEngine()

    for rule in rules.RULES:

        new_rule = Rule(
            rule.name,
            rule.function,
            rule.priority
        )

        new_rule.enabled = rule.enabled

        rule_engine.add_rule(new_rule)

    return Simulation(
        world,
        rule_engine,
        config.TICKS_PER_SECOND
    )


def main():

    from server import Server

    parser = argparse.ArgumentParser(
        description="Artificial Life Lab"
    )

    parser.add_argument("worlds", nargs="*")
    parser.add_argument("--list", action="store_true")

    args = parser.parse_args()

    if args.list:

        print("Available worlds:")

        for name in list_worlds():
            print(f" - {name}")

        return

    manager = SimulationManager()

    persistence = Persistence(ROOT / "data")

    for name in args.worlds:

        simulation = load_world(name)

        manager.add(name, simulation)

        if persistence.restore(name, simulation):

            print(f"Restored world: {name}")
            print(f"Tick: {simulation.world.tick}")

        else:

            manager.resume(name)

            print(f"Created world: {name}")

    shutdown = threading.Event()

    def handle_shutdown(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, handle_shutdown)

    def autosave():

        while not shutdown.wait(SAVE_INTERVAL):

            try:

                if manager.list():

                    persistence.save_all(manager)

                    print("Autosave completed")

            except Exception as error:

                print(f"Autosave error: {error}")

    scheduler = threading.Thread(
        target=manager.run,
        daemon=True
    )

    saver = threading.Thread(
        target=autosave,
        daemon=True
    )

    scheduler.start()
    saver.start()

    print("Artificial Life Lab")
    print(f"Active simulations: {len(manager.list())}")
    print(f"Autosave interval: {SAVE_INTERVAL}s")

    try:

        Server(manager).run()

    except KeyboardInterrupt:

        print("Stopping laboratory")

    finally:

        shutdown.set()

        manager.stop()

        scheduler.join()
        saver.join()

        persistence.save_all(manager)

        print("World states saved")


if __name__ == "__main__":
    main()
