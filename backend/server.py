from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import jwt
import bcrypt
from enum import Enum
from decimal import Decimal

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'erp-secret-key-change-in-production')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Security
security = HTTPBearer()

# Create the main app
app = FastAPI(title="E1 Enterprise ERP", version="1.0.0")

# Create routers for each module
api_router = APIRouter(prefix="/api")
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])
company_router = APIRouter(prefix="/companies", tags=["Companies"])
branch_router = APIRouter(prefix="/branches", tags=["Branches"])
user_router = APIRouter(prefix="/users", tags=["Users"])
role_router = APIRouter(prefix="/roles", tags=["Roles"])
account_router = APIRouter(prefix="/accounts", tags=["Chart of Accounts"])
journal_router = APIRouter(prefix="/journals", tags=["Journal Entries"])
customer_router = APIRouter(prefix="/customers", tags=["Customers"])
sales_order_router = APIRouter(prefix="/sales-orders", tags=["Sales Orders"])
invoice_router = APIRouter(prefix="/invoices", tags=["Invoices"])
payment_router = APIRouter(prefix="/payments", tags=["Payments"])
dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
ai_router = APIRouter(prefix="/ai", tags=["AI Insights"])
audit_router = APIRouter(prefix="/audit", tags=["Audit Logs"])
fiscal_router = APIRouter(prefix="/fiscal-years", tags=["Fiscal Years"])
reports_router = APIRouter(prefix="/reports", tags=["Financial Reports"])

# ============== ENUMS ==============
class AccountType(str, Enum):
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    REVENUE = "revenue"
    EXPENSE = "expense"

class JournalEntryStatus(str, Enum):
    DRAFT = "draft"
    POSTED = "posted"
    REVERSED = "reversed"

class OrderStatus(str, Enum):
    DRAFT = "draft"
    CONFIRMED = "confirmed"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class InvoiceStatus(str, Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class PaymentMethod(str, Enum):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    CHECK = "check"
    CREDIT_CARD = "credit_card"

# ============== BASE MODELS ==============
class BaseEntity(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_deleted: bool = False
    deleted_at: Optional[datetime] = None

class AuditableEntity(BaseEntity):
    created_by: Optional[str] = None
    updated_by: Optional[str] = None

class TenantEntity(AuditableEntity):
    company_id: str

# ============== AUTH MODELS ==============
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    company_name: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

# ============== COMPANY MODELS ==============
class CompanyCreate(BaseModel):
    name: str
    code: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    tax_id: Optional[str] = None
    currency: str = "USD"
    fiscal_year_start: int = 1

class Company(AuditableEntity):
    name: str
    code: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    tax_id: Optional[str] = None
    currency: str = "USD"
    fiscal_year_start: int = 1
    is_active: bool = True

class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    tax_id: Optional[str] = None
    currency: Optional[str] = None
    fiscal_year_start: Optional[int] = None

# ============== BRANCH MODELS ==============
class BranchCreate(BaseModel):
    name: str
    code: str
    address: Optional[str] = None
    phone: Optional[str] = None
    manager_id: Optional[str] = None

class Branch(TenantEntity):
    name: str
    code: str
    address: Optional[str] = None
    phone: Optional[str] = None
    manager_id: Optional[str] = None
    is_active: bool = True

# ============== ROLE & PERMISSION MODELS ==============
class Permission(BaseModel):
    module: str
    actions: List[str]  # create, read, update, delete

class RoleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    permissions: List[Permission]

class Role(TenantEntity):
    name: str
    description: Optional[str] = None
    permissions: List[Permission]
    is_system: bool = False

# ============== USER MODELS ==============
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role_id: str
    branch_id: Optional[str] = None

class User(TenantEntity):
    email: EmailStr
    password_hash: str
    first_name: str
    last_name: str
    role_id: str
    branch_id: Optional[str] = None
    is_active: bool = True
    last_login: Optional[datetime] = None

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    email: EmailStr
    first_name: str
    last_name: str
    role_id: str
    role_name: Optional[str] = None
    branch_id: Optional[str] = None
    company_id: str
    company_name: Optional[str] = None
    is_active: bool
    created_at: datetime

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role_id: Optional[str] = None
    branch_id: Optional[str] = None
    is_active: Optional[bool] = None

# ============== FISCAL YEAR MODELS ==============
class FiscalYearCreate(BaseModel):
    name: str
    start_date: datetime
    end_date: datetime

class FiscalYear(TenantEntity):
    name: str
    start_date: datetime
    end_date: datetime
    is_closed: bool = False
    closed_at: Optional[datetime] = None

# ============== CHART OF ACCOUNTS MODELS ==============
class AccountCreate(BaseModel):
    code: str
    name: str
    account_type: AccountType
    parent_id: Optional[str] = None
    description: Optional[str] = None
    is_bank_account: bool = False
    bank_name: Optional[str] = None
    bank_account_number: Optional[str] = None

class Account(TenantEntity):
    code: str
    name: str
    account_type: AccountType
    parent_id: Optional[str] = None
    description: Optional[str] = None
    is_bank_account: bool = False
    bank_name: Optional[str] = None
    bank_account_number: Optional[str] = None
    balance: float = 0.0
    is_active: bool = True

class AccountUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

# ============== JOURNAL ENTRY MODELS ==============
class JournalLine(BaseModel):
    account_id: str
    account_code: Optional[str] = None
    account_name: Optional[str] = None
    description: Optional[str] = None
    debit: float = 0.0
    credit: float = 0.0

class JournalEntryCreate(BaseModel):
    date: datetime
    reference: Optional[str] = None
    description: str
    lines: List[JournalLine]

class JournalEntry(TenantEntity):
    entry_number: str
    date: datetime
    reference: Optional[str] = None
    description: str
    lines: List[JournalLine]
    total_debit: float = 0.0
    total_credit: float = 0.0
    status: JournalEntryStatus = JournalEntryStatus.DRAFT
    posted_at: Optional[datetime] = None
    fiscal_year_id: Optional[str] = None

# ============== CUSTOMER MODELS ==============
class CustomerCreate(BaseModel):
    code: str
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    tax_id: Optional[str] = None
    credit_limit: float = 0.0
    payment_terms: int = 30

class Customer(TenantEntity):
    code: str
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    tax_id: Optional[str] = None
    credit_limit: float = 0.0
    payment_terms: int = 30
    balance: float = 0.0
    is_active: bool = True

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    tax_id: Optional[str] = None
    credit_limit: Optional[float] = None
    payment_terms: Optional[int] = None
    is_active: Optional[bool] = None

# ============== SALES ORDER MODELS ==============
class OrderLine(BaseModel):
    product_name: str
    description: Optional[str] = None
    quantity: float
    unit_price: float
    discount_percent: float = 0.0
    tax_percent: float = 0.0
    line_total: float = 0.0

class SalesOrderCreate(BaseModel):
    customer_id: str
    order_date: datetime
    delivery_date: Optional[datetime] = None
    reference: Optional[str] = None
    notes: Optional[str] = None
    lines: List[OrderLine]

class SalesOrder(TenantEntity):
    order_number: str
    customer_id: str
    customer_name: Optional[str] = None
    order_date: datetime
    delivery_date: Optional[datetime] = None
    reference: Optional[str] = None
    notes: Optional[str] = None
    lines: List[OrderLine]
    subtotal: float = 0.0
    tax_total: float = 0.0
    discount_total: float = 0.0
    grand_total: float = 0.0
    status: OrderStatus = OrderStatus.DRAFT

class SalesOrderUpdate(BaseModel):
    delivery_date: Optional[datetime] = None
    reference: Optional[str] = None
    notes: Optional[str] = None
    lines: Optional[List[OrderLine]] = None
    status: Optional[OrderStatus] = None

# ============== INVOICE MODELS ==============
class InvoiceCreate(BaseModel):
    customer_id: str
    sales_order_id: Optional[str] = None
    invoice_date: datetime
    due_date: datetime
    reference: Optional[str] = None
    notes: Optional[str] = None
    lines: List[OrderLine]

class Invoice(TenantEntity):
    invoice_number: str
    customer_id: str
    customer_name: Optional[str] = None
    sales_order_id: Optional[str] = None
    invoice_date: datetime
    due_date: datetime
    reference: Optional[str] = None
    notes: Optional[str] = None
    lines: List[OrderLine]
    subtotal: float = 0.0
    tax_total: float = 0.0
    discount_total: float = 0.0
    grand_total: float = 0.0
    amount_paid: float = 0.0
    balance_due: float = 0.0
    status: InvoiceStatus = InvoiceStatus.DRAFT
    ar_account_id: Optional[str] = None
    revenue_account_id: Optional[str] = None

# ============== PAYMENT MODELS ==============
class PaymentCreate(BaseModel):
    customer_id: str
    invoice_id: Optional[str] = None
    payment_date: datetime
    amount: float
    payment_method: PaymentMethod
    reference: Optional[str] = None
    notes: Optional[str] = None
    bank_account_id: Optional[str] = None

class Payment(TenantEntity):
    payment_number: str
    customer_id: str
    customer_name: Optional[str] = None
    invoice_id: Optional[str] = None
    invoice_number: Optional[str] = None
    payment_date: datetime
    amount: float
    payment_method: PaymentMethod
    reference: Optional[str] = None
    notes: Optional[str] = None
    bank_account_id: Optional[str] = None
    is_reconciled: bool = False

# ============== AUDIT LOG MODELS ==============
class AuditLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    user_id: str
    user_email: str
    company_id: str
    action: str
    module: str
    entity_type: str
    entity_id: str
    changes: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None

# ============== HELPER FUNCTIONS ==============
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def create_token(user_id: str, email: str, company_id: str, role_id: str) -> str:
    payload = {
        "sub": user_id,
        "email": email,
        "company_id": company_id,
        "role_id": role_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_token(token: str) -> Dict[str, Any]:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    payload = decode_token(credentials.credentials)
    user = await db.users.find_one({"id": payload["sub"], "is_deleted": False}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return {**user, "company_id": payload["company_id"], "role_id": payload["role_id"]}

async def create_audit_log(user: Dict, action: str, module: str, entity_type: str, entity_id: str, changes: Dict = None):
    log = AuditLog(
        user_id=user["id"],
        user_email=user["email"],
        company_id=user["company_id"],
        action=action,
        module=module,
        entity_type=entity_type,
        entity_id=entity_id,
        changes=changes
    )
    doc = log.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.audit_logs.insert_one(doc)

async def generate_sequence(company_id: str, prefix: str) -> str:
    counter = await db.sequences.find_one_and_update(
        {"company_id": company_id, "prefix": prefix},
        {"$inc": {"value": 1}},
        upsert=True,
        return_document=True
    )
    return f"{prefix}-{counter['value']:06d}"

def serialize_doc(doc: Dict) -> Dict:
    for key, value in doc.items():
        if isinstance(value, datetime):
            doc[key] = value.isoformat()
    return doc

# ============== AUTH ROUTES ==============
@auth_router.post("/register", response_model=TokenResponse)
async def register(data: UserRegister):
    existing = await db.users.find_one({"email": data.email, "is_deleted": False})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create company
    company = Company(
        name=data.company_name or f"{data.first_name}'s Company",
        code=str(uuid.uuid4())[:8].upper(),
        created_by=None
    )
    company_doc = serialize_doc(company.model_dump())
    await db.companies.insert_one(company_doc)
    
    # Create default admin role
    admin_role = Role(
        company_id=company.id,
        name="Administrator",
        description="Full system access",
        permissions=[
            Permission(module="*", actions=["create", "read", "update", "delete"])
        ],
        is_system=True
    )
    role_doc = serialize_doc(admin_role.model_dump())
    await db.roles.insert_one(role_doc)
    
    # Create user
    user = User(
        company_id=company.id,
        email=data.email,
        password_hash=hash_password(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        role_id=admin_role.id
    )
    user_doc = serialize_doc(user.model_dump())
    await db.users.insert_one(user_doc)
    
    # Create default chart of accounts
    await create_default_chart_of_accounts(company.id, user.id)
    
    token = create_token(user.id, user.email, company.id, admin_role.id)
    return TokenResponse(
        access_token=token,
        user={
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "company_id": company.id,
            "company_name": company.name,
            "role_id": admin_role.id,
            "role_name": admin_role.name
        }
    )

@auth_router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin):
    user = await db.users.find_one({"email": data.email, "is_deleted": False}, {"_id": 0})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not user.get("is_active", True):
        raise HTTPException(status_code=401, detail="Account is disabled")
    
    company = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0})
    role = await db.roles.find_one({"id": user["role_id"]}, {"_id": 0})
    
    # Update last login
    await db.users.update_one({"id": user["id"]}, {"$set": {"last_login": datetime.now(timezone.utc).isoformat()}})
    
    token = create_token(user["id"], user["email"], user["company_id"], user["role_id"])
    return TokenResponse(
        access_token=token,
        user={
            "id": user["id"],
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "company_id": user["company_id"],
            "company_name": company["name"] if company else None,
            "role_id": user["role_id"],
            "role_name": role["name"] if role else None
        }
    )

@auth_router.get("/me", response_model=UserResponse)
async def get_me(current_user: Dict = Depends(get_current_user)):
    company = await db.companies.find_one({"id": current_user["company_id"]}, {"_id": 0})
    role = await db.roles.find_one({"id": current_user["role_id"]}, {"_id": 0})
    return UserResponse(
        **current_user,
        company_name=company["name"] if company else None,
        role_name=role["name"] if role else None
    )

@auth_router.post("/change-password")
async def change_password(data: PasswordChange, current_user: Dict = Depends(get_current_user)):
    user = await db.users.find_one({"id": current_user["id"]}, {"_id": 0})
    if not verify_password(data.current_password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    await db.users.update_one(
        {"id": current_user["id"]},
        {"$set": {"password_hash": hash_password(data.new_password), "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    return {"message": "Password changed successfully"}

# ============== COMPANY ROUTES ==============
@company_router.get("/current")
async def get_current_company(current_user: Dict = Depends(get_current_user)):
    company = await db.companies.find_one({"id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

@company_router.put("/current")
async def update_current_company(data: CompanyUpdate, current_user: Dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["updated_by"] = current_user["id"]
    
    await db.companies.update_one({"id": current_user["company_id"]}, {"$set": update_data})
    await create_audit_log(current_user, "update", "core", "company", current_user["company_id"], update_data)
    
    return await db.companies.find_one({"id": current_user["company_id"]}, {"_id": 0})

# ============== BRANCH ROUTES ==============
@branch_router.get("/", response_model=List[Branch])
async def list_branches(current_user: Dict = Depends(get_current_user)):
    branches = await db.branches.find({"company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0}).to_list(1000)
    return branches

@branch_router.post("/", response_model=Branch)
async def create_branch(data: BranchCreate, current_user: Dict = Depends(get_current_user)):
    existing = await db.branches.find_one({"company_id": current_user["company_id"], "code": data.code, "is_deleted": False})
    if existing:
        raise HTTPException(status_code=400, detail="Branch code already exists")
    
    branch = Branch(**data.model_dump(), company_id=current_user["company_id"], created_by=current_user["id"])
    branch_doc = serialize_doc(branch.model_dump())
    await db.branches.insert_one(branch_doc)
    await create_audit_log(current_user, "create", "core", "branch", branch.id)
    return branch

@branch_router.put("/{branch_id}")
async def update_branch(branch_id: str, data: BranchCreate, current_user: Dict = Depends(get_current_user)):
    update_data = data.model_dump()
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["updated_by"] = current_user["id"]
    
    result = await db.branches.update_one(
        {"id": branch_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    await create_audit_log(current_user, "update", "core", "branch", branch_id, update_data)
    return await db.branches.find_one({"id": branch_id}, {"_id": 0})

@branch_router.delete("/{branch_id}")
async def delete_branch(branch_id: str, current_user: Dict = Depends(get_current_user)):
    result = await db.branches.update_one(
        {"id": branch_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": {"is_deleted": True, "deleted_at": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    await create_audit_log(current_user, "delete", "core", "branch", branch_id)
    return {"message": "Branch deleted successfully"}

# ============== ROLE ROUTES ==============
@role_router.get("/", response_model=List[Role])
async def list_roles(current_user: Dict = Depends(get_current_user)):
    roles = await db.roles.find({"company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0}).to_list(1000)
    return roles

@role_router.post("/", response_model=Role)
async def create_role(data: RoleCreate, current_user: Dict = Depends(get_current_user)):
    role = Role(**data.model_dump(), company_id=current_user["company_id"], created_by=current_user["id"])
    role_doc = serialize_doc(role.model_dump())
    await db.roles.insert_one(role_doc)
    await create_audit_log(current_user, "create", "core", "role", role.id)
    return role

@role_router.put("/{role_id}")
async def update_role(role_id: str, data: RoleCreate, current_user: Dict = Depends(get_current_user)):
    role = await db.roles.find_one({"id": role_id, "company_id": current_user["company_id"], "is_deleted": False})
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    if role.get("is_system"):
        raise HTTPException(status_code=400, detail="Cannot modify system role")
    
    update_data = data.model_dump()
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["updated_by"] = current_user["id"]
    
    await db.roles.update_one({"id": role_id}, {"$set": update_data})
    await create_audit_log(current_user, "update", "core", "role", role_id, update_data)
    return await db.roles.find_one({"id": role_id}, {"_id": 0})

# ============== USER ROUTES ==============
@user_router.get("/", response_model=List[UserResponse])
async def list_users(current_user: Dict = Depends(get_current_user)):
    users = await db.users.find(
        {"company_id": current_user["company_id"], "is_deleted": False},
        {"_id": 0, "password_hash": 0}
    ).to_list(1000)
    
    # Enrich with role names
    roles = {r["id"]: r["name"] for r in await db.roles.find({"company_id": current_user["company_id"]}, {"_id": 0}).to_list(1000)}
    for user in users:
        user["role_name"] = roles.get(user.get("role_id"))
    
    return users

@user_router.post("/", response_model=UserResponse)
async def create_user(data: UserCreate, current_user: Dict = Depends(get_current_user)):
    existing = await db.users.find_one({"email": data.email, "is_deleted": False})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(
        **{k: v for k, v in data.model_dump().items() if k != "password"},
        password_hash=hash_password(data.password),
        company_id=current_user["company_id"],
        created_by=current_user["id"]
    )
    user_doc = serialize_doc(user.model_dump())
    await db.users.insert_one(user_doc)
    await create_audit_log(current_user, "create", "core", "user", user.id)
    
    role = await db.roles.find_one({"id": user.role_id}, {"_id": 0})
    return UserResponse(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        role_id=user.role_id,
        role_name=role["name"] if role else None,
        branch_id=user.branch_id,
        company_id=user.company_id,
        is_active=user.is_active,
        created_at=user.created_at
    )

@user_router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, data: UserUpdate, current_user: Dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["updated_by"] = current_user["id"]
    
    result = await db.users.update_one(
        {"id": user_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    await create_audit_log(current_user, "update", "core", "user", user_id, update_data)
    user = await db.users.find_one({"id": user_id}, {"_id": 0, "password_hash": 0})
    role = await db.roles.find_one({"id": user.get("role_id")}, {"_id": 0})
    return UserResponse(**user, role_name=role["name"] if role else None)

@user_router.delete("/{user_id}")
async def delete_user(user_id: str, current_user: Dict = Depends(get_current_user)):
    if user_id == current_user["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    result = await db.users.update_one(
        {"id": user_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": {"is_deleted": True, "deleted_at": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    await create_audit_log(current_user, "delete", "core", "user", user_id)
    return {"message": "User deleted successfully"}

# ============== FISCAL YEAR ROUTES ==============
@fiscal_router.get("/", response_model=List[FiscalYear])
async def list_fiscal_years(current_user: Dict = Depends(get_current_user)):
    years = await db.fiscal_years.find({"company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0}).to_list(100)
    return years

@fiscal_router.post("/", response_model=FiscalYear)
async def create_fiscal_year(data: FiscalYearCreate, current_user: Dict = Depends(get_current_user)):
    fy = FiscalYear(**data.model_dump(), company_id=current_user["company_id"], created_by=current_user["id"])
    fy_doc = serialize_doc(fy.model_dump())
    await db.fiscal_years.insert_one(fy_doc)
    await create_audit_log(current_user, "create", "accounting", "fiscal_year", fy.id)
    return fy

# ============== CHART OF ACCOUNTS ROUTES ==============
async def create_default_chart_of_accounts(company_id: str, user_id: str):
    default_accounts = [
        {"code": "1000", "name": "Cash", "account_type": AccountType.ASSET},
        {"code": "1100", "name": "Accounts Receivable", "account_type": AccountType.ASSET},
        {"code": "1200", "name": "Inventory", "account_type": AccountType.ASSET},
        {"code": "1500", "name": "Fixed Assets", "account_type": AccountType.ASSET},
        {"code": "2000", "name": "Accounts Payable", "account_type": AccountType.LIABILITY},
        {"code": "2100", "name": "Accrued Expenses", "account_type": AccountType.LIABILITY},
        {"code": "2500", "name": "Long-term Debt", "account_type": AccountType.LIABILITY},
        {"code": "3000", "name": "Owner's Equity", "account_type": AccountType.EQUITY},
        {"code": "3100", "name": "Retained Earnings", "account_type": AccountType.EQUITY},
        {"code": "4000", "name": "Sales Revenue", "account_type": AccountType.REVENUE},
        {"code": "4100", "name": "Service Revenue", "account_type": AccountType.REVENUE},
        {"code": "5000", "name": "Cost of Goods Sold", "account_type": AccountType.EXPENSE},
        {"code": "6000", "name": "Salaries Expense", "account_type": AccountType.EXPENSE},
        {"code": "6100", "name": "Rent Expense", "account_type": AccountType.EXPENSE},
        {"code": "6200", "name": "Utilities Expense", "account_type": AccountType.EXPENSE},
        {"code": "6300", "name": "Depreciation Expense", "account_type": AccountType.EXPENSE},
    ]
    
    for acc_data in default_accounts:
        account = Account(**acc_data, company_id=company_id, created_by=user_id)
        acc_doc = serialize_doc(account.model_dump())
        await db.accounts.insert_one(acc_doc)

@account_router.get("/", response_model=List[Account])
async def list_accounts(
    account_type: Optional[AccountType] = None,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"], "is_deleted": False}
    if account_type:
        query["account_type"] = account_type
    accounts = await db.accounts.find(query, {"_id": 0}).sort("code", 1).to_list(1000)
    return accounts

@account_router.post("/", response_model=Account)
async def create_account(data: AccountCreate, current_user: Dict = Depends(get_current_user)):
    existing = await db.accounts.find_one({"company_id": current_user["company_id"], "code": data.code, "is_deleted": False})
    if existing:
        raise HTTPException(status_code=400, detail="Account code already exists")
    
    account = Account(**data.model_dump(), company_id=current_user["company_id"], created_by=current_user["id"])
    acc_doc = serialize_doc(account.model_dump())
    await db.accounts.insert_one(acc_doc)
    await create_audit_log(current_user, "create", "accounting", "account", account.id)
    return account

@account_router.get("/{account_id}", response_model=Account)
async def get_account(account_id: str, current_user: Dict = Depends(get_current_user)):
    account = await db.accounts.find_one({"id": account_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account

@account_router.put("/{account_id}")
async def update_account(account_id: str, data: AccountUpdate, current_user: Dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["updated_by"] = current_user["id"]
    
    result = await db.accounts.update_one(
        {"id": account_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Account not found")
    
    await create_audit_log(current_user, "update", "accounting", "account", account_id, update_data)
    return await db.accounts.find_one({"id": account_id}, {"_id": 0})

# ============== JOURNAL ENTRY ROUTES ==============
@journal_router.get("/", response_model=List[JournalEntry])
async def list_journal_entries(
    status: Optional[JournalEntryStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"], "is_deleted": False}
    if status:
        query["status"] = status
    if start_date:
        query["date"] = {"$gte": start_date.isoformat()}
    if end_date:
        query.setdefault("date", {})["$lte"] = end_date.isoformat()
    
    entries = await db.journal_entries.find(query, {"_id": 0}).sort("date", -1).to_list(1000)
    return entries

@journal_router.post("/", response_model=JournalEntry)
async def create_journal_entry(data: JournalEntryCreate, current_user: Dict = Depends(get_current_user)):
    # Validate balanced entry
    total_debit = sum(line.debit for line in data.lines)
    total_credit = sum(line.credit for line in data.lines)
    
    if abs(total_debit - total_credit) > 0.01:
        raise HTTPException(status_code=400, detail="Journal entry must be balanced (debits = credits)")
    
    # Enrich lines with account info
    enriched_lines = []
    for line in data.lines:
        account = await db.accounts.find_one({"id": line.account_id, "company_id": current_user["company_id"]}, {"_id": 0})
        if not account:
            raise HTTPException(status_code=400, detail=f"Account {line.account_id} not found")
        line_data = line.model_dump()
        line_data.update({
            "account_code": account["code"],
            "account_name": account["name"]
        })
        enriched_lines.append(JournalLine(**line_data))
    
    entry_number = await generate_sequence(current_user["company_id"], "JE")
    entry = JournalEntry(
        entry_number=entry_number,
        date=data.date,
        reference=data.reference,
        description=data.description,
        lines=enriched_lines,
        total_debit=total_debit,
        total_credit=total_credit,
        company_id=current_user["company_id"],
        created_by=current_user["id"]
    )
    
    entry_doc = serialize_doc(entry.model_dump())
    await db.journal_entries.insert_one(entry_doc)
    await create_audit_log(current_user, "create", "accounting", "journal_entry", entry.id)
    return entry

@journal_router.post("/{entry_id}/post")
async def post_journal_entry(entry_id: str, current_user: Dict = Depends(get_current_user)):
    entry = await db.journal_entries.find_one({"id": entry_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if entry["status"] != JournalEntryStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Only draft entries can be posted")
    
    # Update account balances
    for line in entry["lines"]:
        account = await db.accounts.find_one({"id": line["account_id"]}, {"_id": 0})
        if account:
            # Asset & Expense: Debit increases, Credit decreases
            # Liability, Equity, Revenue: Credit increases, Debit decreases
            if account["account_type"] in [AccountType.ASSET, AccountType.EXPENSE]:
                balance_change = line["debit"] - line["credit"]
            else:
                balance_change = line["credit"] - line["debit"]
            
            await db.accounts.update_one(
                {"id": line["account_id"]},
                {"$inc": {"balance": balance_change}}
            )
    
    await db.journal_entries.update_one(
        {"id": entry_id},
        {"$set": {"status": JournalEntryStatus.POSTED, "posted_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    await create_audit_log(current_user, "post", "accounting", "journal_entry", entry_id)
    return {"message": "Journal entry posted successfully"}

@journal_router.get("/{entry_id}", response_model=JournalEntry)
async def get_journal_entry(entry_id: str, current_user: Dict = Depends(get_current_user)):
    entry = await db.journal_entries.find_one({"id": entry_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return entry

# ============== CUSTOMER ROUTES ==============
@customer_router.get("/", response_model=List[Customer])
async def list_customers(
    search: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"], "is_deleted": False}
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"code": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
    customers = await db.customers.find(query, {"_id": 0}).sort("name", 1).to_list(1000)
    return customers

@customer_router.post("/", response_model=Customer)
async def create_customer(data: CustomerCreate, current_user: Dict = Depends(get_current_user)):
    existing = await db.customers.find_one({"company_id": current_user["company_id"], "code": data.code, "is_deleted": False})
    if existing:
        raise HTTPException(status_code=400, detail="Customer code already exists")
    
    customer = Customer(**data.model_dump(), company_id=current_user["company_id"], created_by=current_user["id"])
    cust_doc = serialize_doc(customer.model_dump())
    await db.customers.insert_one(cust_doc)
    await create_audit_log(current_user, "create", "sales", "customer", customer.id)
    return customer

@customer_router.get("/{customer_id}", response_model=Customer)
async def get_customer(customer_id: str, current_user: Dict = Depends(get_current_user)):
    customer = await db.customers.find_one({"id": customer_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@customer_router.put("/{customer_id}")
async def update_customer(customer_id: str, data: CustomerUpdate, current_user: Dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["updated_by"] = current_user["id"]
    
    result = await db.customers.update_one(
        {"id": customer_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    await create_audit_log(current_user, "update", "sales", "customer", customer_id, update_data)
    return await db.customers.find_one({"id": customer_id}, {"_id": 0})

@customer_router.delete("/{customer_id}")
async def delete_customer(customer_id: str, current_user: Dict = Depends(get_current_user)):
    result = await db.customers.update_one(
        {"id": customer_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": {"is_deleted": True, "deleted_at": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    await create_audit_log(current_user, "delete", "sales", "customer", customer_id)
    return {"message": "Customer deleted successfully"}

# ============== SALES ORDER ROUTES ==============
@sales_order_router.get("/", response_model=List[SalesOrder])
async def list_sales_orders(
    status: Optional[OrderStatus] = None,
    customer_id: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"], "is_deleted": False}
    if status:
        query["status"] = status
    if customer_id:
        query["customer_id"] = customer_id
    
    orders = await db.sales_orders.find(query, {"_id": 0}).sort("order_date", -1).to_list(1000)
    return orders

@sales_order_router.post("/", response_model=SalesOrder)
async def create_sales_order(data: SalesOrderCreate, current_user: Dict = Depends(get_current_user)):
    customer = await db.customers.find_one({"id": data.customer_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    # Calculate line totals
    subtotal = 0
    tax_total = 0
    discount_total = 0
    lines = []
    
    for line in data.lines:
        base_total = line.quantity * line.unit_price
        discount = base_total * (line.discount_percent / 100)
        taxable = base_total - discount
        tax = taxable * (line.tax_percent / 100)
        line_total = taxable + tax
        
        line_data = line.model_dump()
        line_data["line_total"] = line_total
        lines.append(OrderLine(**line_data))
        
        subtotal += base_total
        discount_total += discount
        tax_total += tax
    
    order_number = await generate_sequence(current_user["company_id"], "SO")
    order = SalesOrder(
        order_number=order_number,
        customer_id=data.customer_id,
        customer_name=customer["name"],
        order_date=data.order_date,
        delivery_date=data.delivery_date,
        reference=data.reference,
        notes=data.notes,
        lines=lines,
        subtotal=subtotal,
        tax_total=tax_total,
        discount_total=discount_total,
        grand_total=subtotal - discount_total + tax_total,
        company_id=current_user["company_id"],
        created_by=current_user["id"]
    )
    
    order_doc = serialize_doc(order.model_dump())
    await db.sales_orders.insert_one(order_doc)
    await create_audit_log(current_user, "create", "sales", "sales_order", order.id)
    return order

@sales_order_router.get("/{order_id}", response_model=SalesOrder)
async def get_sales_order(order_id: str, current_user: Dict = Depends(get_current_user)):
    order = await db.sales_orders.find_one({"id": order_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return order

@sales_order_router.put("/{order_id}/status")
async def update_sales_order_status(order_id: str, status: OrderStatus, current_user: Dict = Depends(get_current_user)):
    result = await db.sales_orders.update_one(
        {"id": order_id, "company_id": current_user["company_id"], "is_deleted": False},
        {"$set": {"status": status, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Sales order not found")
    
    await create_audit_log(current_user, "update_status", "sales", "sales_order", order_id, {"status": status})
    return {"message": f"Order status updated to {status}"}

# ============== INVOICE ROUTES ==============
@invoice_router.get("/", response_model=List[Invoice])
async def list_invoices(
    status: Optional[InvoiceStatus] = None,
    customer_id: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"], "is_deleted": False}
    if status:
        query["status"] = status
    if customer_id:
        query["customer_id"] = customer_id
    
    invoices = await db.invoices.find(query, {"_id": 0}).sort("invoice_date", -1).to_list(1000)
    return invoices

@invoice_router.post("/", response_model=Invoice)
async def create_invoice(data: InvoiceCreate, current_user: Dict = Depends(get_current_user)):
    customer = await db.customers.find_one({"id": data.customer_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    # Calculate totals
    subtotal = 0
    tax_total = 0
    discount_total = 0
    lines = []
    
    for line in data.lines:
        base_total = line.quantity * line.unit_price
        discount = base_total * (line.discount_percent / 100)
        taxable = base_total - discount
        tax = taxable * (line.tax_percent / 100)
        line_total = taxable + tax
        
        line_data = line.model_dump()
        line_data["line_total"] = line_total
        lines.append(OrderLine(**line_data))
        subtotal += base_total
        discount_total += discount
        tax_total += tax
    
    grand_total = subtotal - discount_total + tax_total
    
    invoice_number = await generate_sequence(current_user["company_id"], "INV")
    invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=data.customer_id,
        customer_name=customer["name"],
        sales_order_id=data.sales_order_id,
        invoice_date=data.invoice_date,
        due_date=data.due_date,
        reference=data.reference,
        notes=data.notes,
        lines=lines,
        subtotal=subtotal,
        tax_total=tax_total,
        discount_total=discount_total,
        grand_total=grand_total,
        balance_due=grand_total,
        company_id=current_user["company_id"],
        created_by=current_user["id"]
    )
    
    inv_doc = serialize_doc(invoice.model_dump())
    await db.invoices.insert_one(inv_doc)
    await create_audit_log(current_user, "create", "sales", "invoice", invoice.id)
    return invoice

@invoice_router.get("/{invoice_id}", response_model=Invoice)
async def get_invoice(invoice_id: str, current_user: Dict = Depends(get_current_user)):
    invoice = await db.invoices.find_one({"id": invoice_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@invoice_router.post("/{invoice_id}/send")
async def send_invoice(invoice_id: str, current_user: Dict = Depends(get_current_user)):
    result = await db.invoices.update_one(
        {"id": invoice_id, "company_id": current_user["company_id"], "status": InvoiceStatus.DRAFT},
        {"$set": {"status": InvoiceStatus.SENT, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Invoice not found or not in draft status")
    
    await create_audit_log(current_user, "send", "sales", "invoice", invoice_id)
    return {"message": "Invoice sent successfully"}

# ============== PAYMENT ROUTES ==============
@payment_router.get("/", response_model=List[Payment])
async def list_payments(
    customer_id: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"], "is_deleted": False}
    if customer_id:
        query["customer_id"] = customer_id
    
    payments = await db.payments.find(query, {"_id": 0}).sort("payment_date", -1).to_list(1000)
    return payments

@payment_router.post("/", response_model=Payment)
async def create_payment(data: PaymentCreate, current_user: Dict = Depends(get_current_user)):
    customer = await db.customers.find_one({"id": data.customer_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    invoice = None
    if data.invoice_id:
        invoice = await db.invoices.find_one({"id": data.invoice_id, "company_id": current_user["company_id"], "is_deleted": False}, {"_id": 0})
        if not invoice:
            raise HTTPException(status_code=400, detail="Invoice not found")
    
    payment_number = await generate_sequence(current_user["company_id"], "PMT")
    payment = Payment(
        payment_number=payment_number,
        customer_id=data.customer_id,
        customer_name=customer["name"],
        invoice_id=data.invoice_id,
        invoice_number=invoice["invoice_number"] if invoice else None,
        payment_date=data.payment_date,
        amount=data.amount,
        payment_method=data.payment_method,
        reference=data.reference,
        notes=data.notes,
        bank_account_id=data.bank_account_id,
        company_id=current_user["company_id"],
        created_by=current_user["id"]
    )
    
    pmt_doc = serialize_doc(payment.model_dump())
    await db.payments.insert_one(pmt_doc)
    
    # Update invoice if linked
    if invoice:
        new_amount_paid = invoice.get("amount_paid", 0) + data.amount
        new_balance = invoice["grand_total"] - new_amount_paid
        new_status = InvoiceStatus.PAID if new_balance <= 0 else invoice["status"]
        
        await db.invoices.update_one(
            {"id": data.invoice_id},
            {"$set": {
                "amount_paid": new_amount_paid,
                "balance_due": max(0, new_balance),
                "status": new_status,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
    
    # Update customer balance
    await db.customers.update_one(
        {"id": data.customer_id},
        {"$inc": {"balance": -data.amount}}
    )
    
    await create_audit_log(current_user, "create", "sales", "payment", payment.id)
    return payment

# ============== DASHBOARD ROUTES ==============
@dashboard_router.get("/summary")
async def get_dashboard_summary(current_user: Dict = Depends(get_current_user)):
    company_id = current_user["company_id"]
    
    # Get counts
    customers_count = await db.customers.count_documents({"company_id": company_id, "is_deleted": False})
    
    # Sales orders stats
    orders = await db.sales_orders.find({"company_id": company_id, "is_deleted": False}, {"_id": 0, "grand_total": 1, "status": 1}).to_list(10000)
    total_orders = len(orders)
    orders_total = sum(o.get("grand_total", 0) for o in orders)
    pending_orders = len([o for o in orders if o.get("status") == OrderStatus.CONFIRMED])
    
    # Invoice stats
    invoices = await db.invoices.find({"company_id": company_id, "is_deleted": False}, {"_id": 0, "grand_total": 1, "balance_due": 1, "status": 1}).to_list(10000)
    total_invoices = len(invoices)
    invoices_total = sum(i.get("grand_total", 0) for i in invoices)
    outstanding_ar = sum(i.get("balance_due", 0) for i in invoices)
    overdue_invoices = len([i for i in invoices if i.get("status") == InvoiceStatus.OVERDUE])
    
    # Payments this month
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    payments_this_month = await db.payments.find({
        "company_id": company_id,
        "is_deleted": False,
        "payment_date": {"$gte": month_start.isoformat()}
    }, {"_id": 0, "amount": 1}).to_list(10000)
    payments_total = sum(p.get("amount", 0) for p in payments_this_month)
    
    # Account balances summary
    accounts = await db.accounts.find({"company_id": company_id, "is_deleted": False}, {"_id": 0, "account_type": 1, "balance": 1}).to_list(1000)
    assets = sum(a.get("balance", 0) for a in accounts if a.get("account_type") == AccountType.ASSET)
    liabilities = sum(a.get("balance", 0) for a in accounts if a.get("account_type") == AccountType.LIABILITY)
    equity = sum(a.get("balance", 0) for a in accounts if a.get("account_type") == AccountType.EQUITY)
    revenue = sum(a.get("balance", 0) for a in accounts if a.get("account_type") == AccountType.REVENUE)
    expenses = sum(a.get("balance", 0) for a in accounts if a.get("account_type") == AccountType.EXPENSE)
    
    return {
        "customers": {"total": customers_count},
        "sales_orders": {"total": total_orders, "value": orders_total, "pending": pending_orders},
        "invoices": {"total": total_invoices, "value": invoices_total, "outstanding": outstanding_ar, "overdue": overdue_invoices},
        "payments": {"this_month": payments_total, "count": len(payments_this_month)},
        "financials": {
            "total_assets": assets,
            "total_liabilities": liabilities,
            "total_equity": equity,
            "total_revenue": revenue,
            "total_expenses": expenses,
            "net_income": revenue - expenses
        }
    }

@dashboard_router.get("/recent-activity")
async def get_recent_activity(limit: int = 10, current_user: Dict = Depends(get_current_user)):
    company_id = current_user["company_id"]
    
    # Recent sales orders
    recent_orders = await db.sales_orders.find(
        {"company_id": company_id, "is_deleted": False},
        {"_id": 0, "id": 1, "order_number": 1, "customer_name": 1, "grand_total": 1, "status": 1, "created_at": 1}
    ).sort("created_at", -1).limit(5).to_list(5)
    
    # Recent invoices
    recent_invoices = await db.invoices.find(
        {"company_id": company_id, "is_deleted": False},
        {"_id": 0, "id": 1, "invoice_number": 1, "customer_name": 1, "grand_total": 1, "status": 1, "created_at": 1}
    ).sort("created_at", -1).limit(5).to_list(5)
    
    # Recent payments
    recent_payments = await db.payments.find(
        {"company_id": company_id, "is_deleted": False},
        {"_id": 0, "id": 1, "payment_number": 1, "customer_name": 1, "amount": 1, "payment_method": 1, "created_at": 1}
    ).sort("created_at", -1).limit(5).to_list(5)
    
    return {
        "recent_orders": recent_orders,
        "recent_invoices": recent_invoices,
        "recent_payments": recent_payments
    }

@dashboard_router.get("/monthly-trends")
async def get_monthly_trends(months: int = 6, current_user: Dict = Depends(get_current_user)):
    company_id = current_user["company_id"]
    now = datetime.now(timezone.utc)
    
    trends = []
    for i in range(months - 1, -1, -1):
        month_date = now.replace(day=1) - timedelta(days=i * 30)
        month_start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_date.month == 12:
            next_month = month_date.replace(year=month_date.year + 1, month=1, day=1)
        else:
            next_month = month_date.replace(month=month_date.month + 1, day=1)
        
        # Sales for the month
        sales = await db.invoices.find({
            "company_id": company_id,
            "is_deleted": False,
            "invoice_date": {"$gte": month_start.isoformat(), "$lt": next_month.isoformat()}
        }, {"_id": 0, "grand_total": 1}).to_list(10000)
        
        payments = await db.payments.find({
            "company_id": company_id,
            "is_deleted": False,
            "payment_date": {"$gte": month_start.isoformat(), "$lt": next_month.isoformat()}
        }, {"_id": 0, "amount": 1}).to_list(10000)
        
        trends.append({
            "month": month_start.strftime("%b %Y"),
            "sales": sum(s.get("grand_total", 0) for s in sales),
            "payments": sum(p.get("amount", 0) for p in payments)
        })
    
    return {"trends": trends}

# ============== AI INSIGHTS ROUTES ==============
@ai_router.post("/analyze")
async def ai_analyze(
    query: str = Query(..., description="Question about your business data"),
    current_user: Dict = Depends(get_current_user)
):
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail="AI service not configured")
    
    # Gather context
    company_id = current_user["company_id"]
    
    # Get summary data
    summary = await get_dashboard_summary(current_user)
    recent = await get_recent_activity(5, current_user)
    
    context = f"""
    Business Summary:
    - Total Customers: {summary['customers']['total']}
    - Sales Orders: {summary['sales_orders']['total']} worth ${summary['sales_orders']['value']:,.2f}
    - Invoices: {summary['invoices']['total']} worth ${summary['invoices']['value']:,.2f}
    - Outstanding AR: ${summary['invoices']['outstanding']:,.2f}
    - Payments This Month: ${summary['payments']['this_month']:,.2f}
    - Net Income: ${summary['financials']['net_income']:,.2f}
    - Total Assets: ${summary['financials']['total_assets']:,.2f}
    - Total Liabilities: ${summary['financials']['total_liabilities']:,.2f}
    
    Recent Activity:
    - Recent Orders: {len(recent['recent_orders'])}
    - Recent Invoices: {len(recent['recent_invoices'])}
    - Recent Payments: {len(recent['recent_payments'])}
    """
    
    chat = LlmChat(
        api_key=api_key,
        session_id=f"erp-{current_user['id']}-{uuid.uuid4()}",
        system_message="""You are an AI business analyst for an ERP system. Provide concise, actionable insights based on the business data. 
        Focus on: revenue trends, cash flow, accounts receivable aging, customer behavior, and operational efficiency.
        Keep responses professional and data-driven. Format numbers as currency where appropriate."""
    ).with_model("openai", "gpt-5.2")
    
    user_message = UserMessage(text=f"Context:\n{context}\n\nQuestion: {query}")
    response = await chat.send_message(user_message)
    
    await create_audit_log(current_user, "ai_query", "ai", "insight", str(uuid.uuid4()), {"query": query})
    
    return {"insight": response, "query": query}

@ai_router.get("/suggestions")
async def ai_suggestions(current_user: Dict = Depends(get_current_user)):
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail="AI service not configured")
    
    summary = await get_dashboard_summary(current_user)
    
    chat = LlmChat(
        api_key=api_key,
        session_id=f"erp-suggestions-{current_user['id']}",
        system_message="You are an AI business advisor. Provide 3-5 actionable suggestions to improve business performance based on the data. Be specific and practical."
    ).with_model("openai", "gpt-5.2")
    
    context = f"""
    Business Metrics:
    - Outstanding AR: ${summary['invoices']['outstanding']:,.2f}
    - Overdue Invoices: {summary['invoices']['overdue']}
    - Pending Orders: {summary['sales_orders']['pending']}
    - Net Income: ${summary['financials']['net_income']:,.2f}
    """
    
    user_message = UserMessage(text=f"Based on this data, what are your top suggestions?\n{context}")
    response = await chat.send_message(user_message)
    
    return {"suggestions": response}

# ============== FINANCIAL REPORTS ROUTES ==============
@reports_router.get("/balance-sheet")
async def get_balance_sheet(as_of_date: Optional[datetime] = None, current_user: Dict = Depends(get_current_user)):
    company_id = current_user["company_id"]
    
    accounts = await db.accounts.find({"company_id": company_id, "is_deleted": False}, {"_id": 0}).to_list(1000)
    
    assets = [a for a in accounts if a["account_type"] == AccountType.ASSET]
    liabilities = [a for a in accounts if a["account_type"] == AccountType.LIABILITY]
    equity = [a for a in accounts if a["account_type"] == AccountType.EQUITY]
    
    total_assets = sum(a.get("balance", 0) for a in assets)
    total_liabilities = sum(a.get("balance", 0) for a in liabilities)
    total_equity = sum(a.get("balance", 0) for a in equity)
    
    return {
        "as_of_date": (as_of_date or datetime.now(timezone.utc)).isoformat(),
        "assets": {
            "accounts": [{"code": a["code"], "name": a["name"], "balance": a.get("balance", 0)} for a in assets],
            "total": total_assets
        },
        "liabilities": {
            "accounts": [{"code": a["code"], "name": a["name"], "balance": a.get("balance", 0)} for a in liabilities],
            "total": total_liabilities
        },
        "equity": {
            "accounts": [{"code": a["code"], "name": a["name"], "balance": a.get("balance", 0)} for a in equity],
            "total": total_equity
        },
        "total_liabilities_and_equity": total_liabilities + total_equity,
        "is_balanced": abs(total_assets - (total_liabilities + total_equity)) < 0.01
    }

@reports_router.get("/income-statement")
async def get_income_statement(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: Dict = Depends(get_current_user)
):
    company_id = current_user["company_id"]
    
    accounts = await db.accounts.find({"company_id": company_id, "is_deleted": False}, {"_id": 0}).to_list(1000)
    
    revenue_accounts = [a for a in accounts if a["account_type"] == AccountType.REVENUE]
    expense_accounts = [a for a in accounts if a["account_type"] == AccountType.EXPENSE]
    
    total_revenue = sum(a.get("balance", 0) for a in revenue_accounts)
    total_expenses = sum(a.get("balance", 0) for a in expense_accounts)
    net_income = total_revenue - total_expenses
    
    return {
        "period": {
            "start": (start_date or datetime.now(timezone.utc).replace(month=1, day=1)).isoformat(),
            "end": (end_date or datetime.now(timezone.utc)).isoformat()
        },
        "revenue": {
            "accounts": [{"code": a["code"], "name": a["name"], "balance": a.get("balance", 0)} for a in revenue_accounts],
            "total": total_revenue
        },
        "expenses": {
            "accounts": [{"code": a["code"], "name": a["name"], "balance": a.get("balance", 0)} for a in expense_accounts],
            "total": total_expenses
        },
        "net_income": net_income
    }

@reports_router.get("/general-ledger")
async def get_general_ledger(
    account_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: Dict = Depends(get_current_user)
):
    company_id = current_user["company_id"]
    
    query = {"company_id": company_id, "is_deleted": False, "status": JournalEntryStatus.POSTED}
    if start_date:
        query["date"] = {"$gte": start_date.isoformat()}
    if end_date:
        query.setdefault("date", {})["$lte"] = end_date.isoformat()
    
    entries = await db.journal_entries.find(query, {"_id": 0}).sort("date", 1).to_list(10000)
    
    ledger = []
    for entry in entries:
        for line in entry.get("lines", []):
            if account_id and line.get("account_id") != account_id:
                continue
            ledger.append({
                "date": entry["date"],
                "entry_number": entry["entry_number"],
                "description": entry["description"],
                "account_code": line.get("account_code"),
                "account_name": line.get("account_name"),
                "debit": line.get("debit", 0),
                "credit": line.get("credit", 0)
            })
    
    return {"entries": ledger}

@reports_router.get("/ar-aging")
async def get_ar_aging(current_user: Dict = Depends(get_current_user)):
    company_id = current_user["company_id"]
    now = datetime.now(timezone.utc)
    
    invoices = await db.invoices.find({
        "company_id": company_id,
        "is_deleted": False,
        "balance_due": {"$gt": 0}
    }, {"_id": 0}).to_list(10000)
    
    aging = {
        "current": [],
        "1_30_days": [],
        "31_60_days": [],
        "61_90_days": [],
        "over_90_days": []
    }
    
    for inv in invoices:
        due_date = datetime.fromisoformat(inv["due_date"].replace("Z", "+00:00")) if isinstance(inv["due_date"], str) else inv["due_date"]
        days_overdue = (now - due_date).days
        
        inv_data = {
            "invoice_number": inv["invoice_number"],
            "customer_name": inv["customer_name"],
            "due_date": inv["due_date"],
            "balance_due": inv["balance_due"],
            "days_overdue": max(0, days_overdue)
        }
        
        if days_overdue <= 0:
            aging["current"].append(inv_data)
        elif days_overdue <= 30:
            aging["1_30_days"].append(inv_data)
        elif days_overdue <= 60:
            aging["31_60_days"].append(inv_data)
        elif days_overdue <= 90:
            aging["61_90_days"].append(inv_data)
        else:
            aging["over_90_days"].append(inv_data)
    
    return {
        "aging": aging,
        "totals": {
            "current": sum(i["balance_due"] for i in aging["current"]),
            "1_30_days": sum(i["balance_due"] for i in aging["1_30_days"]),
            "31_60_days": sum(i["balance_due"] for i in aging["31_60_days"]),
            "61_90_days": sum(i["balance_due"] for i in aging["61_90_days"]),
            "over_90_days": sum(i["balance_due"] for i in aging["over_90_days"])
        }
    }

# ============== AUDIT LOG ROUTES ==============
@audit_router.get("/")
async def list_audit_logs(
    module: Optional[str] = None,
    entity_type: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 100,
    current_user: Dict = Depends(get_current_user)
):
    query = {"company_id": current_user["company_id"]}
    if module:
        query["module"] = module
    if entity_type:
        query["entity_type"] = entity_type
    if user_id:
        query["user_id"] = user_id
    
    logs = await db.audit_logs.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
    return logs

# ============== ROOT ROUTE ==============
@api_router.get("/")
async def root():
    return {"message": "E1 Enterprise ERP API", "version": "1.0.0"}

@api_router.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

# Include all routers
api_router.include_router(auth_router)
api_router.include_router(company_router)
api_router.include_router(branch_router)
api_router.include_router(user_router)
api_router.include_router(role_router)
api_router.include_router(account_router)
api_router.include_router(journal_router)
api_router.include_router(customer_router)
api_router.include_router(sales_order_router)
api_router.include_router(invoice_router)
api_router.include_router(payment_router)
api_router.include_router(dashboard_router)
api_router.include_router(ai_router)
api_router.include_router(audit_router)
api_router.include_router(fiscal_router)
api_router.include_router(reports_router)

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
