
import os
import sys
import json

from instabox import Client


def main():
    raw_accounts = os.environ.get("INSTABOX_ACCOUNTS", "").strip()

    if not raw_accounts:
        sys.exit("INSTABOX_ACCOUNTS secret is missing")

    try:
        accounts = json.loads(raw_accounts)
    except json.JSONDecodeError as exc:
        sys.exit(f"Invalid INSTABOX_ACCOUNTS JSON: {exc}")

    if not isinstance(accounts, list) or not accounts:
        sys.exit("At least one account must be configured")

    total = 0
    successful = 0
    failed = 0

    for account_index, account in enumerate(accounts, start=1):
        api_key = account.get("api_key", "").strip()
        machines = account.get("machines", [])

        print(f"\n========== ACCOUNT {account_index} ==========")

        if not api_key:
            print("Skipping account: API key is missing")
            failed += len(machines)
            continue

        if not isinstance(machines, list) or not machines:
            print("Skipping account: No machines configured")
            continue

        # Create a separate client for each Instabox account.
        os.environ["INSTABOX_API_KEY"] = api_key

        try:
            client = Client()
        except Exception as exc:
            print(f"Could not initialize account: {exc}")
            failed += len(machines)
            continue

        for machine in machines:
            machine = str(machine).strip()

            if not machine:
                continue

            total += 1
            print(f"\n---------- {machine} ----------")

            try:
                box = client.machines.ensure_running(machine)
                print(f"{machine} is running")

                result = client.machines.exec(
                    box.id,
                    "sudo -n systemctl restart mammal-stack; "
                    "docker ps --format '{{.Names}}: {{.Status}}'",
                )

                output = (
                    getattr(result, "stdout", "") or ""
                ).strip()

                print(output or "No containers listed")

                successful += 1

            except Exception as exc:
                failed += 1
                print(f"Failed: {machine}: {exc}")

    print("\n========== SUMMARY ==========")
    print(f"Total machines: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    main()
