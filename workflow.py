from temporalio import workflow
from datetime import timedelta
from activities_llm import analyze_with_llm
from activities_k8s import scale_k8s

@workflow.defn
class AutoScaleWorkflow:

    @workflow.run
    async def run(self, cpu_usage: int) -> str:

        # 1️⃣ Analyse via LLM (activity)
        llm_recommendation = await workflow.execute_activity(
            analyze_with_llm,
            cpu_usage,
            start_to_close_timeout=timedelta(seconds=5),
        )

        # 2️⃣ Décision déterministe avec scale up et scale down
        #    On sécurise avec un fallback local sur les seuils pour éviter NO_ACTION
        #    quand le LLM est hésitant.
        decision = llm_recommendation
        if cpu_usage < 30 and decision != "SCALE_DOWN":
            decision = "SCALE_DOWN"
        elif cpu_usage > 70 and decision != "SCALE_UP":
            decision = "SCALE_UP"

        if cpu_usage > 70 and decision == "SCALE_UP":
            await workflow.execute_activity(
                scale_k8s,
                5,  # réplicas pour scale up
                # On laisse une fenêtre plus large pour éviter les expirations côté Temporal.
                start_to_close_timeout=timedelta(seconds=60),
            )
            return "Scaling UP exécuté"

        elif cpu_usage < 30 and decision == "SCALE_DOWN":
            await workflow.execute_activity(
                scale_k8s,
                1,  # réplicas pour scale down
                start_to_close_timeout=timedelta(seconds=60),
            )
            return "Scaling DOWN exécuté"

        return "Aucune action"
