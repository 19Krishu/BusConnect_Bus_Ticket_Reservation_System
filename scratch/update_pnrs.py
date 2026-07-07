import os
# pyrefly: ignore [missing-import]
import django
import sys

# Add the project root to the sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bus_Ticket_Reservation.settings')
django.setup()

from BusConnect.models import Booking

def update_pnrs():
    bookings = Booking.objects.filter(pnr__isnull=True) | Booking.objects.filter(pnr='')
    count = 0
    for b in bookings:
        b.save() # This triggers our new save logic
        count += 1
    print(f"Successfully updated {count} bookings with PNRs!")

if __name__ == '__main__':
    update_pnrs()
