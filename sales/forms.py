from django import forms

from .models import Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["name", "phone"]
        labels = {"name": "Customer name", "phone": "Phone (optional)"}

    def __init__(self, *args, business, **kwargs):
        super().__init__(*args, **kwargs)
        self.business = business

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if phone and Customer.objects.filter(business=self.business, phone=phone).exists():
            raise forms.ValidationError("A customer with this phone number already exists.")
        return phone
