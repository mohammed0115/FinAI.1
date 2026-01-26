#!/usr/bin/env python3
"""
Comprehensive ERP System Backend API Testing
Tests all modules: Auth, Company, Customers, Sales Orders, Invoices, Payments, 
Journal Entries, Reports, AI Insights, Audit Logs
"""

import requests
import sys
import json
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional

class ERPAPITester:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.api_base = f"{self.base_url}/api"
        self.token = None
        self.user_data = None
        self.company_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.created_entities = {
            'customers': [],
            'sales_orders': [],
            'invoices': [],
            'payments': [],
            'journal_entries': [],
            'accounts': []
        }

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    {details}")
        if success:
            self.tests_passed += 1
        else:
            self.failed_tests.append(f"{name}: {details}")

    def make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> tuple[bool, Dict]:
        """Make API request with error handling"""
        url = f"{self.api_base}/{endpoint.lstrip('/')}"
        headers = {'Content-Type': 'application/json'}
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method.upper() == 'POST':
                response = requests.post(url, headers=headers, json=data, params=params, timeout=30)
            elif method.upper() == 'PUT':
                response = requests.put(url, headers=headers, json=data, timeout=30)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                return False, {"error": f"Unsupported method: {method}"}

            if response.status_code < 400:
                try:
                    return True, response.json()
                except:
                    return True, {"message": "Success", "status_code": response.status_code}
            else:
                try:
                    error_data = response.json()
                except:
                    error_data = {"error": response.text, "status_code": response.status_code}
                return False, error_data

        except requests.exceptions.Timeout:
            return False, {"error": "Request timeout"}
        except requests.exceptions.ConnectionError:
            return False, {"error": "Connection error"}
        except Exception as e:
            return False, {"error": str(e)}

    def test_user_registration(self):
        """Test user registration flow"""
        print("\n🔍 Testing User Registration...")
        
        # Generate unique email for testing
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_email = f"test_user_{timestamp}@erpcompany.com"
        
        registration_data = {
            "email": test_email,
            "password": "admin123",
            "first_name": "Test",
            "last_name": "User",
            "company_name": "Test ERP Company"
        }
        
        success, response = self.make_request('POST', '/auth/register', registration_data)
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_data = response['user']
            self.company_id = self.user_data.get('company_id')
            self.log_test("User Registration", True, f"Created user: {test_email}")
            return True
        else:
            self.log_test("User Registration", False, f"Error: {response.get('error', 'Unknown error')}")
            return False

    def test_user_login(self):
        """Test user login with existing credentials"""
        print("\n🔍 Testing User Login...")
        
        login_data = {
            "email": "admin@erpcompany.com",
            "password": "admin123"
        }
        
        success, response = self.make_request('POST', '/auth/login', login_data)
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_data = response['user']
            self.company_id = self.user_data.get('company_id')
            self.log_test("User Login", True, f"Logged in as: {login_data['email']}")
            return True
        else:
            self.log_test("User Login", False, f"Error: {response.get('error', 'Unknown error')}")
            return False

    def test_auth_me(self):
        """Test get current user info"""
        print("\n🔍 Testing Auth Me...")
        
        success, response = self.make_request('GET', '/auth/me')
        
        if success and 'email' in response:
            self.log_test("Get Current User", True, f"User: {response['email']}")
            return True
        else:
            self.log_test("Get Current User", False, f"Error: {response.get('error', 'Unknown error')}")
            return False

    def test_dashboard_summary(self):
        """Test dashboard summary endpoint"""
        print("\n🔍 Testing Dashboard Summary...")
        
        success, response = self.make_request('GET', '/dashboard/summary')
        
        if success and 'customers' in response:
            self.log_test("Dashboard Summary", True, f"Customers: {response['customers']['total']}")
            return True
        else:
            self.log_test("Dashboard Summary", False, f"Error: {response.get('error', 'Unknown error')}")
            return False

    def test_chart_of_accounts(self):
        """Test chart of accounts listing"""
        print("\n🔍 Testing Chart of Accounts...")
        
        success, response = self.make_request('GET', '/accounts/')
        
        if success and isinstance(response, list):
            self.log_test("List Accounts", True, f"Found {len(response)} accounts")
            
            # Test creating a new account
            new_account = {
                "code": "7000",
                "name": "Test Marketing Expense",
                "account_type": "expense",
                "description": "Test account for marketing expenses"
            }
            
            create_success, create_response = self.make_request('POST', '/accounts/', new_account)
            if create_success and 'id' in create_response:
                self.created_entities['accounts'].append(create_response['id'])
                self.log_test("Create Account", True, f"Created account: {new_account['name']}")
            else:
                self.log_test("Create Account", False, f"Error: {create_response.get('error', 'Unknown error')}")
            
            return True
        else:
            self.log_test("List Accounts", False, f"Error: {response.get('error', 'Unknown error')}")
            return False

    def test_customers_crud(self):
        """Test customer CRUD operations"""
        print("\n🔍 Testing Customer CRUD...")
        
        # List customers
        success, response = self.make_request('GET', '/customers/')
        if success:
            self.log_test("List Customers", True, f"Found {len(response)} customers")
        else:
            self.log_test("List Customers", False, f"Error: {response.get('error', 'Unknown error')}")
            return False

        # Create customer
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_customer = {
            "code": f"CUST_{timestamp}",
            "name": f"Test Customer {timestamp}",
            "email": f"customer_{timestamp}@test.com",
            "phone": "+1-555-0123",
            "address": "123 Test Street, Test City, TC 12345",
            "credit_limit": 10000.0,
            "payment_terms": 30
        }
        
        success, response = self.make_request('POST', '/customers/', new_customer)
        if success and 'id' in response:
            customer_id = response['id']
            self.created_entities['customers'].append(customer_id)
            self.log_test("Create Customer", True, f"Created: {new_customer['name']}")
            
            # Update customer
            update_data = {
                "name": f"Updated {new_customer['name']}",
                "credit_limit": 15000.0
            }
            
            success, response = self.make_request('PUT', f'/customers/{customer_id}', update_data)
            if success:
                self.log_test("Update Customer", True, "Customer updated successfully")
            else:
                self.log_test("Update Customer", False, f"Error: {response.get('error', 'Unknown error')}")
            
            return customer_id
        else:
            self.log_test("Create Customer", False, f"Error: {response.get('error', 'Unknown error')}")
            return None

    def test_sales_orders(self, customer_id: str):
        """Test sales order creation"""
        print("\n🔍 Testing Sales Orders...")
        
        if not customer_id:
            self.log_test("Sales Orders", False, "No customer ID available")
            return None

        # List sales orders
        success, response = self.make_request('GET', '/sales-orders/')
        if success:
            self.log_test("List Sales Orders", True, f"Found {len(response)} orders")
        else:
            self.log_test("List Sales Orders", False, f"Error: {response.get('error', 'Unknown error')}")

        # Create sales order
        order_data = {
            "customer_id": customer_id,
            "order_date": datetime.now(timezone.utc).isoformat(),
            "delivery_date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
            "reference": "TEST-REF-001",
            "notes": "Test sales order",
            "lines": [
                {
                    "product_name": "Test Product 1",
                    "description": "Test product description",
                    "quantity": 2.0,
                    "unit_price": 100.0,
                    "discount_percent": 5.0,
                    "tax_percent": 8.25
                },
                {
                    "product_name": "Test Product 2",
                    "description": "Another test product",
                    "quantity": 1.0,
                    "unit_price": 250.0,
                    "discount_percent": 0.0,
                    "tax_percent": 8.25
                }
            ]
        }
        
        success, response = self.make_request('POST', '/sales-orders/', order_data)
        if success and 'id' in response:
            order_id = response['id']
            self.created_entities['sales_orders'].append(order_id)
            self.log_test("Create Sales Order", True, f"Order: {response.get('order_number')}")
            
            # Update order status
            success, response = self.make_request('PUT', f'/sales-orders/{order_id}/status?status=confirmed')
            if success:
                self.log_test("Update Order Status", True, "Status updated to confirmed")
            else:
                self.log_test("Update Order Status", False, f"Error: {response.get('error', 'Unknown error')}")
            
            return order_id
        else:
            self.log_test("Create Sales Order", False, f"Error: {response.get('error', 'Unknown error')}")
            return None

    def test_invoices(self, customer_id: str):
        """Test invoice creation and management"""
        print("\n🔍 Testing Invoices...")
        
        if not customer_id:
            self.log_test("Invoices", False, "No customer ID available")
            return None

        # List invoices
        success, response = self.make_request('GET', '/invoices/')
        if success:
            self.log_test("List Invoices", True, f"Found {len(response)} invoices")
        else:
            self.log_test("List Invoices", False, f"Error: {response.get('error', 'Unknown error')}")

        # Create invoice
        invoice_data = {
            "customer_id": customer_id,
            "invoice_date": datetime.now(timezone.utc).isoformat(),
            "due_date": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
            "reference": "TEST-INV-001",
            "notes": "Test invoice",
            "lines": [
                {
                    "product_name": "Consulting Services",
                    "description": "Business consulting services",
                    "quantity": 10.0,
                    "unit_price": 150.0,
                    "discount_percent": 0.0,
                    "tax_percent": 8.25
                }
            ]
        }
        
        success, response = self.make_request('POST', '/invoices/', invoice_data)
        if success and 'id' in response:
            invoice_id = response['id']
            self.created_entities['invoices'].append(invoice_id)
            self.log_test("Create Invoice", True, f"Invoice: {response.get('invoice_number')}")
            
            # Send invoice
            success, response = self.make_request('POST', f'/invoices/{invoice_id}/send')
            if success:
                self.log_test("Send Invoice", True, "Invoice sent successfully")
            else:
                self.log_test("Send Invoice", False, f"Error: {response.get('error', 'Unknown error')}")
            
            return invoice_id
        else:
            self.log_test("Create Invoice", False, f"Error: {response.get('error', 'Unknown error')}")
            return None

    def test_payments(self, customer_id: str, invoice_id: str):
        """Test payment recording"""
        print("\n🔍 Testing Payments...")
        
        if not customer_id:
            self.log_test("Payments", False, "No customer ID available")
            return

        # List payments
        success, response = self.make_request('GET', '/payments/')
        if success:
            self.log_test("List Payments", True, f"Found {len(response)} payments")
        else:
            self.log_test("List Payments", False, f"Error: {response.get('error', 'Unknown error')}")

        # Create payment
        payment_data = {
            "customer_id": customer_id,
            "invoice_id": invoice_id,
            "payment_date": datetime.now(timezone.utc).isoformat(),
            "amount": 500.0,
            "payment_method": "bank_transfer",
            "reference": "TEST-PMT-001",
            "notes": "Test payment"
        }
        
        success, response = self.make_request('POST', '/payments/', payment_data)
        if success and 'id' in response:
            payment_id = response['id']
            self.created_entities['payments'].append(payment_id)
            self.log_test("Create Payment", True, f"Payment: {response.get('payment_number')}")
        else:
            self.log_test("Create Payment", False, f"Error: {response.get('error', 'Unknown error')}")

    def test_journal_entries(self):
        """Test journal entry creation and posting"""
        print("\n🔍 Testing Journal Entries...")
        
        # List journal entries
        success, response = self.make_request('GET', '/journals/')
        if success:
            self.log_test("List Journal Entries", True, f"Found {len(response)} entries")
        else:
            self.log_test("List Journal Entries", False, f"Error: {response.get('error', 'Unknown error')}")

        # Get accounts for journal entry
        success, accounts = self.make_request('GET', '/accounts/')
        if not success or not accounts:
            self.log_test("Journal Entries", False, "Cannot get accounts for journal entry")
            return

        # Find cash and expense accounts
        cash_account = next((acc for acc in accounts if acc['code'] == '1000'), None)
        expense_account = next((acc for acc in accounts if acc['account_type'] == 'expense'), None)
        
        if not cash_account or not expense_account:
            self.log_test("Journal Entries", False, "Required accounts not found")
            return

        # Create journal entry
        journal_data = {
            "date": datetime.now(timezone.utc).isoformat(),
            "reference": "TEST-JE-001",
            "description": "Test journal entry - Office supplies purchase",
            "lines": [
                {
                    "account_id": expense_account['id'],
                    "description": "Office supplies",
                    "debit": 100.0,
                    "credit": 0.0
                },
                {
                    "account_id": cash_account['id'],
                    "description": "Cash payment",
                    "debit": 0.0,
                    "credit": 100.0
                }
            ]
        }
        
        success, response = self.make_request('POST', '/journals/', journal_data)
        if success and 'id' in response:
            entry_id = response['id']
            self.created_entities['journal_entries'].append(entry_id)
            self.log_test("Create Journal Entry", True, f"Entry: {response.get('entry_number')}")
            
            # Post journal entry
            success, response = self.make_request('POST', f'/journals/{entry_id}/post')
            if success:
                self.log_test("Post Journal Entry", True, "Entry posted successfully")
            else:
                self.log_test("Post Journal Entry", False, f"Error: {response.get('error', 'Unknown error')}")
        else:
            self.log_test("Create Journal Entry", False, f"Error: {response.get('error', 'Unknown error')}")

    def test_financial_reports(self):
        """Test financial reports"""
        print("\n🔍 Testing Financial Reports...")
        
        # Balance Sheet
        success, response = self.make_request('GET', '/reports/balance-sheet')
        if success and 'assets' in response:
            self.log_test("Balance Sheet Report", True, f"Assets: ${response['assets']['total']:.2f}")
        else:
            self.log_test("Balance Sheet Report", False, f"Error: {response.get('error', 'Unknown error')}")

        # Income Statement
        success, response = self.make_request('GET', '/reports/income-statement')
        if success and 'revenue' in response:
            self.log_test("Income Statement Report", True, f"Revenue: ${response['revenue']['total']:.2f}")
        else:
            self.log_test("Income Statement Report", False, f"Error: {response.get('error', 'Unknown error')}")

        # AR Aging Report
        success, response = self.make_request('GET', '/reports/ar-aging')
        if success:
            self.log_test("AR Aging Report", True, "Report generated successfully")
        else:
            self.log_test("AR Aging Report", False, f"Error: {response.get('error', 'Unknown error')}")

    def test_ai_insights(self):
        """Test AI insights functionality"""
        print("\n🔍 Testing AI Insights...")
        
        # Test AI suggestions
        success, response = self.make_request('GET', '/ai/suggestions')
        if success and 'suggestions' in response:
            self.log_test("AI Suggestions", True, "AI suggestions generated")
        else:
            self.log_test("AI Suggestions", False, f"Error: {response.get('error', 'Unknown error')}")

        # Test AI analyze
        success, response = self.make_request('POST', '/ai/analyze', params={'query': 'What is my current cash flow situation?'})
        if success and 'insight' in response:
            self.log_test("AI Analysis", True, "AI analysis completed")
        else:
            self.log_test("AI Analysis", False, f"Error: {response.get('error', 'Unknown error')}")

    def test_audit_logs(self):
        """Test audit logs"""
        print("\n🔍 Testing Audit Logs...")
        
        success, response = self.make_request('GET', '/audit/')
        if success and isinstance(response, list):
            self.log_test("Audit Logs", True, f"Found {len(response)} audit entries")
        else:
            self.log_test("Audit Logs", False, f"Error: {response.get('error', 'Unknown error')}")

    def run_all_tests(self):
        """Run all ERP system tests"""
        print("🚀 Starting ERP System Backend API Tests")
        print(f"📍 Testing against: {self.base_url}")
        print("=" * 60)

        # Try login first, if fails try registration
        if not self.test_user_login():
            if not self.test_user_registration():
                print("❌ Cannot proceed without authentication")
                return False

        # Test authentication
        self.test_auth_me()

        # Test dashboard
        self.test_dashboard_summary()

        # Test chart of accounts
        self.test_chart_of_accounts()

        # Test customer operations
        customer_id = self.test_customers_crud()

        # Test sales orders
        order_id = self.test_sales_orders(customer_id)

        # Test invoices
        invoice_id = self.test_invoices(customer_id)

        # Test payments
        self.test_payments(customer_id, invoice_id)

        # Test journal entries
        self.test_journal_entries()

        # Test financial reports
        self.test_financial_reports()

        # Test AI insights
        self.test_ai_insights()

        # Test audit logs
        self.test_audit_logs()

        # Print summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Tests Passed: {self.tests_passed}/{self.tests_run}")
        print(f"❌ Tests Failed: {len(self.failed_tests)}")
        
        if self.failed_tests:
            print("\n🔍 Failed Tests:")
            for failure in self.failed_tests:
                print(f"  • {failure}")

        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"\n📈 Success Rate: {success_rate:.1f}%")
        
        return success_rate >= 80  # Consider 80%+ success rate as passing

def main():
    """Main test execution"""
    # Get backend URL from environment
    import os
    backend_url = "https://soliderp.preview.emergentagent.com"
    
    print(f"🎯 ERP System Backend API Testing")
    print(f"🌐 Backend URL: {backend_url}")
    
    tester = ERPAPITester(backend_url)
    success = tester.run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())