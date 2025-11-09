import json
import os
from datetime import datetime

# 1. Define one job as a dictionary (replace id/command as you wish)
job = {
    "id": "job1",
    "command": "echo 'Hello'",
    "state": "pending",
    "attempts": 0,
    "max_retries": 3,
    "created_at": datetime.utcnow().isoformat() + "Z",
    "updated_at": datetime.utcnow().isoformat() + "Z"
}

# 2. Check if jobs.json already exists
if os.path.exists("jobs.json"):
    with open("jobs.json", "r") as f:
        jobs = json.load(f)  # Load existing jobs (a list)
else:
    jobs = []  # Start a new list if file doesn't exist

# 3. Add the new job
jobs.append(job)

# 4. Save the updated job list back to jobs.json
with open("jobs.json", "w") as f:
    json.dump(jobs, f, indent=2)

# 5. Tell the user it worked
print(f"Job {job['id']} was added to jobs.json!")
