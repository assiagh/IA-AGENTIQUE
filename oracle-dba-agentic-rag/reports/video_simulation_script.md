# 2-Minute Simulation Script

Hello, this is my Agentic RAG project for Oracle database administration.

The knowledge base is built from three PDF course documents: Oracle architecture and administration, backup and recovery strategies, and tablespaces/datafiles/ASM management.

I run the system from the command line with this example:

```powershell
python run.py "What is an Oracle instance?"
```

The LangGraph workflow starts with a planner node. It identifies the Oracle DBA topic and creates a retrieval plan. Then the retrieval node searches the PDF-derived document base using TF-IDF vectorization.

After retrieval, the relevance grader checks whether the retrieved pages are strong enough. If the relevance score is too low, the graph rewrites the query with more Oracle DBA keywords and retrieves again.

The answer node then generates a cited answer from the retrieved pages. In this example, the system retrieves the Oracle architecture PDF and explains the Oracle instance using the SGA and background process context.

I also run:

```powershell
python evaluate.py
```

This evaluates 20 questions: 10 simple questions and 10 complex scenario questions. The system exports the answer, response time, relevance score, retrieved documents, and graph trace to JSON and CSV files.

The main limitation is that the offline model is simpler than a real LLM. With an OpenAI API key, the same LangGraph architecture can use a stronger model while preserving the same tools, state, memory, and evaluation process.
