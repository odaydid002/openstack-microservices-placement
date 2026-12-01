
import subprocess

from best_fit import servers, services, best_fit

# ==========================================
# CONFIGURATION DES WORKERS
# ==========================================

workers = {
    "worker1": "IP_WORKER1",
    "worker2": "IP_WORKER2",
    "worker3": "IP_WORKER3"
}

username = "ubuntu"
key_file = "cle-openstack.pem"


# ==========================================
# DEPLOYER UN MICROSERVICE
# ==========================================

def deploy_service(service, worker):

    ip = workers[worker]
    container_name = service["name"]

    remote_command = (
        f"sudo docker rm -f {container_name} "
        f">/dev/null 2>&1 || true; "
        f"sudo docker run -d "
        f"--name {container_name} "
        f"nginx:alpine"
    )

    ssh_command = [
        "ssh",
        "-i", key_file,
        "-o", "StrictHostKeyChecking=accept-new",
        f"{username}@{ip}",
        remote_command
    ]

    print("\n================================")
    print("Service :", container_name)
    print("Worker :", worker)
    print("IP :", ip)
    print("================================")

    result = subprocess.run(
        ssh_command,
        capture_output=True,
        text=True
    )

    if result.returncode == 0:

        print("Deployment reussi")
        print(result.stdout)

    else:

        print("Erreur de deployment")
        print(result.stderr)


# ==========================================
# PROGRAMME PRINCIPAL
# ==========================================

if __name__ == "__main__":

    # Calcul Best Fit
    placements, unplaced, remaining = best_fit(
        servers,
        services
    )

    print("\n=== PLACEMENT BEST FIT ===")

    for placement in placements:

        print(
            placement["service"],
            "->",
            placement["server"]
        )

    # Déploiement Docker
    print("\n=== DEPLOIEMENT ===")

    for placement in placements:

        deploy_service(
            placement,
            placement["server"]
        )

    print("\n=== DEPLOIEMENT TERMINE ===")
