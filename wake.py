
import os
import sys

from instabox import Client

MACHINES = [
    machine.strip()
    for machine in os.environ.get(
        "INSTABOX_MACHINES",
        os.environ.get("INSTABOX_MACHINE", "")
    ).split(",")
    if machine.strip()
]

if not MACHINES:
    sys.exit(
        "INSTABOX_MACHINES is not set. "
        "Provide the exact machine names from the dashboard."
    )

client = Client()  # Reads INSTABOX_API_KEY from environment

for MACHINE in MACHINES:
    print(f"\n========== {MACHINE} ==========")

    try:
        # Starts or resumes the machine and waits until ready.
        box = client.machines.ensure_running(MACHINE)

        print(f"{MACHINE} is running")

        # Restart stack and list running containers.
        try:
            result = client.machines.exec(
                box.id,
                "sudo -n systemctl restart mammal-stack; "
                "docker ps --format '{{.Names}}: {{.Status}}'",
            )

            output = (
                getattr(result, "stdout", "") or ""
            ).strip()

            print(output or "No containers listed")

        except Exception as exc:
            print(f"Could not start stack on {MACHINE}: {exc}")

    except Exception as exc:
        print(f"Could not wake {MACHINE}: {exc}")
        continue
