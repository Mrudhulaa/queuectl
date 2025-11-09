import click
import json
import os
import subprocess
import time
from datetime import datetime

JOBS_FILE = "jobs.json"

@click.group()
def cli():
    """QueueCTL command group."""
    pass

# Test command to check CLI setup
@cli.command()
def hello():
    """Test command for queuectl."""
    click.echo("Hello from queuectl!")

# Adds a job to the queue
@cli.command()
@click.argument("job_data")
def enqueue(job_data):
    """Add a new job to the queue. Pass a JSON string as argument."""
    try:
        job = json.loads(job_data)
    except Exception as e:
        click.echo(f"Invalid job data: {e}")
        return

    now = datetime.utcnow().isoformat() + "Z"
    job.setdefault("state", "pending")
    job.setdefault("attempts", 0)
    job.setdefault("max_retries", 3)
    job.setdefault("created_at", now)
    job["updated_at"] = now

    if os.path.exists(JOBS_FILE):
        with open(JOBS_FILE, "r") as f:
            jobs = json.load(f)
    else:
        jobs = []
    jobs.append(job)

    with open(JOBS_FILE, "w") as f:
        json.dump(jobs, f, indent=2)
    click.echo(f"Enqueued job: {job['id']}")

# Lists jobs, optionally filtered by state
@cli.command()
@click.option('--state', default=None, help='Filter jobs by state (pending, completed, dead)')
def list(state):
    """List jobs in the queue. Optionally filter by state."""
    if not os.path.exists(JOBS_FILE):
        click.echo("No jobs found.")
        return
    with open(JOBS_FILE, "r") as f:
        jobs = json.load(f)
    if state:
        jobs = [job for job in jobs if job.get('state') == state]
    if not jobs:
        click.echo("No jobs match your criteria.")
        return
    for job in jobs:
        click.echo(f"ID: {job['id']} | State: {job['state']} | Command: {job['command']} | Attempts: {job['attempts']}")

# Worker group for processing jobs
@click.group()
def worker():
    """Worker commands: start and stop workers."""
    pass

# Start worker(s) to process jobs
@worker.command()
@click.option('--count', default=1, help='Number of worker processes to start')
def start(count):
    """Start worker(s) to process jobs (one by one for now)."""
    if not os.path.exists(JOBS_FILE):
        click.echo("No jobs found.")
        return
    for _ in range(count):  # In this simple version, still runs sequentially
        with open(JOBS_FILE, "r") as f:
            jobs = json.load(f)
        pending_jobs = [job for job in jobs if job['state'] == 'pending']
        if not pending_jobs:
            click.echo("No pending jobs to process.")
            return
        # Grab the first pending job
        job = pending_jobs[0]
        idx = jobs.index(job)
        click.echo(f"Processing job: {job['id']} | {job['command']}")
        job['state'] = 'processing'
        job['updated_at'] = datetime.utcnow().isoformat() + "Z"
        jobs[idx] = job
        with open(JOBS_FILE, "w") as f:
            json.dump(jobs, f, indent=2)
        try:
            result = subprocess.run(job['command'], shell=True)
            if result.returncode == 0:
                job['state'] = 'completed'
                click.echo(f"Job {job['id']} completed successfully.")
            else:
                job['attempts'] += 1
                if job['attempts'] >= job['max_retries']:
                    job['state'] = 'dead'
                    click.echo(f"Job {job['id']} failed too many times. Moved to DLQ.")
                else:
                    job['state'] = 'pending'
                    click.echo(f"Job {job['id']} failed. Will retry.")
        except Exception as e:
            click.echo(f"Error running job: {e}")
            job['attempts'] += 1
            if job['attempts'] >= job['max_retries']:
                job['state'] = 'dead'
                click.echo(f"Job {job['id']} crashed too many times. Moved to DLQ.")
            else:
                job['state'] = 'pending'
                click.echo(f"Job {job['id']} crashed. Will retry.")
        job['updated_at'] = datetime.utcnow().isoformat() + "Z"
        jobs[idx] = job
        with open(JOBS_FILE, "w") as f:
            json.dump(jobs, f, indent=2)
        time.sleep(1)

cli.add_command(worker)

# Shows summary of jobs by state
@cli.command()
def status():
    """Show a summary of jobs by state."""
    if not os.path.exists(JOBS_FILE):
        click.echo("No jobs found.")
        return
    with open(JOBS_FILE, "r") as f:
        jobs = json.load(f)
    state_counts = {}
    for job in jobs:
        state = job.get("state", "unknown")
        state_counts[state] = state_counts.get(state, 0) + 1
    click.echo("Job State Summary:")
    for state, count in state_counts.items():
        click.echo(f"{state}: {count}")

if __name__ == "__main__":
    cli()
