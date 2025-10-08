from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Event, TicketType, Booking, User, BookingItem
from .forms import RegisterForm, LoginForm,  EventForm, TicketTypeForm, TicketSelectionForm
import datetime
from django.contrib.auth import login, logout
from django.contrib import messages
from django.db import transaction


def register_view(request):
    try:
        if request.method == 'POST':
            form = RegisterForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False)
                user.set_password(form.cleaned_data['password'])
                user.username = form.cleaned_data['name']
                user.save()
                login(request, user)
                messages.success(request, f"Welcome, {user.username}! Your account has been created.")
                return redirect('home')
            else:
                messages.warning(request, "Please correct the highlighted errors.")
        else:
            form = RegisterForm()
        return render(request, 'users/register.html', {'form': form})
    except Exception as e:
        messages.error(request, "Something went wrong during registration. Please try again.")
        print("Unexpected error in register_view:", e)
        return redirect('register')


def login_view(request):
    try:
        if request.method == 'POST':
            form = LoginForm(request.POST)
            if form.is_valid():
                email = form.cleaned_data['email']
                password = form.cleaned_data['password']
                try:
                    user = User.objects.get(email=email)
                    if user.check_password(password):
                        login(request, user)
                        messages.success(request, f"Welcome back, {user.username}!")
                        return redirect('home')
                    else:
                        messages.error(request, "Invalid email or password.")
                except User.DoesNotExist:
                    messages.error(request, "No account found with that email.")
            else:
                messages.warning(request, "Please enter valid login details.")
        else:
            form = LoginForm()
        return render(request, 'users/login.html', {'form': form})
    except Exception as e:
        messages.error(request, "Something went wrong during login. Please try again.")
        print("Unexpected error in login_view:", e)
        return redirect('login')


def logout_view(request):
    try:
        logout(request)
        messages.success(request, "You have been logged out successfully.")
    except Exception as e:
        messages.error(request, "Error logging out. Please try again.")
        print("Unexpected error in logout_view:", e)
    return redirect('login')


@login_required(login_url='login')
def home_view(request):
    try:
        user = request.user

        if user.role == "attendee":
            events = Event.objects.filter(date__gte=datetime.date.today()).order_by("date")
            return render(request, "events/home.html", {"events": events})

        elif user.role == "organizer":
            events = Event.objects.filter(organizer=request.user).order_by("date")
            return render(request, "events/organizer_dashboard.html", {"events": events})

        else:
            messages.warning(request, "Invalid role. Please contact support.")
            return redirect('login')

    except Exception as e:
        messages.error(request, "Something went wrong while loading your dashboard.")
        print("Error in home_view:", e)
        return redirect('login')


@login_required(login_url='login')
def create_event_view(request):
    try:
        if not request.user.id:
            messages.warning(request, "You must be logged in to create an event.")
            return redirect('login')

        if request.user.role != 'organizer':
            messages.error(request, "You are not authorized to create events.")
            return redirect('home')

        if request.method == 'POST':
            event_form = EventForm(request.POST)
            if event_form.is_valid():
                event = event_form.save(commit=False)
                event.organizer = request.user
                event.save()
                messages.success(request, "Event created successfully!")
                return redirect('home')
            else:
                messages.warning(request, "Please correct the errors below.")
        else:
            event_form = EventForm()

        return render(request, 'events/create_event.html', {'form': event_form})

    except Exception as e:
        messages.error(request, "Something went wrong while creating the event.")
        print("Error in create_event_view:", e)
        return redirect('home')


@login_required(login_url='login')
def update_event_view(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id, organizer=request.user)

        if request.method == 'POST':
            form = EventForm(request.POST, instance=event)
            if form.is_valid():
                form.save()
                messages.success(request, "Event updated successfully!")
                return redirect('home')
            else:
                messages.warning(request, "Please correct the errors below.")
        else:
            form = EventForm(instance=event)

        return render(request, 'events/update_event.html', {'form': form, 'event': event})

    except Exception as e:
        messages.error(request, "Something went wrong while updating the event.")
        print("Error in update_event_view:", e)
        return redirect('home')


@login_required(login_url='login')
def cancel_event_view(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id, organizer=request.user)
        event.delete()
        messages.success(request, "Event cancelled successfully!")
        return redirect('home')

    except Exception as e:
        messages.error(request, "Something went wrong while cancelling the event.")
        print("Error in cancel_event_view:", e)
        return redirect('home')


@login_required(login_url='login')
def manage_ticket_types_view(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id, organizer=request.user)
        ticket_types = event.ticket_types.all()
        return render(request, "events/manage_ticket_types.html", {
            "event": event,
            "ticket_types": ticket_types
        })

    except Exception as e:
        messages.error(request, "Something went wrong while loading ticket types.")
        print("Error in manage_ticket_types_view:", e)
        return redirect('home')


@login_required(login_url='login')
def create_ticket_type_view(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id)
        existing_tickets_count = event.ticket_types.count()
        if existing_tickets_count >= 3:
            messages.warning(request, "You can only create up to 3 ticket types per event (e.g. Early Bird, Regular, VIP).")
            return redirect('manage_ticket_types', event_id=event.id)
        if request.method == "POST":
            form = TicketTypeForm(request.POST)
            if form.is_valid():
                ticket_type = form.save(commit=False)
                ticket_type.event = event
                ticket_type.remaining = form.cleaned_data['quantity']
                ticket_type.save()
                messages.success(request, "Ticket type created successfully!")
                return redirect('manage_ticket_types', event_id=event.id)
            else:
                messages.warning(request, "Please correct the errors below.")
        else:
            form = TicketTypeForm()

        return render(request, "events/create_ticket_type.html", {"form": form, "event": event})

    except Exception as e:
        messages.error(request, "Something went wrong while creating the ticket type.")
        print("Error in create_ticket_type_view:", e)
        return redirect('home')


@login_required(login_url='login')
def update_ticket_type_view(request, ticket_type_id):
    try:
        ticket_type = get_object_or_404(TicketType, id=ticket_type_id)
        event = ticket_type.event

        if request.user.role != 'organizer' or request.user != event.organizer:
            messages.error(request, "You are not authorized to update this ticket type.")
            return redirect('home')

        if request.method == "POST":
            form = TicketTypeForm(request.POST, instance=ticket_type)
            if form.is_valid():
                form.save()
                messages.success(request, "Ticket type updated successfully!")
                return redirect('manage_ticket_types', event_id=event.id)
            else:
                messages.warning(request, "Please correct the errors below.")
        else:
            form = TicketTypeForm(instance=ticket_type)

        return render(request, "events/update_ticket_type.html", {"form": form, "event": event})

    except Exception as e:
        messages.error(request, "Something went wrong while updating the ticket type.")
        print("Error in update_ticket_type_view:", e)
        return redirect('home')


def event_detail_view(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id)
        tickets = event.ticket_types.all()
        return render(request, "events/event_detail.html", {"event": event, "tickets": tickets})
    except Exception as e:
        print("Error in event_detail_view:", e)
        messages.error(request, "Unable to load event details. Please try again later.")
        return redirect('home')


@login_required(login_url='login')
def event_book_view(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id)

        if request.method == "POST":
            form = TicketSelectionForm(request.POST, event=event)
            if form.is_valid():
                selected_tickets = []
                for field_name, qty in form.cleaned_data.items():
                    if qty and qty > 0:
                        ticket_id = int(field_name.split('_')[1])
                        ticket = TicketType.objects.get(id=ticket_id)
                        selected_tickets.append((ticket, qty))

                if not selected_tickets:
                    messages.warning(request, "Please select at least one ticket type.")
                    return redirect('event_book', event_id=event.id)

                with transaction.atomic():
                    booking = Booking.objects.create(attendee=request.user, event=event)
                    total = 0
                    for ticket, qty in selected_tickets:
                        item = BookingItem.objects.create(
                            booking=booking,
                            ticket_type=ticket,
                            quantity=qty,
                            subtotal=ticket.price * qty
                        )
                        total += item.subtotal
                    booking.total_amount = total
                    booking.save()

                messages.success(request, "Your tickets have been booked successfully!")
                return redirect('event_detail', event_id=event.id)

            else:
                messages.warning(request, "Please correct the errors in the form.")

        else:
            form = TicketSelectionForm(event=event)

        return render(request, 'events/booking.html', {'event': event, 'form': form})

    except Exception as e:
        print("Error in event_book_view:", e)
        messages.error(request, "An error occurred while booking tickets. Please try again later.")
        return redirect('home')


@login_required(login_url='login')
def attendee_bookings_view(request):
    try:
        bookings = Booking.objects.filter(attendee=request.user).prefetch_related(
            'items__ticket_type', 'event'
        )
        return render(request, "events/attendee_bookings.html", {"bookings": bookings})

    except Exception as e:
        print("Error in attendee_bookings_view:", e)
        messages.error(request, "Unable to load your booking history right now.")
        return redirect('home')