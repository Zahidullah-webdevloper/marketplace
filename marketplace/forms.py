from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import PayoutRequest, Product, ShopProfile

User = get_user_model()


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    role = forms.ChoiceField(choices=[("customer", "Customer"), ("shopkeeper", "Shopkeeper")])
    shop_name = forms.CharField(max_length=120, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "phone", "role", "shop_name")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("role") == "shopkeeper" and not cleaned.get("shop_name"):
            self.add_error("shop_name", "Enter a name for your shop.")
        return cleaned


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ("title", "description", "image", "price", "discount_percent", "stock", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class ShopProfileForm(forms.ModelForm):
    class Meta:
        model = ShopProfile
        fields = ("name", "description")


class PayoutRequestForm(forms.ModelForm):
    class Meta:
        model = PayoutRequest
        fields = ("amount", "provider", "account_title", "account_number")


class CheckoutForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, initial=1)
    delivery_address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), max_length=1000)
