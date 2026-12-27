# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie follows a modular architecture combining React, FastAPI, Google Gemini, and Model Context Protocol (MCP).

The application consists of four services:

1. React frontend
2. FastAPI backend
3. MCP server
4. Gemini Agent API

## 2. Architecture Diagram

```mermaid
flowchart TD
    U[User] --> F[React Frontend]
    F --> A[Gemini Agent API]
    A --> G[Google Gemini 2.5 Flash]
    A --> M[MCP Server]
    M --> T[MCP Tools]
    T --> B[FastAPI Backend]
    B --> DB[(Database)]
    B --> D[Restaurant and Dish Datasets]
```

## 3. Component Responsibilities

### Frontend
**Technology:** React, TypeScript, Vite

- User registration and login.
- Restaurant and menu discovery.
- Dietary preference management.
- Conversational AI interface.
- Cart and quantity management.
- Order placement and tracking.

### Backend API
**Technology:** Python, FastAPI, SQLAlchemy

- Authentication and user management.
- Restaurant and dish search.
- Menu filtering.
- Cart management and pricing.
- Allergen and dietary validation.
- Order placement, tracking, and cancellation.
- Evaluation endpoints.

### MCP Server
**Technology:** Python, Model Context Protocol

Exposes backend capabilities as tools that can be discovered and executed by the AI agent.

Available tools include restaurant search, menu retrieval, cart operations, order placement, tracking, and cancellation.

### Gemini Agent API
**Technology:** FastAPI, Google Gemini 2.5 Flash, MCP Client

- Receives natural-language user requests.
- Maintains conversation context.
- Uses Gemini to interpret requests.
- Discovers available MCP tools.
- Executes selected tools.
- Processes tool results and generates responses.

## 4. Request and Execution Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as Agent API
    participant G as Gemini
    participant M as MCP Server
    participant B as Backend

    U->>F: Send request
    F->>A: Submit message
    A->>G: Interpret request
    G-->>A: Select tool
    A->>M: Execute MCP tool
    M->>B: Call backend API
    B-->>M: Return result
    M-->>A: Tool response
    A->>G: Process tool result
    G-->>A: Generate response
    A-->>F: Return response
    F-->>U: Display response
```

## 5. Data Architecture

The application uses restaurant and dish datasets.

**Restaurant data includes:**
- Restaurant ID and name.
- City and cuisine.
- Location coordinates.
- Rating and opening hours.
- Price category.

**Dish data includes:**
- Dish ID and restaurant ID.
- Name and dietary type.
- Jain compatibility.
- Spice level and allergens.
- Price and preparation time.
- Rating.

## 6. Safety and Validation

- Authentication for protected operations.
- Dietary preference and allergen filtering.
- Cart-level allergen validation.
- Blocking dishes with unavailable allergen information.
- Additional confirmation for high-value orders.
- Backend-side validation of order operations.

## 7. Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PLACED
    PLACED --> ACCEPTED
    ACCEPTED --> PREPARING
    PREPARING --> OUT_FOR_DELIVERY
    OUT_FOR_DELIVERY --> DELIVERED
    PLACED --> CANCELLED
    ACCEPTED --> CANCELLED
```

## 8. Service Configuration

| Service | Port | Responsibility |
|---|---:|---|
| Frontend | 5173 | User interface |
| Backend | 8000 | Business logic and APIs |
| MCP Server | 8001 | Tool execution |
| Agent API | 8002 | AI orchestration |

## 9. Design Principles

- Modular service architecture.
- Separation of frontend and backend responsibilities.
- Reusable MCP tools.
- Gemini-powered conversational interaction.
- Backend-enforced validation and safety.
- Independent testing of application components.