import os
import sys

from instabox import Client

MACHINE = os.environ.get("INSTABOX_MACHINE", "").strip()
if not MACHINE:
    sys.exit("INSTABOX_MACHINE is not set (use the exact machine name from the dashboard)")

client = Client()  # reads INSTABOX_API_KEY from the environment

# Starts or resumes the machine if needed and waits until it is ready.
# On a machine that is already running this also counts as activity,
# which resets the 30-minute idle timer.
box = client.machines.ensure_running(MACHINE)
print(f"{MACHINE} is running")

# After a resume, containers may not have been brought back, so re-run the
# start script. It is idempotent: containers that are already running are
# left alone. A failure here should not fail the keep-alive.
try:
    r = client.machines.exec(
        box.id,
        "sudo -n systemctl restart mammal-stack; "
        "docker ps --format '{{.Names}}: {{.Status}}'",
    )
    print((getattr(r, "stdout", "") or "").strip() or "no containers listed")
except Exception as exc:  # noqa: BLE001
    print(f"could not start stack: {exc}")
