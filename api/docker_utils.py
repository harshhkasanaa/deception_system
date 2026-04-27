# api/docker_utils.py

import subprocess

def get_running_containers():
    try:
        result = subprocess.check_output(
            ["docker", "ps", "--format",
             "{{.Names}} {{.Ports}} {{.Status}}"],
            text=True
        )

        containers = []

        for line in result.strip().split("\n"):
            if not line:
                continue

            parts = line.split(" ", 2)

            name = parts[0]
            ports = parts[1]
            status = parts[2]

            containers.append({
                "name": name,
                "ports": ports,
                "status": status
            })

        return containers

    except Exception as e:
        return {"error": str(e)}