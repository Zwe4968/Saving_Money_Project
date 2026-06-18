IMPLEMENTATION PLAN - PERSONAL FINANCE WEB APPLICATION (PYTHON BACKEND)

We will create a modern, responsive personal finance web application called "FinVue".
The design will be inspired by the dark mode wallet screenshots, featuring a deep dark blue/violet aesthetic, vibrant glassmorphic gradients, clean typography, responsive charts, and floating hexagon elements.

--------------------------------------------------------------------------------
1. TECHNOLOGY STACK
--------------------------------------------------------------------------------
- Frontend: Vue 3 (Vite, Vue Router, reactive state store)
- Styling: Bootstrap 5 + Font Awesome (Icons) + Vanilla Custom CSS for glassmorphic elements
- Backend: Python 3.8+ REST API (FastAPI, Uvicorn, custom JWT token validation)
- Database: MySQL 8 / MariaDB (via mysql-connector-python with prepared statements)
- Charts: Chart.js

--------------------------------------------------------------------------------
2. DATABASE DESIGN (MySQL)
--------------------------------------------------------------------------------
Table: users
  - id: INT AUTO_INCREMENT PRIMARY KEY
  - username: VARCHAR(50) UNIQUE
  - email: VARCHAR(100) UNIQUE
  - password_hash: VARCHAR(255)
  - created_at: TIMESTAMP

Table: capital
  - id: INT AUTO_INCREMENT PRIMARY KEY
  - user_id: INT (FOREIGN KEY)
  - amount: DECIMAL(15,2)
  - updated_at: TIMESTAMP

Table: accounts
  - id: INT AUTO_INCREMENT PRIMARY KEY
  - user_id: INT (FOREIGN KEY)
  - name: VARCHAR(50) (e.g., K Plus Bank, SCB Bank, Bangkok Bank, Cash, Custom)
  - balance: DECIMAL(15,2)
  - type: VARCHAR(20)
  - created_at: TIMESTAMP

Table: liabilities
  - id: INT AUTO_INCREMENT PRIMARY KEY
  - user_id: INT (FOREIGN KEY)
  - name: VARCHAR(100) (e.g., Installment, Debt, Custom)
  - amount: DECIMAL(15,2)
  - due_date: DATE
  - notes: TEXT
  - created_at: TIMESTAMP

Table: categories
  - id: INT AUTO_INCREMENT PRIMARY KEY
  - name: VARCHAR(50)
  - type: ENUM('income', 'expense')
  - icon: VARCHAR(50)
  - color: VARCHAR(20)

Table: transactions
  - id: INT AUTO_INCREMENT PRIMARY KEY
  - user_id: INT (FOREIGN KEY)
  - date: DATE
  - type: ENUM('income', 'expense', 'transfer')
  - category_id: INT (FOREIGN KEY, nullable)
  - amount: DECIMAL(15,2)
  - account_id: INT (FOREIGN KEY, nullable - source account)
  - to_account_id: INT (FOREIGN KEY, nullable - destination account for transfers)
  - description: TEXT
  - created_at: TIMESTAMP

--------------------------------------------------------------------------------
3. BACKEND API ENDPOINTS (Python/FastAPI)
--------------------------------------------------------------------------------
All endpoints return JSON responses.
Authentication: Stateless token-based (passed in the Authorization header: Bearer <token>)

- POST /api/auth/register - Creates a new user account
- POST /api/auth/login    - Validates password, returns a signed JWT token
- GET  /api/auth/user     - Validates token, returns user details
- GET  /api/dashboard     - Returns dashboard metrics, summary cards, and chart data
- POST /api/capital       - Gets or updates user capital money
- CRUD /api/accounts      - Create, Read, Update, Delete accounts
- CRUD /api/liabilities   - Create, Read, Update, Delete liabilities
- CRUD /api/transactions  - Create, Read, Update, Delete transactions
- GET  /api/categories    - Fetch standard income/expense categories
- GET  /api/reports       - Returns reports with custom month/year filters

--------------------------------------------------------------------------------
4. FRONTEND VIEWS & UI DESIGN (Vue 3)
--------------------------------------------------------------------------------
Theme: Deep Purple/Violet Glassmorphism (#0f0c1b / #161329) with glowing cards and gradients.

Views:
- Login/Register: Clean glassmorphic cards to sign in or sign up.
- Dashboard:
  - Metrics Cards: Capital, Remaining, Usage, Debt, Net Worth
  - Main Asset Donut Chart (Total Balance in middle with colored ring)
  - Recent Transactions List (Deposit, Purchase, Withdraw percentages)
- Accounts Manager: List, Add, Edit, Delete bank accounts and cash balances.
- Liabilities Manager: List, Add, Edit, Delete installments and debts.
- Transactions Manager: Form to record Income, Expense, or Transfers. List of past transactions.
- Reports View: Bar and Line charts (Cash Flow, Net Worth Trend, Expenses by Category) with month/year filters.

--------------------------------------------------------------------------------
5. PROPOSED DIRECTORY STRUCTURE
--------------------------------------------------------------------------------
c:\Users\Zwe Pyae Aung\Desktop\Project_1
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── security.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── accounts.py
│   │   ├── liabilities.py
│   │   ├── transactions.py
│   │   ├── dashboard.py
│   │   └── reports.py
│   ├── schema.sql
│   ├── requirements.txt
│   └── .env
└── frontend/
    ├── public/
    │   └── index.html
    ├── src/
    │   ├── assets/
    │   │   └── style.css
    │   ├── components/
    │   │   ├── Sidebar.vue
    │   │   └── MobileNav.vue
    │   ├── views/
    │   │   ├── Dashboard.vue
    │   │   ├── Accounts.vue
    │   │   ├── Liabilities.vue
    │   │   ├── Transactions.vue
    │   │   ├── Reports.vue
    │   │   ├── Login.vue
    │   │   └── Register.vue
    │   ├── App.vue
    │   ├── main.js
    │   ├── router.js
    │   └── store.js
    ├── package.json
    └── vite.config.js
