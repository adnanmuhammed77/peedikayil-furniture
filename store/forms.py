from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(max_length=254, widget=forms.EmailInput(attrs={"autocomplete": "email"}))

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class CheckoutForm(forms.Form):
    recipient = forms.CharField(label="Full name", max_length=160)
    phone = forms.CharField(label="Phone number", max_length=32, widget=forms.TextInput(attrs={"type": "tel"}))
    address = forms.CharField(label="Delivery address including city and postal code",
                              max_length=1000, widget=forms.Textarea(attrs={"rows": 3}))
    notes = forms.CharField(label="Delivery instructions (optional)", required=False,
                            max_length=1000, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
