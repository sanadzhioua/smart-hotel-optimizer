# Smart Hotel Revenue & Occupancy Optimizer

Plateforme intelligente d'optimisation des revenus et du taux d'occupation pour les hôtels.

## 🚀 Quick Start

### Prérequis
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker & Docker Compose (optionnel)

### Installation

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### Lancer le projet

```bash
# Terminal 1 - Backend
cd backend
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

### Avec Docker

```bash
docker-compose up -d
```

## 📁 Structure

```
├── backend/          # FastAPI + PostgreSQL
├── frontend/         # Next.js 14
├── data/            # Données seed & modèles ML
└── docker-compose.yml
```

## 🔗 URLs

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📄 License

MIT
