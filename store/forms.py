
from django import forms
from .models import Order, ContactMessage, ProductReview
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class CheckoutForm(forms.ModelForm):

    class Meta:
        model = Order

        fields = [
            'full_name',
            'email',
            'phone',
            'address',
            'city',
            'order_notes',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address'
            }),

            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter your phone number'
            }),

            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your delivery address',
                'rows': 3
            }),

            'city': forms.TextInput(attrs={
                'placeholder': 'Enter your city'
            }),

            'order_notes': forms.Textarea(attrs={
                'placeholder': 'Additional delivery instructions (optional)',
                'rows': 3
            }),
        }

class ContactForm(forms.ModelForm):

    class Meta:
        model = ContactMessage

        fields = [
            'name',
            'email',
            'subject',
            'message',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Your name'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Your email'
            }),

            'subject': forms.TextInput(attrs={
                'placeholder': 'Subject'
            }),

            'message': forms.Textarea(attrs={
                'placeholder': 'Your message',
                'rows': 5
            }),
        }

class ProductReviewForm(forms.ModelForm):

    class Meta:
        model = ProductReview

        fields = [
            'customer_name',
            'customer_email',
            'rating',
            'comment',
        ]

        widgets = {
            'customer_name': forms.TextInput(attrs={
                'placeholder': 'Your name'
            }),

            'customer_email': forms.EmailInput(attrs={
                'placeholder': 'Your email address'
            }),

            'rating': forms.Select(),

            'comment': forms.Textarea(attrs={
                'placeholder': 'Write your product review',
                'rows': 5
            }),
        }

class CustomerSignUpForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your email address'
        })
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': 'Choose a username'
            }),
        }