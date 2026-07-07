import os
# pyrefly: ignore [missing-import]
import django
import sys

# Add the project root to the sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bus_Ticket_Reservation.settings')
django.setup()

from BusConnect.models import Bus

def seed():
    # Buses from views.py
    buses_to_add = [
        {'name': 'Gujarat Travels', 'type': 'AC Sleeper (2+1)', 'total_seats': 60, 'operator': 'Gujarat Travels', 'number': 'GJ-01-BT-1001'},
        {'name': 'Patel Travels', 'type': 'Non-AC Sleeper (2+1)', 'total_seats': 60, 'operator': 'Patel Travels', 'number': 'GJ-01-BT-1002'},
        {'name': 'Shreenath Travels', 'type': 'AC Seater (2+2)', 'total_seats': 60, 'operator': 'Shreenath Travels', 'number': 'GJ-01-BT-1003'},
        {'name': 'Eagle Travels', 'type': 'Scania AC Multi-Axle', 'total_seats': 60, 'operator': 'Eagle Travels', 'number': 'GJ-01-BT-1004'},
        {'name': 'Neeta Tours', 'type': 'Volvo AC Sleeper', 'total_seats': 60, 'operator': 'Neeta Tours', 'number': 'GJ-01-BT-1005'},
        {'name': 'Shivneri Travels', 'type': 'Volvo AC Seater', 'total_seats': 60, 'operator': 'Shivneri', 'number': 'MH-01-BT-2001'},
        {'name': 'Royal Travels', 'type': 'AC Sleeper', 'total_seats': 60, 'operator': 'Royal', 'number': 'GJ-01-BT-3001'},
        {'name': 'Mahasagar Travels', 'type': 'Non-AC Seater', 'total_seats': 60, 'operator': 'Mahasagar', 'number': 'GJ-01-BT-4001'},
        {'name': 'Pavan Travels', 'type': 'AC Seater', 'total_seats': 60, 'operator': 'Pavan', 'number': 'GJ-01-BT-5001'},
        {'name': 'Deep Travels', 'type': 'Non-AC Sleeper', 'total_seats': 60, 'operator': 'Deep', 'number': 'GJ-01-BT-6001'},
        {'name': 'Ghanshyam Travels', 'type': 'AC Sleeper', 'total_seats': 60, 'operator': 'Ghanshyam', 'number': 'GJ-01-BT-7001'},
        {'name': 'Rishabh Travels', 'type': 'Non-AC Seater', 'total_seats': 60, 'operator': 'Rishabh', 'number': 'GJ-01-BT-8001'},
        {'name': 'Intercity Travels', 'type': 'AC Multi-Axle', 'total_seats': 60, 'operator': 'Intercity', 'number': 'GJ-01-BT-9001'},
        {'name': 'Shrinath Nandu Travels', 'type': 'Volvo Sleeper', 'total_seats': 60, 'operator': 'Shrinath Nandu', 'number': 'GJ-01-BT-1010'},
        {'name': 'Paulo Travels', 'type': 'Mercedes AC Sleeper', 'total_seats': 60, 'operator': 'Paulo', 'number': 'GA-01-BT-1111'},
    ]

    for b in buses_to_add:
        Bus.objects.update_or_create(
            bus_name=b['name'],
            bus_number=b['number'],
            defaults={
                'bus_type': b['type'],
                'total_seats': b['total_seats'],
                'operator_name': b['operator']
            }
        )
    print("Seeding complete!")


if __name__ == '__main__':
    seed()