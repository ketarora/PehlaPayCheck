# PehlaPaycheck

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?style=for-the-badge&logo=next.js&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-45/45_Passed-0D9465?style=for-the-badge)

A premium, deterministic tax calculation engine and dynamic visualization dashboard for Indian salaried professionals (FY 2025-26). 

***

## 🧠 Why This Exists

Navigating your first salary structure shouldn't involve decoding jargon or relying on generic blog calculators that don't apply to your specific edge cases. Furthermore, relying on AI chatbots for financial math often leads to dangerous hallucinations.

**PehlaPaycheck solves this by combining:**
- A **100% deterministic Python engine** for all mathematical calculation (zero LLM math).
- A **Semantic RAG architecture** for fielding natural language questions, grounding answers strictly in actual IT Act citations.
- A **Premium interactive visualization dashboard** built in React, replacing standard boring forms with dynamic salary waterfall charts and count-up metrics.

## 🚀 Key Features

- **Old vs New Regime Engine**: Exact, verifiable ₹ delta between both regimes for the FY 25-26 budget.
- **Explainable Math (RAG)**: Ask "why?" and get direct legal citations (e.g., Section 10(13A) for HRA calculations) powered by semantic search (OpenAI Embeddings + TF-IDF fallback).
- **Strict Input Validation**: Caps on limits (e.g., ₹1.5L for 80C) via Pydantic to prevent absurd input scenarios.
- **Premium Architecture**: Built like a modern fintech scale-up (clean separation of concerns, dependency injection, and comprehensive test coverage).

## 🛠 Tech Stack

### Core Engine (Backend)
- **FastAPI / Pydantic** — High-performance API with strict schema validation
- **Pytest** — Comprehensive suite (45 active test cases ensuring absolute financial accuracy)
- **Vector Search** — Dual-mode strategy utilizing OpenAI Embeddings / pure-Python TF-IDF

### Web Dashboard (Frontend)
- **Next.js 15 / React 19** — App Router-based ultra-fast web tier
- **Tailwind CSS** — Completely bespoke design system (no generic UI libraries)
- **Framer Motion** — Fluid spring-physics transitions and dynamic charting

***

## 💻 Quick Start

### 1. Spin up the Core Engine
```bash
# Clone the repository
git clone https://github.com/ketarora/PehlaPayCheck.git
cd PehlaPayCheck

# Install dependencies
pip install -r requirements.txt

# Run the API
uvicorn app.main:app --reload
```
The API is now active at `http://127.0.0.1:8000`.

### 2. Launch the Dashboard
```bash
cd frontend
npm install
npm run dev
```
Visit `http://localhost:3000` to interact with the dashboard.
