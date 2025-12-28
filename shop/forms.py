from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from shop.models import Purchase

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=False,label='Email')

    class Meta(UserCreationForm.Meta):
        model = User
        fields=('username','email','password1', 'password2')

class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields=('quantity',)
        widgets = {'quantity': forms.NumberInput(attrs={'min': 1})
        }
        labels = {'quantity':"Количество",}