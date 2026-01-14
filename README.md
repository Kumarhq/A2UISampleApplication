# South Indian Restaurant - A2UI Sample Application

A modern restaurant ordering application built with **Google's A2UI Protocol** (Agent-to-User Interface) for seamless agent-driven interactions, powered by **Kimi K2 LLM**.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                         │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              A2UI Component Renderer                     │   │
│  │  (Dynamic UI based on agent responses)                   │   │
│  │  - Surfaces, Components, Data Binding                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│                    A2UI Protocol (JSONL/SSE)                    │
│           surfaceUpdate, dataModelUpdate, beginRendering        │
└──────────────────────────────┼──────────────────────────────────┘
                               │
┌──────────────────────────────┼──────────────────────────────────┐
│                        Backend (FastAPI)                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              A2UI Message Generator                      │   │
│  │  - surfaceUpdate, dataModelUpdate, beginRendering        │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│  ┌───────────────────────────┼───────────────────────────┐     │
│  │              Multi-Agent Orchestrator                  │     │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │     │
│  │  │  Order   │ │ Kitchen  │ │ Delivery │ │  Image   │ │     │
│  │  │  Agent   │ │  Agent   │ │  Agent   │ │  Agent   │ │     │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ │     │
│  └───────────────────────────────────────────────────────┘     │
│                              │                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              LLM Abstraction Layer                       │   │
│  │         (Kimi K2 / OpenAI / Anthropic / Local)          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                   SQLite Database                        │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## A2UI Protocol Implementation

This application implements Google's A2UI v0.8 specification:

### Message Types (Server → Client)
- **surfaceUpdate**: Delivers component definitions as flat list
- **dataModelUpdate**: Provides dynamic data for UI population
- **beginRendering**: Signals readiness to render with root component

### Message Types (Client → Server)
- **userAction**: Reports user interactions (order, selection, etc.)

### Component Model
- Adjacency list model (flat components with ID references)
- Data binding via BoundValue (literal or path)
- Standard catalog components: Card, Button, Text, Image, List, etc.

## Features

- **A2UI Protocol**: Dynamic UI generation based on agent responses
- **Multi-Agent System**: Specialized agents for ordering, kitchen, delivery
- **Kimi K2 LLM**: Powered by Moonshot AI (easily swappable)
- **SQLite Database**: Lightweight persistent storage
- **Docker Support**: Fully containerized deployment

## Tech Stack

- **Frontend**: React 18, TypeScript, TailwindCSS
- **Backend**: Python 3.11, FastAPI, SQLAlchemy
- **LLM**: Kimi K2 (OpenAI-compatible API)
- **Database**: SQLite
- **Containerization**: Docker, Docker Compose

## Quick Start

### Using Docker (Recommended)

```bash
# Copy environment file
cp .env.example .env

# Add your Kimi K2 API key
# Edit .env and set KIMI_API_KEY=your_api_key

# Build and run
docker-compose up --build
```

Access the application at http://localhost:3000

### Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `KIMI_API_KEY` | Kimi K2 API Key | Required |
| `KIMI_API_BASE` | Kimi K2 API Base URL | https://api.moonshot.cn/v1 |
| `LLM_PROVIDER` | LLM provider (kimi/openai/anthropic) | kimi |
| `DATABASE_URL` | SQLite database path | sqlite:///./restaurant.db |

## Swapping LLM Provider

The application uses an abstraction layer for easy LLM swapping:

```python
# In backend/.env
LLM_PROVIDER=openai  # or 'kimi', 'anthropic', 'local'
OPENAI_API_KEY=your_key
```

## Project Structure

```
├── backend/
│   ├── agents/           # Multi-agent system
│   │   ├── base.py       # Base agent class
│   │   ├── orchestrator.py # Agent orchestrator
│   │   ├── order.py      # Order management agent
│   │   ├── kitchen.py    # Kitchen status agent
│   │   ├── delivery.py   # Delivery tracking agent
│   │   └── image.py      # Image generation agent
│   ├── llm/              # LLM abstraction layer
│   │   ├── base.py       # LLM interface
│   │   ├── kimi.py       # Kimi K2 implementation
│   │   ├── openai_llm.py # OpenAI implementation
│   │   └── factory.py    # LLM factory
│   ├── a2ui/             # A2UI protocol implementation
│   │   ├── messages.py   # A2UI message types
│   │   ├── components.py # A2UI components
│   │   └── renderer.py   # A2UI renderer
│   ├── models/           # Database models
│   ├── routers/          # API routes
│   └── main.py           # FastAPI application
├── frontend/
│   ├── src/
│   │   ├── a2ui/         # A2UI renderer
│   │   ├── components/   # React components
│   │   └── App.tsx       # Main application
│   └── package.json
├── docker-compose.yml
└── README.md
```

## License

MIT License
