import os
import django
import sys

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bus_Ticket_Reservation.settings')
django.setup()

from BusConnect.models import Signup, WalletTransaction
from decimal import Decimal

def initialize_wallets():
    users = Signup.objects.all()
    print(f"Initializing wallets for {users.count()} users...")
    
    for user in users:
        # Reset balance to 5000 as requested
        user.wallet_balance = Decimal('5000.00')
        user.save()
        
        # Check if they have an initial credit transaction
        if not WalletTransaction.objects.filter(user=user, description="Initial Wallet Credit").exists():
            WalletTransaction.objects.create(
                user=user,
                amount=Decimal('5000.00'),
                transaction_type='Credit',
                description="Initial Wallet Credit"
            )
            print(f"Created initial credit for {user.name} ({user.email})")
        else:
            print(f"Initial credit already exists for {user.name}")

if __name__ == "__main__":
    initialize_wallets()
