# Lien sur Youtube :

https://youtu.be/wORI-TxXLZ4

# IA_agentique_Temporal

Temporal workflow qui déclenche un autoscaling Kubernetes en combinant une analyse via GPT et une décision déterministe (seuils CPU >70 % ou <30 %).

## Prérequis
- Python 3.10+ avec `pip`
- Temporal en local (`localhost:7233`)
- Accès API OpenAI (clé `OPENAI_API_KEY`)
- `kubectl` configuré vers le cluster cible

Installe les dépendances principales :
```bash
pip install temporalio openai
```

## Variables d'environnement
- `OPENAI_API_KEY` (obligatoire) : clé API OpenAI.
- `OPENAI_MODEL` (optionnel) : modèle chat GPT à utiliser, par défaut `gpt-3.5-turbo` (version gratuite).

## Lancer le worker
```bash
python worker.py
```

## Démarrer un workflow d'autoscaling
```bash
python start_workflow.py 50   # passe la charge CPU en argument (ex. 20 ou 85)
```

Le workflow exécute l'activité `analyze_with_llm` pour obtenir une recommandation (`SCALE_UP`, `SCALE_DOWN`, `NO_ACTION`), puis applique ou non un `kubectl scale` selon les seuils CPU et la réponse du modèle.

## Étapes de mise en route
1) `pip install temporalio openai` et exporter `OPENAI_API_KEY`
2) `sudo snap install temporal`
3) `temporal server start-dev`
4) `python worker.py` (redémarrer après toute modification de code)
5) `python start_workflow.py <charge_cpu>` (par ex. `20` pour scale down, `85` pour scale up)

Notes d'exécution :
- L'activité `scale_k8s` lance uniquement `kubectl scale` (pas d'attente de rollout) pour accélérer la réponse; le déploiement continue en arrière-plan.
- Les timeouts d'activité sont à 10s pour le `kubectl scale` et 10s pour l'appel LLM. Ajuster si nécessaire selon la latence du cluster ou du modèle.
