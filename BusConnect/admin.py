from django.contrib import admin
from .models import Signup, Booking, Bus, Route, Payment, WalletTransaction
from datetime import date

# Register your models here.

class SignupAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'email', 'dob', 'wallet_balance', 'phone', 'password']
admin.site.register(Signup, SignupAdmin)

class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'transaction_type', 'description', 'timestamp']
    list_filter = ['transaction_type', 'timestamp']
    search_fields = ['user__name', 'user__email', 'description']
admin.site.register(WalletTransaction, WalletTransactionAdmin)

class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'pnr', 'user', 'passenger_name', 'bus_name', 'source', 'destination', 'journey_date', 'status']
    list_filter = ['status', 'journey_date']
    search_fields = ['pnr', 'bus_name', 'source', 'destination', 'user__name', 'user__email']

admin.site.register(Booking, BookingAdmin)

class BusAdmin(admin.ModelAdmin):
    list_display = ['bus_id', 'bus_name', 'bus_number', 'bus_type', 'total_seats', 'available_seats', 'operator_name']
    search_fields = ['bus_name', 'bus_number', 'operator_name']
    list_filter = ['bus_type']

    def available_seats(self, obj):
        # Calculate total available seats by subtracting active bookings for upcoming/today's trips
        today = date.today()
        bookings = Booking.objects.filter(
            bus_name=obj.bus_name,
            journey_date__gte=today
        ).exclude(status='Cancelled')
        
        booked_count = 0
        for b in bookings:
            if b.seats:
                seats = [s.strip() for s in b.seats.split(',') if s.strip()]
                booked_count += len(seats)
                
        return max(0, (obj.total_seats or 0) - booked_count)
    
    available_seats.short_description = 'Available Seats'

admin.site.register(Bus, BusAdmin)

class RouteAdmin(admin.ModelAdmin):
    list_display = ['route_id', 'bus', 'from_city', 'to_city', 'departure_time', 'arrival_time', 'fare']
    search_fields = ['from_city', 'to_city', 'bus__bus_name']
    list_filter = ['from_city', 'to_city']

admin.site.register(Route, RouteAdmin)

class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_id', 'booking', 'amount', 'payment_method', 'payment_status', 'transaction_id', 'upi_id', 'payment_date']
    list_filter = ['payment_method', 'payment_status', 'payment_date']
    search_fields = ['booking__id', 'transaction_id', 'upi_id']

admin.site.register(Payment, PaymentAdmin)
