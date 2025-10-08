from django import forms
from .models import User, Event, TicketType
from django.utils import timezone
from datetime import timedelta


class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'}))

    class Meta:
        model = User
        fields = ['name', 'email', 'role', 'password']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter your password'}))


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'location']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Event title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Event description', 'rows': 4}),
            'date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Event location'}),
        }

    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date:
            now = timezone.now()
            if date < now + timedelta(hours=2):
                raise forms.ValidationError("Event must be scheduled at least 2 hours from now.")
        return date


class TicketTypeForm(forms.ModelForm):
    TICKET_CHOICES = [
        ('Early Bird', 'Early Bird'),
        ('Regular', 'Regular'),
        ('VIP', 'VIP'),
    ]

    name = forms.ChoiceField(
        choices=TICKET_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = TicketType
        fields = ['name', 'price', 'quantity']
        widgets = {
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Available quantity'}),
        }


class TicketSelectionForm(forms.Form):
    def __init__(self, *args, **kwargs):
        event = kwargs.pop('event', None)
        super().__init__(*args, **kwargs)
        if event:
            for ticket in event.ticket_types.all():
                self.fields[f'ticket_{ticket.id}'] = forms.IntegerField(
                    label=f"{ticket.name} (${ticket.price}) - Remaining: {ticket.remaining}",
                    min_value=0,
                    required=False,
                    initial=0,
                    widget=forms.NumberInput(attrs={'class': 'form-control', 'style': 'width: 120px;'})
                )