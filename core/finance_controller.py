"""
NovaOps Finance Controller - Cash flow management and Plaid integration
Manages all financial operations for the MystiConnect ecosystem
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from decimal import Decimal
from enum import Enum
import asyncio
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.finance_controller')

# Transaction types
class TransactionType(Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"
    INVESTMENT = "investment"
    LOAN = "loan"
    PAYMENT = "payment"

# Account types
class AccountType(Enum):
    CHECKING = "checking"
    SAVINGS = "savings"
    CREDIT = "credit"
    INVESTMENT = "investment"
    LOAN = "loan"
    CRYPTO = "crypto"

# Financial categories
class FinancialCategory(Enum):
    DEVELOPMENT = "development"
    MARKETING = "marketing"
    OPERATIONS = "operations"
    LEGAL = "legal"
    PAYROLL = "payroll"
    INFRASTRUCTURE = "infrastructure"
    RESEARCH = "research"
    MISCELLANEOUS = "miscellaneous"

@dataclass
class Transaction:
    """Financial transaction model"""
    id: str
    account_id: str
    amount: Decimal
    type: TransactionType
    category: FinancialCategory
    description: str
    date: datetime
    created_at: datetime
    metadata: Dict[str, Any] = None
    tags: List[str] = None
    is_recurring: bool = False
    recurring_frequency: Optional[str] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.tags is None:
            self.tags = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert transaction to dictionary"""
        data = asdict(self)
        data['amount'] = str(self.amount)
        data['type'] = self.type.value
        data['category'] = self.category.value
        data['date'] = self.date.isoformat()
        data['created_at'] = self.created_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Transaction':
        """Create transaction from dictionary"""
        data['amount'] = Decimal(data['amount'])
        data['type'] = TransactionType(data['type'])
        data['category'] = FinancialCategory(data['category'])
        data['date'] = datetime.fromisoformat(data['date'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)

@dataclass
class Account:
    """Financial account model"""
    id: str
    name: str
    type: AccountType
    balance: Decimal
    currency: str = "USD"
    institution: Optional[str] = None
    last_updated: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.last_updated is None:
            self.last_updated = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert account to dictionary"""
        data = asdict(self)
        data['balance'] = str(self.balance)
        data['type'] = self.type.value
        if self.last_updated:
            data['last_updated'] = self.last_updated.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Account':
        """Create account from dictionary"""
        data['balance'] = Decimal(data['balance'])
        data['type'] = AccountType(data['type'])
        if data.get('last_updated'):
            data['last_updated'] = datetime.fromisoformat(data['last_updated'])
        return cls(**data)

class FinanceController:
    """Main financial operations controller"""
    
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.transactions: Dict[str, Transaction] = {}
        self.plaid_client = None
        self.supabase_client = None
        
        # Storage paths
        self.data_dir = Path("data/finance")
        self.accounts_file = self.data_dir / "accounts.json"
        self.transactions_file = self.data_dir / "transactions.json"
        self.budgets_file = self.data_dir / "budgets.json"
        
        # Initialize
        self._init_storage()
        self._init_clients()
        self._load_data()
        
        # Create default accounts if empty
        self._create_default_accounts()
        
        logger.info("FinanceController initialized")
    
    def _init_storage(self):
        """Initialize local storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.accounts_file, self.transactions_file, self.budgets_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _init_clients(self):
        """Initialize Plaid and database clients"""
        # Plaid initialization
        try:
            plaid_client_id = os.getenv('PLAID_CLIENT_ID')
            plaid_secret = os.getenv('PLAID_SECRET')
            plaid_env = os.getenv('PLAID_ENV', 'development')
            
            if plaid_client_id and plaid_secret:
                from plaid import Client as PlaidClient
                from plaid.api import plaid_api
                from plaid.configuration import Configuration
                from plaid.api_client import ApiClient
                
                configuration = Configuration(
                    host=getattr(plaid_api, f'PlaidEnvironment.{plaid_env}'),
                    api_key={
                        'clientId': plaid_client_id,
                        'secret': plaid_secret,
                    }
                )
                api_client = ApiClient(configuration)
                self.plaid_client = plaid_api.PlaidApi(api_client)
                logger.info("Plaid client initialized")
            else:
                logger.warning("Plaid credentials not found - running without bank sync")
        except ImportError:
            logger.warning("Plaid package not installed - running without bank sync")
        except Exception as e:
            logger.error(f"Failed to initialize Plaid: {e}")
        
        # Supabase initialization
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_ANON_KEY')
            
            if supabase_url and supabase_key:
                from supabase import create_client
                self.supabase_client = create_client(supabase_url, supabase_key)
                logger.info("Supabase client initialized for finance sync")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase: {e}")
    
    def _load_data(self):
        """Load financial data from storage"""
        # Load accounts
        try:
            with open(self.accounts_file, 'r') as f:
                data = json.load(f)
                for acc_id, acc_data in data.items():
                    self.accounts[acc_id] = Account.from_dict(acc_data)
            logger.info(f"Loaded {len(self.accounts)} accounts")
        except Exception as e:
            logger.error(f"Failed to load accounts: {e}")
        
        # Load transactions
        try:
            with open(self.transactions_file, 'r') as f:
                data = json.load(f)
                for tx_id, tx_data in data.items():
                    self.transactions[tx_id] = Transaction.from_dict(tx_data)
            logger.info(f"Loaded {len(self.transactions)} transactions")
        except Exception as e:
            logger.error(f"Failed to load transactions: {e}")
    
    def _save_accounts(self):
        """Save accounts to storage"""
        try:
            data = {acc_id: acc.to_dict() for acc_id, acc in self.accounts.items()}
            with open(self.accounts_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save accounts: {e}")
    
    def _save_transactions(self):
        """Save transactions to storage"""
        try:
            data = {tx_id: tx.to_dict() for tx_id, tx in self.transactions.items()}
            with open(self.transactions_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save transactions: {e}")
    
    def _create_default_accounts(self):
        """Create default accounts if none exist"""
        if not self.accounts:
            # Create main checking account
            self.create_account(
                name="MystiConnect Main Checking",
                type=AccountType.CHECKING,
                initial_balance=50000.00,
                institution="Sacred Bank of MystiVerse"
            )
            
            # Create savings account
            self.create_account(
                name="MystiConnect Reserve Fund",
                type=AccountType.SAVINGS,
                initial_balance=25000.00,
                institution="Sacred Bank of MystiVerse"
            )
            
            # Create investment account
            self.create_account(
                name="MystiConnect Growth Portfolio",
                type=AccountType.INVESTMENT,
                initial_balance=100000.00,
                institution="Mystic Ventures Capital"
            )
            
            logger.info("Created default accounts for MystiConnect")
    
    def create_account(self, name: str, type: Union[str, AccountType],
                      initial_balance: Union[float, Decimal] = 0,
                      currency: str = "USD",
                      institution: Optional[str] = None) -> Account:
        """Create a new financial account"""
        # Generate ID
        account_id = f"acc_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.accounts)}"
        
        # Convert types
        if isinstance(type, str):
            type = AccountType(type)
        if isinstance(initial_balance, float):
            initial_balance = Decimal(str(initial_balance))
        
        # Create account
        account = Account(
            id=account_id,
            name=name,
            type=type,
            balance=initial_balance,
            currency=currency,
            institution=institution,
            last_updated=datetime.now()
        )
        
        # Store and save
        self.accounts[account_id] = account
        self._save_accounts()
        
        logger.info(f"Created account: {account_id} - {name}")
        return account
    
    def record_transaction(self, account_id: str, amount: Union[float, Decimal],
                         type: Union[str, TransactionType],
                         category: Union[str, FinancialCategory],
                         description: str,
                         date: Optional[datetime] = None,
                         tags: Optional[List[str]] = None,
                         is_recurring: bool = False,
                         recurring_frequency: Optional[str] = None) -> Transaction:
        """Record a financial transaction"""
        # Validate account
        if account_id not in self.accounts:
            raise ValueError(f"Account not found: {account_id}")
        
        # Generate ID
        tx_id = f"tx_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.transactions)}"
        
        # Convert types
        if isinstance(amount, float):
            amount = Decimal(str(amount))
        if isinstance(type, str):
            type = TransactionType(type)
        if isinstance(category, str):
            category = FinancialCategory(category)
        
        # Create transaction
        transaction = Transaction(
            id=tx_id,
            account_id=account_id,
            amount=amount,
            type=type,
            category=category,
            description=description,
            date=date or datetime.now(),
            created_at=datetime.now(),
            tags=tags or [],
            is_recurring=is_recurring,
            recurring_frequency=recurring_frequency
        )
        
        # Update account balance
        account = self.accounts[account_id]
        if type == TransactionType.INCOME:
            account.balance += amount
        elif type in [TransactionType.EXPENSE, TransactionType.PAYMENT]:
            account.balance -= amount
        
        account.last_updated = datetime.now()
        
        # Store and save
        self.transactions[tx_id] = transaction
        self._save_transactions()
        self._save_accounts()
        
        # Sync to Supabase if available
        if self.supabase_client:
            self._sync_transaction_to_supabase(transaction)
        
        logger.info(f"Recorded transaction: {tx_id} - {description}")
        return transaction
    
    def _sync_transaction_to_supabase(self, transaction: Transaction):
        """Sync transaction to Supabase"""
        try:
            tx_data = transaction.to_dict()
            self.supabase_client.table('financial_transactions').insert(tx_data).execute()
        except Exception as e:
            logger.error(f"Failed to sync transaction to Supabase: {e}")
    
    def get_account_balance(self, account_id: str) -> Decimal:
        """Get current account balance"""
        if account_id not in self.accounts:
            raise ValueError(f"Account not found: {account_id}")
        return self.accounts[account_id].balance
    
    def get_total_balance(self, account_types: Optional[List[AccountType]] = None) -> Decimal:
        """Get total balance across accounts"""
        total = Decimal('0')
        
        for account in self.accounts.values():
            if account_types is None or account.type in account_types:
                total += account.balance
        
        return total
    
    def get_cash_flow(self, start_date: Optional[datetime] = None,
                     end_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Calculate cash flow for a period"""
        if start_date is None:
            start_date = datetime.now().replace(day=1)  # Start of current month
        if end_date is None:
            end_date = datetime.now()
        
        income = Decimal('0')
        expenses = Decimal('0')
        
        for transaction in self.transactions.values():
            if start_date <= transaction.date <= end_date:
                if transaction.type == TransactionType.INCOME:
                    income += transaction.amount
                elif transaction.type in [TransactionType.EXPENSE, TransactionType.PAYMENT]:
                    expenses += transaction.amount
        
        return {
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'income': str(income),
            'expenses': str(expenses),
            'net_cash_flow': str(income - expenses),
            'cash_flow_ratio': float(income / expenses) if expenses > 0 else 0
        }
    
    def get_spending_by_category(self, start_date: Optional[datetime] = None,
                                end_date: Optional[datetime] = None) -> Dict[str, str]:
        """Get spending breakdown by category"""
        if start_date is None:
            start_date = datetime.now().replace(day=1)
        if end_date is None:
            end_date = datetime.now()
        
        spending = {}
        
        for transaction in self.transactions.values():
            if (start_date <= transaction.date <= end_date and 
                transaction.type in [TransactionType.EXPENSE, TransactionType.PAYMENT]):
                category = transaction.category.value
                if category not in spending:
                    spending[category] = Decimal('0')
                spending[category] += transaction.amount
        
        # Convert to strings for JSON serialization
        return {cat: str(amount) for cat, amount in spending.items()}
    
    def forecast_cash_flow(self, days: int = 30) -> Dict[str, Any]:
        """Forecast cash flow based on recurring transactions"""
        forecast_date = datetime.now() + timedelta(days=days)
        projected_income = Decimal('0')
        projected_expenses = Decimal('0')
        
        # Get recurring transactions
        recurring_txs = [tx for tx in self.transactions.values() if tx.is_recurring]
        
        for tx in recurring_txs:
            # Simple projection based on frequency
            if tx.recurring_frequency == "monthly":
                occurrences = days // 30
            elif tx.recurring_frequency == "weekly":
                occurrences = days // 7
            elif tx.recurring_frequency == "daily":
                occurrences = days
            else:
                occurrences = 0
            
            if tx.type == TransactionType.INCOME:
                projected_income += tx.amount * occurrences
            elif tx.type in [TransactionType.EXPENSE, TransactionType.PAYMENT]:
                projected_expenses += tx.amount * occurrences
        
        # Get current balance
        current_balance = self.get_total_balance([AccountType.CHECKING, AccountType.SAVINGS])
        
        return {
            'forecast_period_days': days,
            'current_balance': str(current_balance),
            'projected_income': str(projected_income),
            'projected_expenses': str(projected_expenses),
            'projected_net': str(projected_income - projected_expenses),
            'projected_balance': str(current_balance + projected_income - projected_expenses),
            'forecast_date': forecast_date.isoformat()
        }
    
    def sync_plaid_accounts(self, access_token: str) -> List[Account]:
        """Sync accounts from Plaid"""
        if not self.plaid_client:
            logger.error("Plaid client not initialized")
            return []
        
        try:
            # Get accounts from Plaid
            from plaid.models import AccountsGetRequest
            
            request = AccountsGetRequest(access_token=access_token)
            response = self.plaid_client.accounts_get(request)
            
            synced_accounts = []
            
            for plaid_account in response['accounts']:
                # Map Plaid account type to our AccountType
                plaid_type = plaid_account['type'].lower()
                if 'checking' in plaid_type:
                    account_type = AccountType.CHECKING
                elif 'savings' in plaid_type:
                    account_type = AccountType.SAVINGS
                elif 'credit' in plaid_type:
                    account_type = AccountType.CREDIT
                elif 'investment' in plaid_type:
                    account_type = AccountType.INVESTMENT
                else:
                    account_type = AccountType.CHECKING
                
                # Create or update account
                account = self.create_account(
                    name=plaid_account['name'],
                    type=account_type,
                    initial_balance=Decimal(str(plaid_account['balances']['current'])),
                    currency=plaid_account['balances']['iso_currency_code'] or 'USD',
                    institution=plaid_account.get('institution_id')
                )
                
                # Store Plaid account ID in metadata
                account.metadata['plaid_account_id'] = plaid_account['account_id']
                account.metadata['plaid_access_token'] = access_token
                
                synced_accounts.append(account)
            
            self._save_accounts()
            logger.info(f"Synced {len(synced_accounts)} accounts from Plaid")
            return synced_accounts
            
        except Exception as e:
            logger.error(f"Failed to sync Plaid accounts: {e}")
            return []
    
    def sync_plaid_transactions(self, access_token: str, 
                              start_date: Optional[datetime] = None,
                              end_date: Optional[datetime] = None) -> List[Transaction]:
        """Sync transactions from Plaid"""
        if not self.plaid_client:
            logger.error("Plaid client not initialized")
            return []
        
        if start_date is None:
            start_date = datetime.now() - timedelta(days=30)
        if end_date is None:
            end_date = datetime.now()
        
        try:
            from plaid.models import TransactionsGetRequest
            
            request = TransactionsGetRequest(
                access_token=access_token,
                start_date=start_date.date(),
                end_date=end_date.date()
            )
            response = self.plaid_client.transactions_get(request)
            
            synced_transactions = []
            
            for plaid_tx in response['transactions']:
                # Find matching account
                matching_account = None
                for account in self.accounts.values():
                    if account.metadata.get('plaid_account_id') == plaid_tx['account_id']:
                        matching_account = account
                        break
                
                if not matching_account:
                    logger.warning(f"No matching account for Plaid transaction: {plaid_tx['transaction_id']}")
                    continue
                
                # Determine transaction type
                if plaid_tx['amount'] < 0:
                    tx_type = TransactionType.INCOME
                    amount = abs(Decimal(str(plaid_tx['amount'])))
                else:
                    tx_type = TransactionType.EXPENSE
                    amount = Decimal(str(plaid_tx['amount']))
                
                # Map category (simplified mapping)
                category = self._map_plaid_category(plaid_tx.get('category', []))
                
                # Create transaction
                transaction = self.record_transaction(
                    account_id=matching_account.id,
                    amount=amount,
                    type=tx_type,
                    category=category,
                    description=plaid_tx['name'],
                    date=datetime.fromisoformat(plaid_tx['date']),
                    tags=plaid_tx.get('category', [])
                )
                
                # Store Plaid ID in metadata
                transaction.metadata['plaid_transaction_id'] = plaid_tx['transaction_id']
                
                synced_transactions.append(transaction)
            
            logger.info(f"Synced {len(synced_transactions)} transactions from Plaid")
            return synced_transactions
            
        except Exception as e:
            logger.error(f"Failed to sync Plaid transactions: {e}")
            return []
    
    def _map_plaid_category(self, plaid_categories: List[str]) -> FinancialCategory:
        """Map Plaid categories to our FinancialCategory"""
        if not plaid_categories:
            return FinancialCategory.MISCELLANEOUS
        
        # Simple mapping based on keywords
        category_text = ' '.join(plaid_categories).lower()
        
        if any(word in category_text for word in ['legal', 'lawyer', 'attorney']):
            return FinancialCategory.LEGAL
        elif any(word in category_text for word in ['marketing', 'advertising', 'social']):
            return FinancialCategory.MARKETING
        elif any(word in category_text for word in ['payroll', 'salary', 'wages']):
            return FinancialCategory.PAYROLL
        elif any(word in category_text for word in ['software', 'hosting', 'cloud']):
            return FinancialCategory.INFRASTRUCTURE
        elif any(word in category_text for word in ['development', 'contractor']):
            return FinancialCategory.DEVELOPMENT
        else:
            return FinancialCategory.OPERATIONS
    
    def generate_financial_report(self) -> Dict[str, Any]:
        """Generate comprehensive financial report"""
        # Calculate various metrics
        total_assets = self.get_total_balance([AccountType.CHECKING, AccountType.SAVINGS, AccountType.INVESTMENT])
        total_liabilities = self.get_total_balance([AccountType.CREDIT, AccountType.LOAN])
        net_worth = total_assets - total_liabilities
        
        # Cash flow for current month
        cash_flow = self.get_cash_flow()
        
        # Spending by category
        spending = self.get_spending_by_category()
        
        # Forecast
        forecast = self.forecast_cash_flow()
        
        # Compile report
        report = {
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_assets': str(total_assets),
                'total_liabilities': str(total_liabilities),
                'net_worth': str(net_worth),
                'accounts_count': len(self.accounts),
                'transactions_count': len(self.transactions)
            },
            'cash_flow': cash_flow,
            'spending_by_category': spending,
            'forecast': forecast,
            'accounts': [acc.to_dict() for acc in self.accounts.values()],
            'recent_transactions': [
                tx.to_dict() for tx in sorted(
                    self.transactions.values(),
                    key=lambda x: x.date,
                    reverse=True
                )[:10]
            ]
        }
        
        return report
    
    def export_to_csv(self, output_file: str, export_type: str = 'transactions'):
        """Export financial data to CSV"""
        import csv
        
        if export_type == 'transactions':
            with open(output_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Account', 'Type', 'Category', 'Amount', 'Description', 'Tags'])
                
                for tx in sorted(self.transactions.values(), key=lambda x: x.date):
                    account_name = self.accounts.get(tx.account_id, {}).name
                    writer.writerow([
                        tx.date.strftime('%Y-%m-%d'),
                        account_name,
                        tx.type.value,
                        tx.category.value,
                        str(tx.amount),
                        tx.description,
                        ', '.join(tx.tags)
                    ])
        
        elif export_type == 'accounts':
            with open(output_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'Type', 'Balance', 'Currency', 'Institution', 'Last Updated'])
                
                for acc in self.accounts.values():
                    writer.writerow([
                        acc.name,
                        acc.type.value,
                        str(acc.balance),
                        acc.currency,
                        acc.institution or '',
                        acc.last_updated.strftime('%Y-%m-%d %H:%M:%S')
                    ])
        
        logger.info(f"Exported {export_type} to {output_file}")

# Singleton instance
_finance_controller_instance = None

def get_finance_controller() -> FinanceController:
    """Get the singleton FinanceController instance"""
    global _finance_controller_instance
    if _finance_controller_instance is None:
        _finance_controller_instance = FinanceController()
    return _finance_controller_instance

# Test functionality
def main():
    """Test the finance controller"""
    fc = get_finance_controller()
    
    # Create test account
    account = fc.create_account(
        name="MystiConnect Operations",
        type=AccountType.CHECKING,
        initial_balance=10000.00
    )
    
    # Record test transactions
    fc.record_transaction(
        account_id=account.id,
        amount=5000.00,
        type=TransactionType.INCOME,
        category=FinancialCategory.OPERATIONS,
        description="Initial funding"
    )
    
    fc.record_transaction(
        account_id=account.id,
        amount=1500.00,
        type=TransactionType.EXPENSE,
        category=FinancialCategory.DEVELOPMENT,
        description="Developer payment",
        is_recurring=True,
        recurring_frequency="monthly"
    )
    
    # Generate report
    report = fc.generate_financial_report()
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main() 