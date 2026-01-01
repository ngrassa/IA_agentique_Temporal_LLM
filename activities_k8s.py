from temporalio import activity
import subprocess


@activity.defn
async def scale_k8s(replicas: int):
    # Apply the desired replica count as fast as possible; no rollout wait here
    # to avoid blocking the activity when the cluster is slow to schedule pods.
    subprocess.run(
        [
            "kubectl",
            "scale",
            "deployment",
            "myapp",
            f"--replicas={replicas}",
            "-n",
            "production",
        ],
        check=True,
    )
