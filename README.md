# Twiggy Genie
### AI-Powered Food Ordering Assistant

Twiggy Genie is an AI-powered food ordering assistant that allows users to discover restaurants, explore menus, manage dietary preferences, and place orders through natural language conversations.

Built using **Google Gemini 2.5 Flash, Model Context Protocol (MCP), FastAPI, and React**.

##  Key Features

- **AI Food Assistant:** Conversational food discovery and ordering using Google Gemini.
- **Restaurant Discovery:** Search restaurants by city and explore menus.
- **Personalized Preferences:** Dietary preferences, allergens, budget, and location.
- **Allergen Safety:** Allergen-aware filtering and cart validation.
- **Smart Cart:** Add, remove, and update dish quantities.
- **Order Management:** Preview, confirm, place, track, and cancel orders.
- **MCP Integration:** AI agent interacts with backend functionality through MCP tools.
- **Authentication:** User registration and login.
- **Order Simulation:** Demonstrates the complete order lifecycle.

##  Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| AI Model | Google Gemini 2.5 Flash |
| Agent Integration | Model Context Protocol |
| Database | SQLAlchemy |
| Testing | Pytest |
| Dataset | CSV |

##  Project Structure

```text
twiggy-genie/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── data/
│   ├── restaurants.csv
│   ├── dishes.csv
│   └── seed_data.py
├── evals/
│   ├── intents.json
│   └── run_evals.py
├── frontend/
│   └── src/
├── mcp-server/
│   └── app/
│       ├── tools/
│       ├── agent_api.py
│       └── server.py
├── ARCHITECTURE.md
└── README.md
```

##  Prerequisites

- Python 3.9+
- Node.js and npm
- Google Gemini API key

##  Installation and Setup

### 1. Configure Environment Variables

Create `.env` files using the provided `.env.example` templates.

Backend:

env
GEMINI_API_KEY=your_gemini_api_key

MCP Server:

env
BACKEND_API_URL=http://127.0.0.1:8000
MCP_SERVER_URL=http://127.0.0.1:8001/mcp
GEMINI_API_KEY=your_gemini_api_key


Never upload API keys or `.env` files to GitHub.

### 2. Start Backend

powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000


API documentation: http://127.0.0.1:8000/docs

### 3. Start MCP Server

powershell
cd mcp-server
.\venv\Scripts\Activate.ps1
python -m app.server


### 4. Start AI Agent API

From the project root:

powershell
.\mcp-server\venv\Scripts\Activate.ps1
uvicorn app.agent_api:app --app-dir .\mcp-server --host 0.0.0.0 --port 8002


### 5. Start Frontend

powershell
cd frontend
npm install
npm run dev

Frontend: http://localhost:5173

## 🔧 Available MCP Tools

| Tool | Purpose |
|---|---|
| `search_restaurants` | Discover restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to cart |
| `view_cart` | View cart contents |
| `clear_cart` | Clear cart |
| `preview_order` | Preview order details |
| `place_order` | Place an order |
| `track_order` | Track an order |
| `cancel_order` | Cancel an order |

##  Testing

Run backend tests:

powershell
cd backend
pytest -v


Build frontend:

powershell
cd frontend
npm run build


##  Order Lifecycle

`PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED`

Order cancellation is also supported where permitted.

##  Safety and Validation

- Authentication for user-specific operations.
- Dietary and allergen-aware menu filtering.
- Cart-level allergen validation.
- Rejection of dishes with unavailable allergen information.
- Additional confirmation for high-value orders.
- Backend validation of cart and order operations.

## Project Objective

Twiggy Genie demonstrates how conversational AI and Model Context Protocol can work together to build an intelligent, tool-enabled food ordering application.

**Developed for the AccioJob AI Open Round 2 Challenge.**