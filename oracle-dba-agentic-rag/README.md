# Evaluation finale - Agentic RAG Oracle DBA

Projet individuel realise pour le module Agentic RAG.  
Le sujet choisi est l'administration Oracle Database : architecture Oracle, sauvegarde/restauration RMAN, tablespaces, datafiles et ASM.

L'objectif est de construire un assistant capable de repondre a des questions DBA a partir des documents PDF du cours, en utilisant **LangGraph** pour definir explicitement le graphe de raisonnement. Le projet n'utilise pas `create_agent`.

## Stack utilisee

- Orchestration : LangGraph `StateGraph`
- Base documentaire : PDF lus directement depuis `data/documents/`
- Recherche : vectorisation TF-IDF locale
- LLM : Gemini API optionnel, OpenAI optionnel, et modele local heuristique si aucune cle API n'est configuree
- Evaluation : 10 questions simples + 10 questions complexes

## Documents utilises

Les fichiers PDF dans `data/documents/` sont :

- `oracle_architecture_and_administration.pdf`
- `backup_and_recovery_strategies.pdf`
- `tablespaces_datafiles_asm_management.pdf`

Le systeme extrait le texte de chaque page au moment du chargement, puis garde le nom du PDF et le numero de page pour les citations.

## Structure du projet

```text
.
|-- main.py                         # Chat CLI interactif
|-- run.py                          # Execution d'une seule question
|-- ingest.py                       # Verification de la base documentaire
|-- generate_graph.py               # Genere graph.mmd
|-- generate_report.py              # Genere le rapport PDF final
|-- generate_report_fr.py           # Genere le rapport PDF final en francais
|-- generate_simple_report_fr.py    # Genere un rapport court et simple en francais
|-- create_simulation_video.py      # Genere une simulation animee
|-- evaluate.py                     # Evaluation simple depuis questions.json
|-- evaluation/
|   |-- questions.py                # 10 questions simples + 10 complexes
|   |-- run_evaluation.py           # Evaluation format package
|-- src/oracle_dba_rag/
|   |-- graph.py                    # Architecture LangGraph
|   |-- tools.py                    # Retriever + outils de diagnostic DBA
|   |-- vector_store.py             # TF-IDF local
|   |-- documents.py                # Chargement PDF et decoupage des documents
|   |-- llm.py                      # Couche LLM
|   |-- schema.py                   # State du graphe
|-- reports/
|   |-- Oracle_DBA_Agentic_RAG_Report.pdf
|   |-- evaluation_results.csv
|   |-- evaluation_results.json
|   |-- graph.mmd
|   |-- simulation_video.gif
```

## Installation

```powershell
cd C:\Users\CNSS\Documents\Codex\2026-06-24\fo\outputs\oracle-dba-agentic-rag
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Optionnel, pour utiliser Gemini au lieu du fallback local :

```powershell
copy .env.example .env
```

Puis ajouter la cle Gemini dans `.env` :

```env
GEMINI_API_KEY=your_gemini_key_here
GEMINI_MODEL=gemini-3-flash
GEMINI_FALLBACK_MODELS=gemini-3.1-flash-lite,gemini-2.5-flash,gemini-2.5-flash-lite
```

Si tu veux utiliser OpenAI a la place, tu peux aussi renseigner `OPENAI_API_KEY`. Le projet choisit l'ordre suivant : Gemini, puis OpenAI, puis fallback local. Si Gemini retourne une erreur temporaire comme `500/high demand`, le projet essaie les modeles Gemini de secours puis utilise le fallback local au lieu de bloquer l'interface.

## Lancer l'assistant

Mode interactif :

```powershell
python main.py
```

Une seule question :

```powershell
python run.py "What is an Oracle instance?"
```

Lancer l'interface Streamlit :

```powershell
streamlit run app.py
```

Verifier la base documentaire :

```powershell
python ingest.py
```

Generer le graphe :

```powershell
python generate_graph.py
```

Generer le rapport PDF :

```powershell
python generate_report.py
```

Generer le rapport PDF en francais :

```powershell
python generate_report_fr.py
```

Generer le rapport court et simple en francais :

```powershell
python generate_simple_report_fr.py
```

Generer la simulation video :

```powershell
python create_simulation_video.py
```

Executer tous les livrables de fin :

```powershell
python ingest.py
python generate_graph.py
python evaluate.py
python generate_report.py
python generate_report_fr.py
python generate_simple_report_fr.py
python create_simulation_video.py
```

## Architecture Agentic RAG

Le graphe suit cette logique :

```text
planner + diagnostic tools
        |
        v
retrieve -> grade_relevance -> answer -> memory_update
              |
              v
         rewrite_query -> retrieve
```

Les noeuds principaux :

- `planner` : prepare la strategie de recherche et appelle des petits outils de diagnostic DBA.
- `retrieve` : interroge la base documentaire extraite des PDF.
- `grade_relevance` : calcule si les documents recuperes sont assez pertinents.
- `rewrite_query` : reformule la requete si les documents sont faibles.
- `answer` : construit une reponse citee avec les pages sources.
- `memory_update` : garde un resume de l'echange.

## Outils crees

- `OracleDBARetrievalTool` : recherche dans les PDF Oracle architecture, backup/recovery, tablespaces/datafiles/ASM.
- `build_dba_checklist` : ajoute une petite checklist DBA selon le type de question :
  backup RMAN, ASM, tablespaces/datafiles, instance/memoire/processus.

Ces outils rendent le projet plus agentique : le systeme ne fait pas seulement une recherche, il ajoute aussi une analyse operationnelle simple avant de repondre.

## Evaluation

```powershell
python -m evaluation.run_evaluation
```

ou :

```powershell
python evaluate.py
```

L'evaluation execute 20 questions :

- 10 questions simples
- 10 questions complexes/scenarios DBA

Les resultats sont sauvegardes dans :

- `reports/evaluation_results.csv`
- `reports/evaluation_results.json`
- `reports/Oracle_DBA_Agentic_RAG_Report.pdf`
- `reports/Rapport_Oracle_DBA_Agentic_RAG_FR.pdf`
- `reports/Rapport_Simple_Oracle_DBA_Agentic_RAG_FR.pdf`
- `reports/simulation_video.gif`

Les colonnes importantes sont : question, reponse, temps de reponse, score de pertinence, documents recuperes, trace du graphe et notes d'outils.

## Resultats obtenus

Lors du dernier test local :

- Nombre de questions : 20
- Pertinence moyenne : environ `0.34`
- Temps moyen : environ `0.03s` avec le fallback local

Les questions complexes donnent souvent de bons resultats parce qu'elles contiennent plus de mots techniques : RMAN, instance, SGA, PGA, checkpoint, tablespace, datafile, ASM, recovery, etc.

## Limites

- La recherche TF-IDF reste lexicale, pas semantique.
- Le fallback local sert surtout a demontrer le fonctionnement sans cle API.
- Certains textes extraits des PDF gardent une mise en forme imparfaite.
- Une vraie version production devrait utiliser embeddings, reranking et interface web.

## Auteur

Projet individuel - Master IIBDCC  
Theme personnel choisi : Oracle Database Administration
