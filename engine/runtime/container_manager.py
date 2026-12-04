import docker

from uuid import uuid4
from docker.errors import DockerException, NotFound

from engine.repository.config import BenchmarkConfig


class ContainerOperationError(RuntimeError):
    """Raised when a container operation fails."""


def start_container(
    image_tag: str,
    config: BenchmarkConfig,
    target: str,
) -> dict:

    if target not in {"baseline", "candidate"}:
        raise ContainerOperationError("Invalid target.")

    container_name = (
        f"capacitydiff-runtime-{target}-{uuid4().hex[:8]}"
    )

    container = None
    client = None

    try:
        client = docker.from_env(timeout=60)

        image = client.images.get(image_tag)

        if image.labels.get("managed-by") != "capacitydiff":
            raise ContainerOperationError(
                "Image is not managed by CapacityDiff."
            )

        if image.labels.get("capacitydiff.target") != target:
            raise ContainerOperationError(
                "Image target does not match container target."
            )

        container = client.containers.run(
            image=image.id,
            name=container_name,
            detach=True,

            ports={
                f"{config.application_port}/tcp": (
                    "127.0.0.1",
                    None,
                )
            },

            nano_cpus=int(config.cpu_limit * 1_000_000_000),

            mem_limit=f"{config.memory_limit_mb}m",
            memswap_limit=f"{config.memory_limit_mb}m",

            privileged=False,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],

            pids_limit=128,

            restart_policy={"Name": "no"},

            labels={
                "managed-by": "capacitydiff",
                "capacitydiff.target": target,
                "capacitydiff.type": "benchmark-runtime",
            },
        )

        container.reload()

        if container.status != "running":
            raise ContainerOperationError(
                "Application container is not running."
            )

        port_key = f"{config.application_port}/tcp"

        bindings = container.attrs[
            "NetworkSettings"
        ]["Ports"].get(port_key)

        if not bindings:
            raise ContainerOperationError(
                "Container port was not allocated."
            )

        host_port = int(bindings[0]["HostPort"])

        return {
            "container_id": container.id,
            "container_name": container.name,
            "image_tag": image_tag,
            "target": target,
            "host_port": host_port,
            "application_port": config.application_port,
            "base_url": f"http://127.0.0.1:{host_port}",
            "cpu_limit": config.cpu_limit,
            "memory_limit_mb": config.memory_limit_mb,
            "status": "running",
        }

    except (DockerException, ContainerOperationError) as exc:

        if container is not None:
            try:
                container.remove(force=True)
            except DockerException:
                pass

        raise ContainerOperationError(
            f"Unable to start container: {exc}"
        ) from exc

    finally:
        if client is not None:
            client.close()


def remove_container(container_id: str) -> dict:

    client = docker.from_env(timeout=60)

    try:
        container = client.containers.get(container_id)

        labels = container.labels

        if (
            labels.get("managed-by") != "capacitydiff"
            or labels.get("capacitydiff.type")
            != "benchmark-runtime"
        ):
            raise ContainerOperationError(
                "Refusing to remove unmanaged container."
            )

        container.remove(force=True)

        return {
            "container_id": container_id,
            "status": "removed",
        }

    except NotFound:
        return {
            "container_id": container_id,
            "status": "already_removed",
        }

    except DockerException as exc:
        raise ContainerOperationError(
            f"Container removal failed: {exc}"
        ) from exc

    finally:
        client.close()