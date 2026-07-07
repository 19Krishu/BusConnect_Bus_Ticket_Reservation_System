from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib import messages
from .models import Signup, Booking, Bus, Route, Payment, WalletTransaction
import json
from datetime import datetime, timedelta
import hashlib
import razorpay
import random
import string
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from decimal import Decimal
# ----------index.html----------
def index(request):
    # Comprehensive list of Gujarat destinations
    cities = sorted([
        'Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Jamnagar', 'Junagadh', 
        'Gandhinagar', 'Nadiad', 'Anand', 'Morvi', 'Mehsana', 'Surendranagar', 'Gandhidham', 
        'Veraval', 'Bharuch', 'Porbandar', 'Palanpur', 'Valsad', 'Vapi', 'Gondal', 'Bhuj', 
        'Ankleshwar', 'Amreli', 'Patan', 'Jetpur', 'Somnath', 'Dwarka', 'Ambaji', 'Saputara', 
        'Gir National Park', 'Statue of Unity (Kevadia)', 'Mundra', 'Dahod', 'Una', 'Mandvi', 
        'Sasan Gir', 'Chotila', 'Pavagadh', 'Modhera', 'Champaner', 'Lothal', 'Dholavira'
    ])
    today = datetime.now().date().strftime('%Y-%m-%d')
    return render(request, 'index.html', {'cities': cities, 'today': today})

# Create your views here.
# ----------search_buses----------
def search_buses(request):
    if request.method == 'GET':
        from_city = request.GET.get('from')
        to_city = request.GET.get('to')
        journey_date = request.GET.get('journey_date')
        return_date = request.GET.get('return_date')

        if not from_city or not to_city or not journey_date:
            return redirect('index')

        if from_city == to_city:
            cities = sorted([
                'Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Jamnagar', 'Junagadh', 
                'Gandhinagar', 'Nadiad', 'Anand', 'Morvi', 'Mehsana', 'Surendranagar', 'Gandhidham', 
                'Veraval', 'Bharuch', 'Porbandar', 'Palanpur', 'Valsad', 'Vapi', 'Gondal', 'Bhuj', 
                'Ankleshwar', 'Amreli', 'Patan', 'Jetpur', 'Somnath', 'Dwarka', 'Ambaji', 'Saputara', 
                'Gir National Park', 'Statue of Unity (Kevadia)', 'Mundra', 'Dahod', 'Una', 'Mandvi', 
                'Sasan Gir', 'Chotila', 'Pavagadh', 'Modhera', 'Champaner', 'Lothal', 'Dholavira'
            ])
            return render(request, 'index.html', {
                'error': 'Source and destination cannot be the same',
                'cities': cities
            })

        # Parse journey date for database query
        parsed_date = None
        for fmt in ('%Y-%m-%d', '%b. %d, %Y', '%B %d, %Y', '%m/%d/%Y'):
            try:
                parsed_date = datetime.strptime(journey_date, fmt).date()
                break
            except (ValueError, TypeError):
                continue
        
        if not parsed_date:
            parsed_date = datetime.now().date()

        # Dynamically calculate distance and times for the route
        route = tuple(sorted([from_city, to_city]))
        h = int(hashlib.md5(f"{route[0]}-{route[1]}".encode()).hexdigest(), 16)
        distance = 45 + (h % 500) # distance between 45km and 545km
        
        # Average bus speed 50 km/hr
        duration_hours = distance / 50.0

        def format_duration(hours):
            h = int(hours)
            m = int((hours - h) * 60)
            return f"{h}h {m}m"

        def calculate_arr_time(dep_time_str, duration_h):
            dep_dt = datetime.strptime(dep_time_str, '%I:%M %p')
            arr_dt = dep_dt + timedelta(hours=duration_h)
            return arr_dt.strftime('%I:%M %p')

        # Fetch matching routes from the database
        matching_routes = Route.objects.filter(
            from_city__icontains=from_city, 
            to_city__icontains=to_city
        )
        
        raw_buses = []
        for r in matching_routes:
            raw_buses.append({
                'id': r.bus.bus_id,
                'route_id': r.route_id,
                'name': r.bus.bus_name,
                'type': r.bus.bus_type,
                'dep_time': r.departure_time.strftime('%I:%M %p'),
                'arr_time': r.arrival_time.strftime('%I:%M %p'),
                'duration': r.duration,
                'price': float(r.fare),
                'distance': distance,
                'total_seats': r.bus.total_seats,
                'rating': round(random.uniform(4.0, 4.9), 1)
            })

        # Supplement with more buses if we have less than 10 results
        if len(raw_buses) < 10:
            existing_bus_ids = [b['id'] for b in raw_buses]
            db_buses = Bus.objects.exclude(bus_id__in=existing_bus_ids)
            
            times = [
                '05:30 AM', '07:15 AM', '08:45 AM', '10:15 AM', '11:30 AM', 
                '01:45 PM', '03:30 PM', '05:15 PM', '07:00 PM', '08:45 PM', 
                '10:30 PM', '11:45 PM'
            ]
            
            needed = 10 - len(raw_buses)
            for index, db_bus in enumerate(db_buses):
                if index >= needed: break
                
                dep_time = times[index % len(times)]
                
                # Fare based on distance (consistent with seeding)
                rate = 2.5 if db_bus.bus_type == 'Non-AC' else 4.0
                rate *= (1.0 + (index % 3) * 0.1) # Add some variation
                fare = int(distance * rate)
                
                raw_buses.append({
                    'id': db_bus.bus_id,
                    'route_id': None,
                    'name': db_bus.bus_name,
                    'type': db_bus.bus_type,
                    'dep_time': dep_time,
                    'arr_time': calculate_arr_time(dep_time, duration_hours),
                    'duration': format_duration(duration_hours),
                    'price': fare,
                    'distance': distance,
                    'total_seats': db_bus.total_seats,
                    'rating': round(random.uniform(4.0, 4.9), 1)
                })

        buses = []
        for bus in raw_buses:
            # Filter bookings for this specific bus and journey date
            # We use 'Confirmed' status but also include those without status set yet
            bookings = Booking.objects.filter(
                bus_name=bus['name'], 
                journey_date=parsed_date
            ).exclude(status='Cancelled')
            
            booked_seats_list = []
            for b in bookings:
                if b.seats:
                    # Clean the seat strings and split
                    seats_in_booking = [s.strip() for s in b.seats.split(',') if s.strip()]
                    booked_seats_list.extend(seats_in_booking)
            
            # Remove duplicates just in case
            booked_seats_list = list(set(booked_seats_list))
            
            bus['booked_seats'] = booked_seats_list
            bus['available_seats'] = max(0, bus['total_seats'] - len(booked_seats_list))
            buses.append(bus)

        user_email = request.session.get('login')
        user_obj = None
        if user_email:
            try:
                user_obj = Signup.objects.get(email=user_email)
            except Signup.DoesNotExist:
                pass

        context = {
            'from_city': from_city,
            'to_city': to_city,
            'journey_date': journey_date,
            'return_date': return_date,
            'buses': buses,
            'distance': distance,
            'user_obj': user_obj
        }
        return render(request, 'search_results.html', context)
    
    return redirect('index')

# ----------payment_page----------
def payment_page(request):
    if request.method == 'POST':
        if 'login' not in request.session:
            return redirect('login')
            
        # Extract data from the POST request
        context = {
            'bus_name': request.POST.get('bus_name'),
            'from_city': request.POST.get('from_city'),
            'to_city': request.POST.get('to_city'),
            'journey_date': request.POST.get('journey_date'),
            'dep_time': request.POST.get('dep_time'),
            'arr_time': request.POST.get('arr_time'),
            'price': request.POST.get('price'),
            'route_id': request.POST.get('route_id'),
            'selected_seats': request.POST.get('selected_seats'),
            'passenger_name': request.POST.get('passenger_name'),
            'passenger_email': request.POST.get('passenger_email'),
            'passenger_phone': request.POST.get('passenger_phone'),
            'passenger_age': request.POST.get('passenger_age'),
            'passenger_gender': request.POST.get('passenger_gender'),
        }
        
        user_email = request.session.get('login')
        user_obj = None
        if user_email:
            try:
                user_obj = Signup.objects.get(email=user_email)
            except Signup.DoesNotExist:
                pass
        
        context['user_obj'] = user_obj
        
        # Calculate subtotal based on number of seats and price
        try:
            seats_count = len(context['selected_seats'].split(',')) if context['selected_seats'] else 0
            price_per_seat = float(context['price']) if context['price'] else 0.0
            total_payable = int(seats_count * price_per_seat)
        except (ValueError, TypeError):
            total_payable = 0
            
        context['total_payable'] = total_payable
        
        return render(request, 'payment.html', context)
    
    return redirect('search_buses')

# ----------book_seat----------
def book_seat(request):
    if request.method == 'POST':
        if 'login' not in request.session:
            return redirect('login')
        
        user_email = request.session['login']
        try:
            user = Signup.objects.get(email=user_email)
        except Signup.DoesNotExist:
            return redirect('logout')
        
        bus_name = request.POST.get('bus_name')
        from_city = request.POST.get('from_city')
        to_city = request.POST.get('to_city')
        journey_date = request.POST.get('journey_date')
        dep_time = request.POST.get('dep_time')
        arr_time = request.POST.get('arr_time')
        price = request.POST.get('price')
        seats = request.POST.get('selected_seats')
        p_name = request.POST.get('passenger_name')
        p_email = request.POST.get('passenger_email')
        p_phone = request.POST.get('passenger_phone')
        p_age = request.POST.get('passenger_age')
        p_gender = request.POST.get('passenger_gender')
        route_id = request.POST.get('route_id')

        # Calculate total price
        try:
            unit_price = float(price) if price else 0.0
            seat_list = [s.strip() for s in seats.split(',') if s.strip()]
            num_seats = len(seat_list)
            price = unit_price * num_seats
        except (ValueError, TypeError):
            price = 0.0

        # Convert 12h time to 24h for storage
        try:
            dep_obj = datetime.strptime(dep_time, "%I:%M %p").time()
            arr_obj = datetime.strptime(arr_time, "%I:%M %p").time()
        except (ValueError, TypeError):
            from datetime import time
            dep_obj = time(0, 0)
            arr_obj = time(0, 0)

        # Parse journey date
        parsed_date = None
        for fmt in ('%Y-%m-%d', '%b. %d, %Y', '%B %d, %Y', '%m/%d/%Y'):
            try:
                parsed_date = datetime.strptime(journey_date, fmt).date()
                break
            except (ValueError, TypeError):
                continue
        
        if not parsed_date:
            parsed_date = datetime.now().date()

        # Fetch route object
        route_obj = None
        if route_id and route_id != 'None':
            try:
                route_obj = Route.objects.get(route_id=route_id)
            except Route.DoesNotExist:
                pass

        booking = Booking.objects.create(
            user=user,
            route=route_obj,
            bus_name=bus_name,
            source=from_city,
            destination=to_city,
            journey_date=parsed_date,
            departure_time=dep_obj,
            arrival_time=arr_obj,
            price=price,
            seats=seats,
            passenger_name=p_name,
            passenger_email=p_email,
            passenger_phone=p_phone,
            passenger_age=p_age,
            passenger_gender=p_gender
        )

        # Create Payment Record
        Payment.objects.create(
            booking=booking,
            amount=price,
            payment_method='Cash / Pay at Bus',
            payment_status='Pending',
            upi_id=request.POST.get('upi_id') # Capture UPI ID if entered
        )

        # Send Confirmation Email
        subject = f'Bus Booking Confirmed - {bus_name}'
        
        # HTML Context
        context = {
            'user_name': user.name,
            'bus_name': bus_name,
            'source': from_city,
            'destination': to_city,
            'journey_date': journey_date,
            'dep_time': dep_time,
            'seats': seats,
            'passenger_name': p_name,
            'passenger_email': p_email,
            'passenger_phone': p_phone,
            'price': price,
            'pnr': 'N/A' # Default for direct booking if not generated
        }
        
        html_message = render_to_string('emails/booking_confirmation.html', context)
        email_from = settings.EMAIL_HOST_USER
        recipient_list = [user.email]
        if p_email and p_email not in recipient_list:
            recipient_list.append(p_email)
        if email_from not in recipient_list:
            recipient_list.append(email_from)
        
        try:
            sent = send_mail(subject, '', email_from, recipient_list, html_message=html_message)
            if sent:
                print(f"[SUCCESS] EMAIL SUCCESS: Booking confirmation sent to {user.email}")
            else:
                print(f"[FAILURE] EMAIL FAILURE: Email accepted but not sent to {user.email}")
        except Exception as e:
            print(f"[WARNING] EMAIL ERROR: Failed to send booking confirmation to {user.email}. Error: {e}")

        return render(request, 'booking_success.html', {'booking': booking})

# ----------razorpay integration----------
@csrf_exempt
def create_razorpay_order(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            amount = float(data.get("amount", 0)) * 100  # Razorpay expects amount in paise
            
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            
            order_data = {
                "amount": int(amount),
                "currency": "INR",
                "payment_capture": "1"
            }
            order = client.order.create(data=order_data)
            
            return JsonResponse({
                "success": True,
                "order_id": order["id"],
                "amount": order["amount"],
                "currency": order["currency"],
                "key_id": settings.RAZORPAY_KEY_ID
            })
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})
    return JsonResponse({"success": False, "error": "Invalid request method"})

@csrf_exempt
def verify_payment(request):
    if request.method == "POST":
        razorpay_payment_id = request.POST.get("razorpay_payment_id")
        razorpay_order_id = request.POST.get("razorpay_order_id")
        razorpay_signature = request.POST.get("razorpay_signature")
        payment_method = request.POST.get("payment_method")
        wallet_used = float(request.POST.get('wallet_used', 0))

        # Get user
        user_email = request.session.get('login')
        if not user_email:
            return redirect('login')
            
        try:
            user = Signup.objects.get(email=user_email)
        except Signup.DoesNotExist:
            return redirect('login')

        # 1. Payment Verification
        # If it's a full wallet payment (final amount was 0), no razorpay IDs will be present
        if payment_method == "wallet" and not razorpay_payment_id:
            # We trust the wallet_used value from the frontend for this demo, 
            # but in production we should recalculate it on backend
            pass
        else:
            # Razorpay verification for online payments (including partial wallet)
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            try:
                params_dict = {
                    "razorpay_order_id": razorpay_order_id,
                    "razorpay_payment_id": razorpay_payment_id,
                    "razorpay_signature": razorpay_signature
                }
                client.utility.verify_payment_signature(params_dict)
            except Exception as e:
                messages.error(request, f"Payment verification failed: {str(e)}")
                return redirect('payment_page') # Redirect back to payment page if it fails

        # 2. Process Booking Data
        bus_name = request.POST.get('bus_name')
        from_city = request.POST.get('from_city')
        to_city = request.POST.get('to_city')
        journey_date = request.POST.get('journey_date')
        dep_time = request.POST.get('dep_time')
        arr_time = request.POST.get('arr_time')
        price_val = request.POST.get('price')
        seats = request.POST.get('selected_seats')
        p_name = request.POST.get('passenger_name')
        p_email = request.POST.get('passenger_email')
        p_phone = request.POST.get('passenger_phone')
        p_age = request.POST.get('passenger_age')
        p_gender = request.POST.get('passenger_gender')
        route_id = request.POST.get('route_id')

        # Calculate total price
        try:
            unit_price = float(price_val) if price_val else 0.0
            seat_list = [s.strip() for s in seats.split(',') if s.strip()]
            num_seats = len(seat_list)
            total_price = unit_price * num_seats
        except (ValueError, TypeError):
            total_price = 0.0

        # Time Conversion
        try:
            dep_obj = datetime.strptime(dep_time, "%I:%M %p").time()
            arr_obj = datetime.strptime(arr_time, "%I:%M %p").time()
        except (ValueError, TypeError):
            from datetime import time as dt_time
            dep_obj = dt_time(0, 0)
            arr_obj = dt_time(0, 0)

        # Date Parsing
        parsed_date = None
        for fmt in ('%Y-%m-%d', '%b. %d, %Y', '%B %d, %Y', '%m/%d/%Y'):
            try:
                parsed_date = datetime.strptime(journey_date, fmt).date()
                break
            except (ValueError, TypeError):
                continue
        
        if not parsed_date:
            parsed_date = datetime.now().date()
            
        # Generate PNR
        pnr = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

        # Fetch route object
        route_obj = None
        if route_id and route_id != 'None':
            try:
                route_obj = Route.objects.get(route_id=route_id)
            except Route.DoesNotExist:
                pass

        # 3. Create Booking Record
        booking = Booking.objects.create(
            user=user,
            route=route_obj,
            bus_name=bus_name,
            source=from_city,
            destination=to_city,
            journey_date=parsed_date,
            departure_time=dep_obj,
            arrival_time=arr_obj,
            price=total_price,
            seats=seats,
            passenger_name=p_name,
            passenger_email=p_email,
            passenger_phone=p_phone,
            passenger_age=p_age,
            passenger_gender=p_gender,
            pnr=pnr,
            razorpay_order_id=razorpay_order_id,
            razorpay_payment_id=razorpay_payment_id
        )

        # 4. Wallet Deduction (if used)
        if wallet_used > 0:
            user.wallet_balance -= Decimal(wallet_used)
            user.save()
            
            # Create Wallet Transaction History record
            WalletTransaction.objects.create(
                user=user,
                amount=Decimal(wallet_used),
                transaction_type='Debit',
                description=f"Payment for booking {pnr} ({bus_name})"
            )
            print(f"[INFO] WALLET DEDUCTION: ₹{wallet_used} deducted from {user.email}. New balance: ₹{user.wallet_balance}")

        # 5. Create Payment Record
        display_method = 'Online (Razorpay)'
        if payment_method == 'wallet':
            if wallet_used >= total_price:
                display_method = 'Wallet'
            else:
                display_method = 'Wallet + Online'
        
        Payment.objects.create(
            booking=booking,
            amount=total_price,
            payment_method=display_method,
            payment_status='Success',
            transaction_id=razorpay_payment_id or f"WLT-{pnr}",
            upi_id=request.POST.get('upi_id')
        )

        # 6. Send Confirmation Email
        subject = f'Bus Booking Confirmed - {bus_name} (PNR: {pnr})'
        email_context = {
            'user_name': user.name,
            'bus_name': bus_name,
            'source': from_city,
            'destination': to_city,
            'journey_date': journey_date,
            'dep_time': dep_time,
            'seats': seats,
            'passenger_name': p_name,
            'passenger_email': p_email,
            'passenger_phone': p_phone,
            'price': total_price,
            'pnr': pnr
        }
        
        try:
            html_message = render_to_string('emails/booking_confirmation.html', email_context)
            email_from = settings.EMAIL_HOST_USER
            recipient_list = [user.email]
            if p_email and p_email not in recipient_list:
                recipient_list.append(p_email)
            
            send_mail(subject, '', email_from, recipient_list, html_message=html_message)
            print(f"[SUCCESS] EMAIL SUCCESS: Confirmation for {pnr} sent to {recipient_list}")
        except Exception as e:
            print(f"[WARNING] EMAIL ERROR: {e}")

        return render(request, 'booking_success.html', {'booking': booking})
    
    return redirect('index')

# ----------my_bookings----------
def my_bookings(request):
    if 'login' not in request.session:
        return redirect('login')
    
    user_email = request.session['login']
    try:
        user = Signup.objects.get(email=user_email)
    except Signup.DoesNotExist:
        return redirect('logout')
    
    # Hide cancelled bookings older than 7 days from the frontend view
    # We don't delete them from the backend (DB), just exclude them from the queryset
    seven_days_ago = datetime.now() - timedelta(days=7)
    
    # Filter for visible bookings and exclude old cancelled ones
    bookings = Booking.objects.filter(
        user=user, 
        is_visible=True
    ).exclude(
        status='Cancelled', 
        created_at__lt=seven_days_ago
    ).order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'today': datetime.now().date(),
        'user_obj': user
    }
    return render(request, 'my_bookings.html', context)

def remove_booking(request, booking_id):
    if 'login' not in request.session:
        return redirect('login')
    
    try:
        user = Signup.objects.get(email=request.session['login'])
        booking = Booking.objects.get(id=booking_id, user=user)
        
        if booking.status == 'Cancelled':
            # Instead of deleting from backend, we just hide it from the frontend
            booking.is_visible = False
            booking.save()
            messages.success(request, 'Cancelled booking record has been removed from your view.')
        else:
            messages.error(request, 'Only cancelled bookings can be removed from view.')
            
    except (Signup.DoesNotExist, Booking.DoesNotExist):
        messages.error(request, 'Booking not found.')
        
    return redirect('my_bookings')

# ----------tickets----------
def tickets(request):
    if 'login' not in request.session:
        return redirect('login')
    
    user_email = request.session['login']
    try:
        user = Signup.objects.get(email=user_email)
    except Signup.DoesNotExist:
        return redirect('logout')
        
    # Fetch confirmed and visible bookings for the user
    bookings = Booking.objects.filter(user=user, status='Confirmed', is_visible=True).order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'user_obj': user
    }
    return render(request, 'tickets.html', context)

def wallet_history(request):
    if 'login' not in request.session:
        return redirect('login')
        
    user_email = request.session['login']
    try:
        user = Signup.objects.get(email=user_email)
    except Signup.DoesNotExist:
        return redirect('logout')
        
    transactions = WalletTransaction.objects.filter(user=user).order_by('-timestamp')
    
    return render(request, 'wallet_history.html', {'user_obj': user, 'transactions': transactions})

# ----------support----------
def support(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        sender_email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        context = {
            'full_name': full_name,
            'email': sender_email,
            'subject': subject,
            'message': message,
        }
        
        # 1. Prepare Admin Notification Email (HTML)
        admin_html_content = render_to_string('emails/admin_support_notification.html', context)
        admin_subject = f"Support Inquiry: {subject}"
        admin_email = settings.EMAIL_HOST_USER # Recipient Admin
        
        # 2. Prepare User Confirmation Email (HTML)
        user_html_content = render_to_string('emails/support_confirmation.html', context)
        user_subject = "We've received your inquiry - BusConnect Support"
        
        try:
            # Send to Admin
            send_mail(
                admin_subject,
                f"New support message from {full_name} ({sender_email}):\n\n{message}", # Plain text fallback
                settings.EMAIL_HOST_USER,
                [admin_email],
                html_message=admin_html_content,
                fail_silently=False,
            )
            
            # Send to User (Confirmation)
            send_mail(
                user_subject,
                "Thank you for contacting BusConnect. We have received your inquiry.", # Plain text fallback
                settings.EMAIL_HOST_USER,
                [sender_email],
                html_message=user_html_content,
                fail_silently=False,
            )
            
            # Console Logging for Verification
            print("\n" + "="*50)
            print("[INFO] EMAIL PROCESS TRIGGERED")
            print(f"[SUCCESS] Admin Notified: {admin_email}")
            print(f"[SUCCESS] User Confirmed: {sender_email}")
            print(f"📁 Templates Used: admin_support_notification.html, support_confirmation.html")
            print("="*50 + "\n")
            
            messages.success(request, "Your message has been sent successfully. We've emailed you a confirmation!")
        except Exception as e:
            print(f"[WARNING] SUPPORT EMAIL ERROR: {e}")
            messages.error(request, "Something went wrong. Please try again later or call us directly.")
            
        return redirect('support')

    return render(request, 'support.html')

# ----------update_booking----------
def update_booking(request, booking_id):
    if 'login' not in request.session:
        return redirect('login')
    
    try:
        user = Signup.objects.get(email=request.session['login'])
        booking = Booking.objects.get(id=booking_id, user=user)
    except (Signup.DoesNotExist, Booking.DoesNotExist):
        return redirect('my_bookings')
        
    if booking.status == 'Cancelled':
        return redirect('my_bookings')
        
    # Get currently booked seats for this bus and date
    other_bookings = Booking.objects.filter(
        bus_name=booking.bus_name, 
        journey_date=booking.journey_date
    ).exclude(id=booking.id).exclude(status='Cancelled')
    
    booked_seats_list = []
    for b in other_bookings:
        if b.seats:
            seats_in_booking = [s.strip() for s in b.seats.split(',') if s.strip()]
            booked_seats_list.extend(seats_in_booking)
    booked_seats_list = list(set(booked_seats_list))
    
    # Store original seat count for validation
    original_seat_count = len([s.strip() for s in booking.seats.split(',') if s.strip()]) if booking.seats else 0

    if request.method == 'POST':
        try:
            new_seats = request.POST.get('selected_seats')
            if new_seats:
                new_seat_list = [s.strip() for s in new_seats.split(',') if s.strip()]
                # Validate seat count remains the same
                if len(new_seat_list) == original_seat_count:
                    booking.seats = new_seats
            
            booking.passenger_name = request.POST.get('passenger_name')
            booking.passenger_email = request.POST.get('passenger_email')
            booking.passenger_phone = request.POST.get('passenger_phone')
            booking.passenger_age = int(request.POST.get('passenger_age'))
            booking.passenger_gender = request.POST.get('passenger_gender')
            booking.save()
        except (ValueError, TypeError):
            pass
        return redirect('my_bookings')
        
    context = {
        'booking': booking,
        'booked_seats': booked_seats_list,
        'original_seat_count': original_seat_count
    }
    return render(request, 'update_booking.html', context)

# ----------cancel_booking----------
def cancel_booking(request, booking_id):
    if 'login' not in request.session:
        return redirect('login')
        
    try:
        user = Signup.objects.get(email=request.session['login'])
        booking = Booking.objects.get(id=booking_id, user=user)
        
        if booking.status == 'Cancelled':
            messages.info(request, 'This booking has already been cancelled.')
            return redirect('my_bookings')
            
        bus_name = booking.bus_name
        pnr = booking.pnr if hasattr(booking, 'pnr') and booking.pnr else 'N/A'
        
        # 1. Process Refund if wallet was used
        # Find the debit transaction associated with this booking's PNR
        transaction = WalletTransaction.objects.filter(
            user=user, 
            transaction_type='Debit', 
            description__contains=pnr
        ).first()
        
        refund_processed = False
        if transaction:
            refund_amount = transaction.amount
            user.wallet_balance += refund_amount
            user.save()
            
            # Create refund transaction record
            WalletTransaction.objects.create(
                user=user,
                amount=refund_amount,
                transaction_type='Credit',
                description=f"Refund for cancelled booking {pnr} ({bus_name})"
            )
            refund_processed = True
            print(f"[INFO] REFUND SUCCESS: {refund_amount} refunded to {user.email} for PNR {pnr}")

        # 2. Send Cancellation Email
        subject = f'Booking Cancelled - {bus_name}'
        context = {
            'user_name': user.name,
            'bus_name': bus_name,
            'source': booking.source,
            'destination': booking.destination,
            'journey_date': booking.journey_date,
            'seats': booking.seats,
            'passenger_name': booking.passenger_name,
            'passenger_email': booking.passenger_email,
            'pnr': pnr,
            'refund_amount': transaction.amount if transaction else 0
        }
        
        try:
            html_message = render_to_string('emails/booking_cancellation.html', context)
            email_from = settings.EMAIL_HOST_USER
            recipient_list = [user.email]
            if booking.passenger_email and booking.passenger_email not in recipient_list:
                recipient_list.append(booking.passenger_email)
            if email_from not in recipient_list:
                recipient_list.append(email_from)
            
            send_mail(subject, '', email_from, recipient_list, html_message=html_message)
        except Exception as e:
            print(f"[WARNING] EMAIL ERROR: {e}")

        # 3. Update Booking Status
        booking.status = 'Cancelled'
        booking.save()
        
        if refund_processed:
            messages.success(request, f'Your booking for "{bus_name}" has been cancelled and {refund_amount} has been refunded to your wallet.')
        else:
            messages.success(request, f'Your booking for "{bus_name}" has been successfully cancelled.')
            
    except (Signup.DoesNotExist, Booking.DoesNotExist):
        messages.error(request, 'Booking not found or you do not have permission to cancel it.')
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}')
        
    return redirect('my_bookings')

# ----------login.html----------
def login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user = Signup.objects.get(email=email, password=password)
            request.session['login'] = user.email
            request.session['user_name'] = user.name
            return redirect('index')
        except Signup.DoesNotExist:
            return render(request, 'login.html', {'error': 'Invalid email or password'})

    return render(request, 'login.html')

# ----------logout----------
def logout(request):
    request.session.flush()
    return redirect('index')

# ----------signup.html----------
def signup(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        dob_str = request.POST.get('dob')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        # Password match check
        if password != confirm_password:
            return render(request, 'signup.html', {'error': 'Passwords do not match'})

        # Email already exists check
        if Signup.objects.filter(email=email).exists():
            return render(request, 'signup.html', {'error': 'Email already registered'})

        # Age validation (min 18)
        dob = None
        if dob_str:
            try:
                dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
                today = datetime.now().date()
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                if age < 18:
                    return render(request, 'signup.html', {
                        'error': 'You must be at least 18 years old to create an account'
                    })
            except (ValueError, TypeError):
                return render(request, 'signup.html', {'error': 'Invalid date of birth format'})

        # Password complexity check
        if len(password) < 8 or \
           not any(c.isupper() for c in password) or \
           not any(c.islower() for c in password) or \
           not any(c.isdigit() for c in password) or \
           not any(not c.isalnum() for c in password):
            return render(request, 'signup.html', {
                'error': 'Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one number, and one special character.'
            })

        # Save data
        user = Signup(
            name=name,
            email=email,
            phone=phone,
            dob=dob,
            password=password
        )
        user.save()

        return redirect('login')  # redirect to login page

    return render(request, 'signup.html')

# ----------forgot password----------
def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get('email')

        if Signup.objects.filter(email=email).exists():
            # Send reset email
            reset_link = f"http://127.0.0.1:8000/reset-password/{email}/"
            
            context = {'reset_link': reset_link}
            html_message = render_to_string('emails/forgot_password_email.html', context)
            
            try:
                sent = send_mail(
                    'Reset Your Password',
                    '', # No plain text message
                    settings.EMAIL_HOST_USER, # From email
                    [email],               # To email
                    fail_silently=False,
                    html_message=html_message
                )
                if sent:
                    print(f"[SUCCESS] EMAIL SUCCESS: Password reset link sent to {email}")
                else:
                    print(f"[FAILURE] EMAIL FAILURE: Password reset email accepted but not sent to {email}")
            except Exception as e:
                print(f"[WARNING] EMAIL ERROR: Failed to send password reset email to {email}. Error: {e}")

        # Always show success message (security: don't reveal if email exists)
        return render(request, 'forgot_password.html', {'success': True})

    return render(request, 'forgot_password.html')

# ----------reset password----------
def reset_password(request, email):
    # Verify user exists
    try:
        user = Signup.objects.get(email=email)
    except Signup.DoesNotExist:
        return redirect('login')
        
    if request.method == "POST":
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')
        
        if password != confirm_password:
            return render(request, 'reset_password.html', {'error': 'Passwords do not match', 'email': email})
            
        # Update password
        user.password = password
        user.save()
        
        # Optionally log the user out of all sessions here, redirect to login
        return redirect('login')
        
    return render(request, 'reset_password.html', {'email': email})

# ----------profile.html----------
def profile(request):
    if 'login' not in request.session:
        return redirect('login')
    
    user_email = request.session['login']
    try:
        user = Signup.objects.get(email=user_email)
    except Signup.DoesNotExist:
        return redirect('logout')

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        dob = request.POST.get('dob')
        profile_pic = request.FILES.get('profile_picture')

        # Update email check
        if email != user.email and Signup.objects.filter(email=email).exists():
            messages.error(request, 'This email is already registered by another user.')
            return render(request, 'profile.html', {'user': user, 'user_obj': user})

        user.name = name
        user.email = email
        if dob:
            # Handle empty dob string from form
            if dob == "":
                user.dob = None
            else:
                user.dob = dob
        
        if profile_pic:
            user.profile_picture = profile_pic
        
        user.save()
        
        # Update session
        request.session['login'] = user.email
        request.session['user_name'] = user.name
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('index')

    return render(request, 'profile.html', {'user': user, 'user_obj': user})

# ----------wallet_history----------
def wallet_history(request):
    if 'login' not in request.session:
        return redirect('login')
    
    user_email = request.session['login']
    try:
        user = Signup.objects.get(email=user_email)
    except Signup.DoesNotExist:
        return redirect('logout')
    
    transactions = WalletTransaction.objects.filter(user=user).order_by('-timestamp')
    
    context = {
        'transactions': transactions,
        'user_obj': user
    }
    return render(request, 'wallet_history.html', context)