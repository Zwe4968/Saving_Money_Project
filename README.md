# FinVue - Modern Personal Finance Tracker

FinVue is a modern, responsive personal finance web application built using **Vue 3 (Vite)** on the frontend, **Python 8 (FastAPI)** on the backend, and **MySQL/SQLite** for storage. It is designed to replace complex Excel sheets with a glassmorphic dashboard inspired by premium wallet layouts.

---

## Folder Structure

```
Project_1/
├── backend/
│   ├── main.py              # Application Entry point & API routers registration
│   ├── config.py            # Environment configurations loader
│   ├── database.py          # Database adapters & connection helpers
│   ├── security.py          # Hashing (bcrypt) & token (JWT) verification
│   ├── schema.sql           # MySQL database schema & category seeds
│   ├── requirements.txt     # Python dependencies
│   ├── .env                 # Environment variables (DB & JWT key)
│   └── routes/
│       ├── auth.py          # Register, Login, and User profile routes
│       ├── accounts.py      # Bank/Cash accounts CRUD
│       ├── liabilities.py   # Debts & installments CRUD
│       ├── transactions.py  # Income, Expenses, and Transfers logs
│       ├── dashboard.py     # Aggregated home KPIs
│       └── reports.py       # Cash Flow and Net Worth historical trends
└── frontend/
    ├── index.html           # SPA root HTML template
    ├── vite.config.js       # Vite configuration
    ├── package.json         # NPM package dependencies
    └── src/
        ├── main.js          # Vue app bootstrapping entry
        ├── App.vue          # Master Layout switcher
        ├── router.js        # Vue Router with navigation guards
        ├── store.js         # Reactive store & auto-authenticated API client
        ├── assets/
        │   └── style.css    # Premium Glassmorphic design styles
        ├── components/
        │   ├── Sidebar.vue  # Desktop sidebar navigation
        │   └── MobileNav.vue# Mobile bottom bar with floating hexagon FAB
        └── views/
            ├── Login.vue
            ├── Register.vue
            ├── Dashboard.vue
            ├── Accounts.vue
            ├── Liabilities.vue
            ├── Transactions.vue
            └── Reports.vue
```

---

## Installation & Setup

### 1. Database Configuration
By default, the application is configured to use **SQLite** inside the `backend/` folder (saves as `finvue.db` automatically) for zero-configuration, instant local testing. No server setup is required.

To connect to a **MySQL** server instead:
1. Open your MySQL client (e.g. phpMyAdmin, Laragon, or command line).
2. Create a database named `finvue_db`.
3. Open `backend/.env` and update the settings:
   ```env
   DATABASE_TYPE=mysql
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=finvue_db
   ```
4. The backend will automatically execute the tables creation and seed default categories inside `schema.sql` on startup!

---

### 2. Backend Setup (Python FastAPI)

1. Open a terminal and navigate to the `backend/` folder:
   ```bash
   cd backend
   ```
2. Create a Python virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```
   * The API server will start on `http://127.0.0.1:8000`.
   * You can access the interactive API Swagger docs at `http://127.0.0.1:8000/docs`.

---

### 3. Frontend Setup (Vue 3 Vite)

1. Open a new terminal and navigate to the `frontend/` folder:
   ```bash
   cd frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   * The frontend client will run on `http://localhost:5173`.
   * Open the URL in your browser, register a new account, and click **"Load Sample Data"** on the dashboard to populate your visual charts instantly!

---

## API Endpoints Documentation

All requests and responses use the `application/json` format. Headers should include `Authorization: Bearer <token>` for endpoints requiring authentication.

### Authentication Router (`/api/auth`)
* `POST /api/auth/register` - Creates a new user profile and triggers starting capital.
* `POST /api/auth/login` - Authenticates user and returns JWT token.
* `GET /api/auth/user` - Fetches authenticated user info.

### Dashboard Router (`/api/dashboard`)
* `GET /api/dashboard` - Fetches total capital, remaining accounts, usage, outstanding debt, net worth, and lists of recent activities.

### Capital Router (`/api/capital`)
* `GET /api/capital` - Fetches user's starting capital.
* `POST /api/capital` - Sets or updates user's starting capital.

### Accounts Router (`/api/accounts`)
* `GET /api/accounts` - Lists all user accounts.
* `POST /api/accounts` - Creates a new account.
* `PUT /api/accounts/{id}` - Updates account balance, name, or type.
* `DELETE /api/accounts/{id}` - Deletes an account (cascades transactions).

### Liabilities Router (`/api/liabilities`)
* `GET /api/liabilities` - Lists liabilities sorted by due date.
* `POST /api/liabilities` - Creates a new debt/installment.
* `PUT /api/liabilities/{id}` - Updates a liability record.
* `DELETE /api/liabilities/{id}` - Deletes/pays off a liability.

### Transactions Router (`/api/transactions`)
* `GET /api/transactions` - Fetches transactions list (joined with category labels/colors).
* `GET /api/transactions/categories` - Returns available categories for income & expense.
* `POST /api/transactions` - Logs a new transaction and adjusts account balance.
* `PUT /api/transactions/{id}` - Modifies transaction and updates account balance.
* `DELETE /api/transactions/{id}` - Deletes transaction and reverts account balance.

### Reports Router (`/api/reports`)
* `GET /api/reports` - Fetches category breakdowns, monthly income vs expense stats, 6-month cash flow datasets, and 6-month historical Net Worth trends. Accepts `month` and `year` query filters.
