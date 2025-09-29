from django import forms
from django.contrib.auth.models import User
from .models import Product, Order

class LoginForm(forms.Form):
    username = forms.CharField(label="Имя пользователя")
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")

class RegisterForm(forms.Form):
    username = forms.CharField(label="Имя пользователя")
    email = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")
    password_confirm = forms.CharField(widget=forms.PasswordInput, label="Подтвердите пароль")

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Это имя пользователя уже занято.")
        return username

    def clean_password_confirm(self):
        password = self.cleaned_data.get('password')
        password_confirm = self.cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают.")
        return password_confirm

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password']
        )
        return user

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['user'] # Обычно пользователь уже аутентифицирован
        # В реальном приложении здесь могут быть поля для адреса, телефона и т.д.
        # Например:
        # address = forms.CharField(max_length=255, label="Адрес доставки")
        # phone = forms.CharField(max_length=20, label="Телефон")

    # Чтобы скрыть поле user, если оно не нужно для ввода
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()
        # self.fields['address'].required = True
        # self.fields['phone'].required = True

class CartAddForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, initial=1)