# 🍽️ PlateIQ: AI Meal Planner

> A personalized, AI-powered weekly meal planning web application built with React, FastAPI, and Google Gemini.

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)
![React](https://img.shields.io/badge/React-18.x-61DAFB?style=flat-square&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat-square&logo=fastapi)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=flat-square&logo=google)
![Supabase](https://img.shields.io/badge/Supabase-2.x-3ECF8E?style=flat-square&logo=supabase)

---

## 📌 Overview

PlateIQ is a full-stack web application that uses **Generative AI** to instantly generate personalized 7-day meal plans based on a user's biometrics, fitness goals, dietary preferences, allergens, and cuisine choices.

Instead of browsing static recipe databases or manually calculating macros, users simply fill in their profile — and PlateIQ's AI engine handles the rest, delivering a complete weekly plan with recipes, ingredients, prep instructions, and macronutrient breakdowns in under 20 seconds.

---

## ✨ Features

- 🤖 **AI-Generated Meal Plans** — Powered by Google Gemini 1.5 Flash with advanced prompt engineering
- 🧮 **TDEE Calculator** — Mifflin-St Jeor equation for scientifically accurate caloric targets
- 🥗 **Multi-Constraint Support** — Handles vegan, keto, gluten-free, allergen exclusions, and more — simultaneously
- 📅 **7-Day Weekly Schedule** — Breakfast, Lunch, Dinner, and optional Snack for each day
- 🍳 **Full Recipe Details** — Ingredients, preparation steps, and prep time per meal
- 📊 **Macronutrient Breakdown** — Calories, Protein, Carbs, and Fats per meal
- 🔐 **User Authentication** — Secure login and registration via Supabase Auth
- ⚡ **Redis Caching** — Identical requests served instantly without redundant API calls
- 📱 **Responsive UI** — Clean, minimal React interface with progressive disclosure

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript |
| Backend | Python, FastAPI |
| AI / LLM | Google Gemini 1.5 Flash |
| Database & Auth | Supabase (PostgreSQL) |
| Caching | Redis |
| Deployment | Docker, Google Cloud Run |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- A [Google Gemini API Key](https://ai.google.dev/)
- A [Supabase](https://supabase.com/) project
- Redis (local or cloud instance)

---

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/plateiq.git
cd plateiq
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
REDIS_URL=redis://localhost:6379
```

```bash
uvicorn app:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
```

Edit `.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

```bash
npm run dev
```

App runs at `http://localhost:5173`

---

## 📁 Project Structure

```
plateiq/
│
├── backend/
│   ├── app.py            # FastAPI entry point
│   ├── llm_engine.py     # Gemini API & prompt assembly
│   ├── utils.py          # TDEE calculator & helpers
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ProfileForm.tsx
│   │   │   ├── MealPlanView.tsx
│   │   │   └── MacroCard.tsx
│   │   └── pages/
│   │       ├── Dashboard.tsx
│   │       ├── MealPlan.tsx
│   │       └── Login.tsx
│   └── package.json
│
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/meal-plan/generate` | Generate AI meal plan (cached) |
| `GET` | `/api/v1/meal-plan/history` | Fetch past meal plans |
| `GET/POST` | `/api/v1/profile/` | Get or update user health profile |
| `POST` | `/api/v1/food-log/` | Log food via natural language |
| `GET` | `/api/v1/food-log/{date}` | Get daily food log + totals |
| `POST` | `/api/v1/qa/` | Ask AI a nutrition question |
| `GET` | `/auth/me` | Validate JWT token |

---

## 🧠 How the AI Works

```
User Profile  →  TDEE Calculation  →  Prompt Assembly
                                            ↓
                               [ Persona Prompting        ]
                               [ Chain-of-Thought (CoT)   ]
                               [ JSON Schema Enforcement  ]
                               [ Allergen Safety Injection]
                                            ↓
                                    Gemini 1.5 Flash
                                            ↓
                               JSON Parsing & Validation
                                    ↓           ↓
                               Success      Retry (max 3x)
                                    ↓
                               React UI Render
```

---

## 👨‍💻 Authors

| Name | Roll No. |
|---|---|
| Muskan Gupta | 2200970130071 |
| Navneet Dhar | 2200970130073 |
| Pushkar Bharadwaj | 2200970130095 |

**Supervisor:** Ms. Pritam Rani, Assistant Professor, Dept. of IT  
**Institution:** Galgotias College of Engineering & Technology, Greater Noida  
**University:** Dr. A.P.J. Abdul Kalam Technical University, Lucknow

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

> *Built as a Major Project for B.Tech in Information Technology — December 2025*
