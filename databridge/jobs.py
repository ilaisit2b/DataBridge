from .importer import ImportResult

class JobRegistry:
    def __init__(self):
        self._jobs = set()

    def completed(self, job_id):
        return job_id in self._jobs

    def complete(self, job_id):
        self._jobs.add(job_id)

class JobRunner:
    def __init__(self, registry, importer):
        self.registry = registry
        self.importer = importer

    def run(self, job_id, source, lines):
        if self.registry.completed(job_id):
            return ImportResult("SKIPPED", 0)
        result = self.importer.load(source, lines)
        if result.status == "SUCCESS":
            self.registry.complete(job_id)
        return result
