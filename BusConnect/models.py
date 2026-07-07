from django.db import models

# Create your models here.
class Signup(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=100)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    wallet_balance = models.DecimalField(max_digits=10, decimal_places=2, default=5000.00)

    def __str__(self):
        return self.name

class WalletTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('Credit', 'Credit'),
        ('Debit', 'Debit'),
    ]
    user = models.ForeignKey(Signup, on_delete=models.CASCADE, related_name='wallet_transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    description = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.transaction_type} - {self.amount}"

class Booking(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE)
    route = models.ForeignKey('Route', on_delete=models.SET_NULL, null=True, blank=True)
    bus_name = models.CharField(max_length=100)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    journey_date = models.DateField()
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    seats = models.CharField(max_length=100)
    passenger_name = models.CharField(max_length=100)
    passenger_email = models.EmailField(null=True, blank=True)
    passenger_phone = models.CharField(max_length=15, null=True, blank=True)
    passenger_age = models.CharField(max_length=100)
    passenger_gender = models.CharField(max_length=100)
    status = models.CharField(max_length=20, default='Confirmed')
    
    # Razorpay and PNR details
    pnr = models.CharField(max_length=20, null=True, blank=True)
    razorpay_order_id = models.CharField(max_length=100, null=True, blank=True)
    razorpay_payment_id = models.CharField(max_length=100, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.pnr:
            import random
            import string
            self.pnr = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Ticket"
        verbose_name_plural = "Tickets"

    def __str__(self):
        return f"{self.user.name} - {self.bus_name} ({self.journey_date})"

class Bus(models.Model):
    bus_id = models.BigAutoField(primary_key=True)
    bus_name = models.CharField(max_length=100, verbose_name="Bus Name")
    bus_number = models.CharField(max_length=20, verbose_name="Bus Number")
    bus_type = models.CharField(max_length=50, verbose_name="Bus Type")
    total_seats = models.IntegerField(default=60, verbose_name="Total Seats")
    operator_name = models.CharField(max_length=100, verbose_name="Operator Name")

    class Meta:
        verbose_name_plural = "Buses"

    def __str__(self):
        return f"{self.bus_name} ({self.bus_number})"

class Route(models.Model):
    route_id = models.BigAutoField(primary_key=True)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='routes')
    from_city = models.CharField(max_length=100, verbose_name="From City")
    to_city = models.CharField(max_length=100, verbose_name="To City")
    departure_time = models.TimeField(verbose_name="Departure Time")
    arrival_time = models.TimeField(verbose_name="Arrival Time")
    duration = models.CharField(max_length=50, verbose_name="Duration")
    fare = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Fare")

    class Meta:
        verbose_name_plural = "Routes"

    def __str__(self):
        return f"{self.from_city} to {self.to_city} ({self.bus.bus_name})"

class Payment(models.Model):
    payment_id = models.BigAutoField(primary_key=True)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50)
    payment_status = models.CharField(max_length=20, default='Pending')
    transaction_id = models.CharField(max_length=100, null=True, blank=True)
    upi_id = models.CharField(max_length=100, null=True, blank=True)
    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.payment_id} for Booking {self.booking.id} ({self.payment_status})"