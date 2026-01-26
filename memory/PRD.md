# E1 Enterprise ERP - Product Requirements Document

## Original Problem Statement
Build a production-ready, enterprise-grade ERP system with Clean Architecture, DDD, and SOLID principles. Core modules: Core/System (Companies, Branches, Users, Roles, Audit), Accounting (Chart of Accounts, Journals, Ledger, Financial Statements), Sales (Customers, Sales Orders, Invoices, Payments). Features include multi-tenancy, RBAC, JWT authentication, audit logs, soft delete, and AI-powered analytics.

## User Choices
- **Technology**: FastAPI + MongoDB (adapted from Django + PostgreSQL for Emergent environment)
- **Priority Modules**: Core + Accounting + Sales
- **Authentication**: JWT-based with RBAC
- **Multi-tenancy**: Both database-level and row-level isolation
- **Frontend**: Comprehensive dashboard with charts/analytics
- **AI Integration**: OpenAI GPT-5.2 via Emergent LLM key

## User Personas
1. **Business Owner**: Full dashboard access, financial reports, AI insights
2. **Accountant**: Chart of accounts, journal entries, financial statements
3. **Sales Manager**: Customers, sales orders, invoices, payments
4. **Admin**: User management, roles, audit logs

## Core Requirements (Static)
- Multi-tenant architecture with company isolation
- JWT authentication with role-based access control
- Full double-entry accounting system
- Sales lifecycle management (order → invoice → payment)
- Audit trail for all operations
- Soft delete with recovery capability
- AI-powered business insights

## What's Been Implemented (January 26, 2026)

### Backend (FastAPI + MongoDB)
- **Authentication**: JWT-based auth with registration, login, password change
- **Core Module**: Companies, Branches, Users, Roles with RBAC
- **Accounting Module**: 
  - Chart of Accounts (16 default accounts created on registration)
  - Journal Entries with double-entry validation
  - Journal posting with account balance updates
  - Financial Reports (Balance Sheet, Income Statement, AR Aging)
- **Sales Module**:
  - Customer CRUD with credit limits and payment terms
  - Sales Orders with line items, taxes, discounts
  - Invoices with status management (draft → sent → paid)
  - Payment recording with invoice linking
- **AI Integration**: GPT-5.2 via Emergent LLM key for business insights
- **Audit Logs**: All CRUD operations tracked

### Frontend (React + Tailwind + Shadcn)
- Professional Swiss/High-Contrast design theme
- Responsive sidebar navigation with collapsible sections
- Dashboard with KPIs, charts (Recharts), financial summary
- Full CRUD interfaces for all entities
- Form validation and error handling
- Toast notifications for all actions
- AI Insights page with query interface

## Architecture
```
/app/
├── backend/
│   └── server.py          # FastAPI app with all routers
├── frontend/
│   ├── src/
│   │   ├── App.js         # Main routing
│   │   ├── components/    # Layout, UI components
│   │   ├── pages/         # All page components
│   │   ├── lib/           # API client
│   │   └── store/         # Zustand state management
```

## API Endpoints
- `/api/auth/*` - Authentication
- `/api/companies/*` - Company management
- `/api/branches/*` - Branch management
- `/api/users/*` - User management
- `/api/roles/*` - Role management
- `/api/accounts/*` - Chart of Accounts
- `/api/journals/*` - Journal Entries
- `/api/customers/*` - Customer management
- `/api/sales-orders/*` - Sales Orders
- `/api/invoices/*` - Invoices
- `/api/payments/*` - Payments
- `/api/dashboard/*` - Dashboard data
- `/api/ai/*` - AI insights
- `/api/reports/*` - Financial reports
- `/api/audit/*` - Audit logs

## Prioritized Backlog

### P0 (Critical)
- ✅ Authentication & Authorization
- ✅ Core CRUD operations
- ✅ Double-entry accounting
- ✅ Sales workflow

### P1 (High)
- [ ] Purchase module (Vendors, POs, Bills)
- [ ] Inventory module (Products, Stock, Warehouses)
- [ ] Advanced permissions per module

### P2 (Medium)
- [ ] HR & Payroll module
- [ ] Email notifications
- [ ] Document attachments
- [ ] Report exports (PDF/Excel)

### P3 (Low)
- [ ] Multi-currency support
- [ ] API documentation (Swagger)
- [ ] Mobile-responsive improvements
- [ ] Dashboard customization

## Test Credentials
- Email: admin@erpcompany.com
- Password: admin123
