class Rule:

    def __init__(self, name, function, priority=0):
        self.name = name
        self.function = function
        self.priority = priority
        self.enabled = True

    def execute(self, world):
        if self.enabled:
            self.function(world)


class RuleEngine:

    def __init__(self):
        self.rules = []

    def add_rule(self, rule):
        self.rules.append(rule)
        self.rules.sort(
            key=lambda r: r.priority,
            reverse=True
        )

    def remove_rule(self, rule):
        self.rules.remove(rule)

    def update(self, world):
        for rule in self.rules:
            rule.execute(world)
