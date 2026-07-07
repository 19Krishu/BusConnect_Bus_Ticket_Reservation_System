from django.test import TestCase
from .models import Signup, Booking
from datetime import date, time

class BookingModelTest(TestCase):
    def setUp(self):
        self.user = Signup.objects.create(
            name="Test User",
            email="test@example.com",
            phone="1234567890",
            password="password123"
        )

    def test_booking_creation(self):
        booking = Booking.objects.create(
            user=self.user,
            bus_name="Test Bus",
            source="Source",
            destination="Destination",
            journey_date=date.today(),
            departure_time=time(10, 0),
            arrival_time=time(15, 0),
            price=500.00,
            seats="L1, L2",
            passenger_name="John Doe",
            passenger_age=30,
            passenger_gender="Male"
        )
        self.assertEqual(booking.bus_name, "Test Bus")
        self.assertEqual(booking.user.name, "Test User")
        self.assertEqual(str(booking), f"Test User - Test Bus ({date.today()})")
