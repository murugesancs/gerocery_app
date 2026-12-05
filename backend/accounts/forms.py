from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class StaffCreateForm(UserCreationForm):

    email = forms.EmailField(required=True)

    first_name = forms.CharField(max_length=100)

    last_name = forms.CharField(max_length=100, required=False)

    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User

        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "password1",
            "password2",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"]

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email already exists")

        return email

    def save(self, commit=True):

        user = super().save(commit=False)

        user.email = self.cleaned_data["email"]

        if commit:
            user.save()

            user.profile.role = "STAFF"
            user.profile.phone = self.cleaned_data.get("phone")
            user.profile.save()

        return user
