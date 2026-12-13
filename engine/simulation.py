import time


class Simulation:

    def __init__(self, world, rule_engine, ticks_per_second=10):

        if ticks_per_second <= 0:
            raise ValueError("Tick rate must be positive")

        self.world = world
        self.rule_engine = rule_engine
        self.ticks_per_second = ticks_per_second
        self.running = False
        self.paused = False

    def step(self):
        self.rule_engine.update(self.world)
        self.world.tick += 1

    def run(self):
        self.running = True

        try:
            while self.running:
                start = time.monotonic()

                if not self.paused:
                    self.step()

                interval = 1 / self.ticks_per_second
                elapsed = time.monotonic() - start

                time.sleep(max(0, interval - elapsed))

        finally:
            self.running = False

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False

    def stop(self):
        self.running = False
