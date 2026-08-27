"""10 simple questions + 10 complex questions for Oracle DBA evaluation."""

SIMPLE_QUESTIONS = [
    "What is an Oracle instance?",
    "What is the System Global Area (SGA)?",
    "What does the LGWR background process do?",
    "What is the difference between SGA and PGA memory sharing?",
    "What is an RMAN Backup Set?",
    "What is the purpose of an incremental level 1 backup?",
    "What mode must the database be in to execute online, hot backups?",
    "What is a logical tablespace?",
    "What is a physical datafile?",
    "What is Oracle ASM?",
]

COMPLEX_QUESTIONS = [
    "Explain Oracle database startup stages from NOMOUNT to MOUNT and OPEN.",
    "Contrast the operational impacts and transaction handling of SHUTDOWN IMMEDIATE versus SHUTDOWN ABORT.",
    "How do the DBWn, LGWR, and CKPT background processes coordinate during a checkpoint?",
    "Design a backup strategy for a production system using RMAN level 0 and level 1 scripts.",
    "Explain the database recovery steps after losing a physical datafile due to disk failure.",
    "Describe how an administrator performs a Point-in-Time Recovery (PITR) to a specific timestamp.",
    "Explain the role of the UNDO tablespace in maintaining transaction isolation and Read Consistency.",
    "Describe how an administrator manages tablespace growth using AUTOEXTEND and adding datafiles.",
    "Explain ASM redundancy levels (External, Normal, High) and how failure groups protect data.",
    "Explain how RMAN restore and recovery operations work together using backups and redo logs.",
]
