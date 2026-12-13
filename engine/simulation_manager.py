import time
import threading


class SimulationManager:

    def __init__(self):
        self.simulations = {}
        self.next_ticks = {}
        self.running = False
        self.lock = threading.RLock()

    def add(self, name, simulation):

        with self.lock:

            if name in self.simulations:
                raise ValueError("Simulation already exists")

            self.simulations[name] = simulation
            self.next_ticks[name] = time.monotonic()
            simulation.paused = True

    def create(self, world_name, simulation_name):

        from main import load_world

        simulation = load_world(world_name)

        self.add(simulation_name, simulation)

        return simulation

    def get(self, name):

        with self.lock:
            return self.simulations[name]

    def remove(self, name):

        with self.lock:
            del self.simulations[name]
            del self.next_ticks[name]

    def list(self):

        with self.lock:
            return list(self.simulations.keys())

    def pause(self, name):

        with self.lock:
            self.simulations[name].pause()

    def resume(self, name):

        with self.lock:
            self.simulations[name].resume()
            self.next_ticks[name] = time.monotonic()

    def step(self, name):

        with self.lock:

            simulation = self.simulations[name]

            if not simulation.paused:
                raise RuntimeError("Pause simulation first")

            simulation.step()

    def update(self):

        with self.lock:

            for name, simulation in self.simulations.items():

                if simulation.paused:
                    continue

                now = time.monotonic()

                if now >= self.next_ticks[name]:

                    simulation.step()

                    interval = 1 / simulation.ticks_per_second

                    self.next_ticks[name] = max(
                        now + interval,
                        time.monotonic()
                    )

    def run(self):

        self.running = True

        try:
            while self.running:
                self.update()
                time.sleep(0.005)

        finally:
            self.running = False

    def stop(self):
        self.running = False
