# Frontend — AI Video Pipeline Dashboard

React 18 + TypeScript + Tailwind CSS SPA for managing AI video pipelines, viewing logs, and monitoring analytics.

## Prerequisites

- Node.js 20+
- npm 9+

## Environment Variables

| Variable | Description | Default | Required |
|---|---|---|---|
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:8000/api` | Yes |

## Local Development Setup

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Start development server
npm run dev
# → http://localhost:5173
```

## Docker Build & Run

```bash
# Build image
docker build -t ai-pipeline-frontend .

# Run production container
docker run -p 80:80 -e VITE_API_BASE_URL=http://localhost:8000/api ai-pipeline-frontend

# Or use Docker Compose from root
docker compose up frontend
```

## Project Structure

```
src/
├── api/          # Typed Axios API clients
├── components/
│   ├── common/   # Button, Modal, Badge, StatCard, Loader
│   ├── pipelines/ # PipelineList, PipelineForm
│   ├── logs/     # LogTable, LogFilters
│   └── analytics/ # Charts
├── hooks/        # React Query hooks for data fetching
├── pages/        # DashboardPage, PipelinesPage, LogsPage, AnalyticsPage
├── types/        # TypeScript interfaces
└── utils/        # Formatters, constants
```

## Pages

| Route | Description |
|---|---|
| `/` | Dashboard overview with summary stats |
| `/pipelines` | Pipeline CRUD — create, edit, delete, toggle, run |
| `/logs` | Filterable, paginated pipeline execution logs |
| `/analytics` | Charts and metrics for the last 7/30/90 days |

## Testing

```bash
# Type checking
npm run type-check

# Linting
npm run lint

# Build validation
npm run build
```
