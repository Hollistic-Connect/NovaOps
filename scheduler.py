from core.brain import asyncio

_jobs = []

def list_jobs():
    # TODO integrate real scheduler
    return _jobs

def get_job(job_id):
    for j in _jobs:
        if j.get('id') == job_id:
            return j
    return None

__all__ = ["list_jobs", "get_job"] 