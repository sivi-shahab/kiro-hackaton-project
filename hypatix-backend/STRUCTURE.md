hypatix-backend/
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── scripts/
│   ├── setup.sh
│   ├── test-audit.sh
│   └── test-knowledge.sh
├── shared/
│   ├── __init__.py
│   ├── database.py
│   ├── auth.py
│   ├── config.py
│   ├── middleware.py
│   ├── audit.py
│   ├── knowledge.py
│   ├── document_processor.py
│   └── utils.py
├── services/
│   ├── gateway/
│   │   ├── main.py
│   │   ├── routes.py
│   │   └── middleware.py
│   ├── auth/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── routes.py
│   │   ├── schemas.py
│   │   └── services.py
│   ├── ai-core/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── routes.py
│   │   ├── ml_models/
│   │   └── processors.py
│   ├── analytics/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── routes.py
│   │   └── aggregators.py
│   ├── notifications/
│   │   ├── main.py
│   │   ├── routes.py
│   │   └── providers.py
│   ├── files/
│   │   ├── main.py
│   │   ├── routes.py
│   │   └── storage.py
│   ├── audit/
│   │   ├── main.py
│   │   └── Dockerfile
│   └── knowledge/
│       ├── main.py
│       └── Dockerfile
├── migrations/
│   ├── 001_add_audit_logs.py
│   └── 002_add_knowledge_base.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_ai_core.py
│   ├── test_analytics.py
│   ├── test_audit.py
│   └── test_knowledge.py
└── docs/
    ├── api.md
    ├── deployment.md
    └── architecture.md
