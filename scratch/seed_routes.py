import os
import django
import sys
import random
from datetime import time, datetime, timedelta

# Add the project root to the sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bus_Ticket_Reservation.settings')
django.setup()

from BusConnect.models import Bus, Route

import hashlib

def get_distance(city1, city2):
    route = tuple(sorted([city1, city2]))
    h = int(hashlib.md5(f"{route[0]}-{route[1]}".encode()).hexdigest(), 16)
    return 45 + (h % 500)

def seed_routes():
    Route.objects.all().delete()
    print("Deleted all existing routes.")
    buses = Bus.objects.all()
    if not buses.exists():
        print("No buses found. Please run seed_buses.py first.")
        return

    # Major cities to ensure high coverage
    cities = ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Gandhinagar', 'Anand', 'Bhavnagar', 'Jamnagar', 'Junagadh', 'Mehsana']
    
    print(f"Seeding routes for {len(buses)} buses across {len(cities)} cities...")
    
    routes_created = 0
    # For each pair of major cities, try to assign multiple buses
    for i in range(len(cities)):
        for j in range(len(cities)):
            if i == j: continue
            
            from_city = cities[i]
            to_city = cities[j]
            distance = get_distance(from_city, to_city)
            
            # Assign 10-12 random buses to this specific route
            selected_buses = random.sample(list(buses), min(len(buses), random.randint(10, 12)))
            
            for bus in selected_buses:
                # Random departure time
                dep_h = random.randint(5, 23)
                dep_m = random.choice([0, 15, 30, 45])
                
                # Duration based on distance (avg 50 km/h) + some random variation
                base_duration_h = distance / 50.0
                actual_duration_h = base_duration_h * random.uniform(0.9, 1.2)
                
                dur_h = int(actual_duration_h)
                dur_m = int((actual_duration_h - dur_h) * 60)
                # Round to nearest 5 mins
                dur_m = (dur_m // 5) * 5
                
                duration_str = f"{dur_h}h {dur_m:02d}m"
                
                # Calculate arrival time
                dep_dt = datetime.combine(datetime.today(), time(dep_h, dep_m))
                arr_dt = dep_dt + timedelta(hours=dur_h, minutes=dur_m)
                
                # Fare based on distance (₹2.5 to ₹4.5 per km depending on AC/Type)
                rate = 2.5 if bus.bus_type == 'Non-AC' else 4.0
                rate *= random.uniform(0.9, 1.1) # Add some variation
                fare = int(distance * rate)
                
                Route.objects.create(
                    bus=bus,
                    from_city=from_city,
                    to_city=to_city,
                    departure_time=time(dep_h, dep_m),
                    arrival_time=arr_dt.time(),
                    duration=duration_str,
                    fare=fare
                )
                routes_created += 1
    
    print(f"Successfully seeded {routes_created} routes!")

if __name__ == '__main__':
    seed_routes()
