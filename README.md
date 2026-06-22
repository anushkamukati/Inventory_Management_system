# Inventory & Order Management System

Full-stack web application for managing products, customers, orders, and inventory. Features real-time stock tracking, inventory validation, automatic stock updates, order management, and Docker-based deployment with seamless frontend-backend integration.

**Author:** Anushka Mukati  
**Stack:** Python FastAPI · React 18 (Vite) · PostgreSQL 15 · Docker Compose

---

## Quick Start (Docker)

```bash
# 1. Copy environment file
cp .env.example .env        # Windows: copy .env.example .env

# 2. Start all services
docker compose up --build
```

| Service    | URL                       |
|------------|---------------------------|
| Frontend   | http://localhost:3000     |
| Backend    | http://localhost:8000     |
| API Docs   | http://localhost:8000/docs |
| PostgreSQL | localhost:5432            |

> In Docker, nginx proxies all `/api` requests to the backend automatically.

---

## Run in VS Code

1. **File → Open Folder** → select this project
2. Open terminal: **Ctrl + `**
3. Run:

```powershell
docker compose up --build
```

**Recommended extensions:** Docker, Python

### Local development (without Docker)

Use **Python 3.11–3.13** for the backend. Python 3.14 is not fully supported by all dependencies on Windows.

**Terminal 1 — database only:**
```powershell
docker compose up db -d
```

**Terminal 2 — backend:**
```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL="postgresql://user:password@localhost:5432/inventory_db"
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 — frontend:**
```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

---

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, CORS, dashboard
│   │   ├── database.py      # SQLAlchemy engine & session
│   │   ├── models.py        # Product, Customer, Order, OrderItem
│   │   ├── schemas.py       # Pydantic schemas
│   │   └── routers/         # products, customers, orders
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/           # Dashboard, Products, Customers, Orders, etc.
│   │   ├── components/      # Navbar, forms
│   │   └── api/client.js    # Axios API client
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## API Endpoints

| Method | Endpoint               | Description                              |
|--------|------------------------|------------------------------------------|
| GET    | `/api/dashboard`       | Stats + low-stock products (≤ 5 units)   |
| POST   | `/api/products/`       | Create product (409 on duplicate SKU)    |
| GET    | `/api/products/`       | List all products                        |
| GET    | `/api/products/{id}`   | Get product by ID (404 if missing)       |
| PUT    | `/api/products/{id}`   | Update product (409 on duplicate SKU)    |
| DELETE | `/api/products/{id}`   | Delete product                           |
| POST   | `/api/customers/`      | Create customer (409 on duplicate email) |
| GET    | `/api/customers/`      | List all customers                       |
| GET    | `/api/customers/{id}`  | Get customer by ID (404 if missing)      |
| DELETE | `/api/customers/{id}`  | Delete customer                          |
| POST   | `/api/orders/`         | Create order (deducts stock)             |
| GET    | `/api/orders/`         | List all orders with customer + count    |
| GET    | `/api/orders/{id}`     | Full order detail with line items        |
| DELETE | `/api/orders/{id}`     | Cancel order AND restore stock           |

---

## Business Rules

1. **Unique SKU** — duplicate SKUs return `409 Conflict`
2. **Unique email** — duplicate customer emails return `409 Conflict`
3. **Stock validation** — orders fail with `400` if stock is insufficient
4. **Atomic stock deduction** — stock is deducted inside a DB transaction
5. **Price snapshot** — `unit_price` is captured at order time
6. **Auto-calculated total** — `total_amount = Σ(unit_price × quantity)`
7. **Stock restoration** — cancelling an order restores stock for every item
8. **Low stock threshold** — dashboard flags products with `quantity_in_stock ≤ 5`

---

## Push to GitHub

1. Create a free account at [github.com](https://github.com)
2. Create a new repository (do not add README or .gitignore)
3. Run from the project folder:

```powershell
git init
git add .
git commit -m "Initial commit: Inventory Management System"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/inventory-management-system.git
git push -u origin main
```

> Never commit `.env` — it contains passwords. Only `.env.example` is tracked.

---

## Deployment

### Backend → Render

1. Push repo to GitHub
2. Create a **Web Service** on Render:
   - **Root directory:** `backend`
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Add a **PostgreSQL** database on Render
4. Set environment variables:
   - `DATABASE_URL` — Render Postgres connection string
   - `ALLOWED_ORIGINS` — your frontend URL

### Frontend → Vercel

1. Import the repo on Vercel
2. Set **Root directory:** `frontend`, **Build:** `npm run build`, **Output:** `dist`
3. Set `VITE_API_URL` to your Render backend URL

### Docker Hub

```bash
docker build -t anushkamukati/inventory-backend ./backend
docker push anushkamukati/inventory-backend

docker build -t anushkamukati/inventory-frontend ./frontend
docker push anushkamukati/inventory-frontend
```

---

## Environment Variables

| Variable            | Service  | Description                                 |
|---------------------|----------|---------------------------------------------|
| `DATABASE_URL`      | backend  | PostgreSQL connection string                |
| `POSTGRES_USER`     | db       | PostgreSQL username                         |
| `POSTGRES_PASSWORD` | db       | PostgreSQL password                         |
| `POSTGRES_DB`       | db       | PostgreSQL database name                    |
| `ALLOWED_ORIGINS`   | backend  | Comma-separated CORS origins (default: `*`) |
| `VITE_API_URL`      | frontend | Backend URL (baked at build time)         |
