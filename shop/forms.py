from django import forms

from .orders import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["email", "first_name", "last_name", "street", "address_extra", "postal_code", "city"]
        widgets = {
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "street": forms.TextInput(attrs={"autocomplete": "address-line1"}),
            "address_extra": forms.TextInput(attrs={"autocomplete": "address-line2"}),
            "postal_code": forms.TextInput(attrs={"autocomplete": "postal-code", "inputmode": "numeric"}),
            "city": forms.TextInput(attrs={"autocomplete": "address-level2"}),
        }

    def clean_postal_code(self):
        # Vorerst nur Versand innerhalb Deutschlands.
        code = self.cleaned_data["postal_code"].strip()
        if not (code.isdigit() and len(code) == 5):
            raise forms.ValidationError("Bitte eine deutsche Postleitzahl mit 5 Ziffern angeben.")
        return code
