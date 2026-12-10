from .cron import next_run


class Scheduler:
    def __init__(self):
        self.jobs = {}

    def add(self, name, every_minutes, last_run):
        self.jobs[name] = (every_minutes, last_run)

    def due(self, now):
        """Names of jobs whose next run is at or before `now` (an aware datetime)."""
        return sorted(
            name for name, (every, last) in self.jobs.items()
            if next_run(last, every) <= now
        )
