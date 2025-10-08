from django.urls import path
from .views import *

urlpatterns = [
    path('', login_view, name='login'),
    path('logout', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('home/', home_view, name='home'),
    path('create_event/', create_event_view, name='create_event'),
    path('update_event/<int:event_id>/', update_event_view, name='update_event'),
    path('cancel_event/<int:event_id>/', cancel_event_view, name='cancel_event'),
    path('events/<int:event_id>/tickets/', manage_ticket_types_view, name='manage_ticket_types'),
    path('event/<int:event_id>/ticket/create/', create_ticket_type_view, name='create_ticket_type'),
    path('ticket/<int:ticket_type_id>/update/', update_ticket_type_view, name='update_ticket_type'),
    path("events/<int:event_id>/", event_detail_view, name="event_detail"),
    path('<int:event_id>/', event_book_view, name='event_book'),
    path('my-bookings/', attendee_bookings_view, name="attendee_bookings"),
]