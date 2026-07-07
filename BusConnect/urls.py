from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout, name='logout'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/<str:email>/', views.reset_password, name='reset_password'),
    path('search-buses/', views.search_buses, name='search_buses'),
    path('payment/', views.payment_page, name='payment'),
    path('book-seat/', views.book_seat, name='book_seat'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('tickets/', views.tickets, name='tickets'),
    path('support/', views.support, name='support'),
    path('update-booking/<int:booking_id>/', views.update_booking, name='update_booking'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('remove-booking/<int:booking_id>/', views.remove_booking, name='remove_booking'),
    path('create-razorpay-order/', views.create_razorpay_order, name='create_razorpay_order'),
    path('verify-payment/', views.verify_payment, name='verify_payment'),
    path('profile/', views.profile, name='profile'),
    path('wallet-history/', views.wallet_history, name='wallet_history'),
]