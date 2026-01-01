import asyncio
import sys
import os
from temporalio.client import Client
from workflow import AutoScaleWorkflow  # Assure-toi que c’est bien le fichier 'workflows.py'

async def main():
    cpu_arg = int(sys.argv[1]) if len(sys.argv) > 1 else 20

    # Connexion au serveur Temporal (fermeture propre dans un bloc finally)
    client = await Client.connect("localhost:7233")
    result = await client.execute_workflow(
        AutoScaleWorkflow.run,
        cpu_arg,
        id=f"autoscale-prod-{cpu_arg}",
        task_queue="autoscale-queue"
    )
    print("Résultat :", result)
    # Evite les crashes de finalisation gRPC/protobuf observés avec PyGILState_Release.
    os._exit(0)

# Exécuter le script
asyncio.run(main())
