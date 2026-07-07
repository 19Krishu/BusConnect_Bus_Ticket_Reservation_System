import os
import sys
import django

# Add the current directory to sys.path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bus_Ticket_Reservation.settings')
django.setup()

from BusConnect.models import Bus

def seed():
    # Buses from views.py
    buses_to_add = [
        {'name': 'Gujarat Travels', 'type': 'AC Sleeper (2+1)', 'total_seats': 30, 'operator': 'Gujarat Travels', 'number': 'GJ-01-BT-1001'},
        {'name': 'Patel Travels', 'type': 'Non-AC Sleeper (2+1)', 'total_seats': 30, 'operator': 'Patel Travels', 'number': 'GJ-01-BT-1002'},
        {'name': 'Shreenath Travels', 'type': 'AC Seater (2+2)', 'total_seats': 30, 'operator': 'Shreenath Travels', 'number': 'GJ-01-BT-1003'},
        {'name': 'Eagle Travels', 'type': 'Scania AC Multi-Axle', 'total_seats': 30, 'operator': 'Eagle Travels', 'number': 'GJ-01-BT-1004'},
        {'name': 'Neeta Tours', 'type': 'Volvo AC Sleeper', 'total_seats': 30, 'operator': 'Neeta Tours', 'number': 'GJ-01-BT-1005'},
    ]

    for b in buses_to_add:
        # Determine bus_type based on name in views
        b_type = 'AC'
        if 'Non-AC' in b['type']:
            b_type = 'Non-AC'
        elif 'Sleeper' in b['type']:
            b_type = 'Sleeper'
        elif 'Seater' in b['type']:
            b_type = 'Seater'

        Bus.objects.get_or_create(
            bus_name=b['name'],
            bus_number=b['number'],
            defaults={
                'bus_type': b_type,
                'total_seats': b['total_seats'],
                'operator_name': b['operator']
            }
        )
    print("Seeding complete!")

if __name__ == '__main__':
    seed()
