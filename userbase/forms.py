from typing import cast

from allauth.account.forms import (
    AddEmailForm,
    ChangePasswordForm,
    LoginForm,
    ResetPasswordForm,
    ResetPasswordKeyForm,
    SetPasswordForm,
    SignupForm,
)
from django import forms

from .models import User


class PlainFieldsMixin:
    """Drop field hints and spell "E-mail" consistently with the templates."""

    fields: dict[str, forms.Field]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.help_text = ""
            if field.label:
                field.label = str(field.label).replace("Email", "E-mail")
            placeholder = field.widget.attrs.get("placeholder")
            if placeholder:
                field.widget.attrs["placeholder"] = str(placeholder).replace("Email", "E-mail")


class SiusadaLoginForm(PlainFieldsMixin, LoginForm):
    pass


class SiusadaSignupForm(PlainFieldsMixin, SignupForm):
    pass


class SiusadaAddEmailForm(PlainFieldsMixin, AddEmailForm):
    pass


class SiusadaChangePasswordForm(PlainFieldsMixin, ChangePasswordForm):
    pass


class SiusadaSetPasswordForm(PlainFieldsMixin, SetPasswordForm):
    pass


class SiusadaResetPasswordForm(PlainFieldsMixin, ResetPasswordForm):
    pass


class SiusadaResetPasswordKeyForm(PlainFieldsMixin, ResetPasswordKeyForm):
    pass


class FormSignupStaff(SiusadaSignupForm):
    email = forms.EmailField(max_length=254, label="email")
    name = forms.CharField(max_length=254, label="name")
    avatar = forms.ImageField(label="avatar", required=True)
    phone = forms.IntegerField(label="phone")
    user_address = forms.CharField(max_length=256, label="address")
    biography = forms.CharField(max_length=256, label="bio")

    def save(self, request):
        user = cast(User, super().save(request))
        user.email = self.cleaned_data["email"]
        user.name = self.cleaned_data["name"]
        user.avatar = self.cleaned_data["avatar"]
        user.phone = self.cleaned_data["phone"]
        user.user_address = self.cleaned_data["user_address"]
        user.biography = self.cleaned_data["biography"]
        user.is_staff = True
        user.is_superuser = False
        user.save()

        return user


class FormSignupCustomer(SiusadaSignupForm):
    email = forms.EmailField(max_length=254, label="email")
    name = forms.CharField(max_length=254, label="name")
    avatar = forms.ImageField(label="avatar", required=True)
    phone = forms.IntegerField(label="phone")
    user_address = forms.CharField(max_length=256, label="address")
    biography = forms.CharField(max_length=256, label="bio")

    def save(self, request):
        user = cast(User, super().save(request))
        user.email = self.cleaned_data["email"]
        user.name = self.cleaned_data["name"]
        user.avatar = self.cleaned_data["avatar"]
        user.phone = self.cleaned_data["phone"]
        user.user_address = self.cleaned_data["user_address"]
        user.biography = self.cleaned_data["biography"]
        user.is_staff = False
        user.is_superuser = False
        user.save()

        return user


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "name",
            "email",
            "avatar",
            "user_address",
            "phone",
            "biography",
        ]


class CustomerUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "name",
            "email",
            "avatar",
            "user_address",
            "phone",
            "biography",
        ]
