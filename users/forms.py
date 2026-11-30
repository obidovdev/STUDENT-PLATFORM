from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Lesson


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser
        fields = ["username", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("Bu email allaqachon ro'yxatdan o'tgan.")
        return email


class VerifyForm(forms.Form):
    otp = forms.CharField(
        label="6 xonali OTP kod",
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={"placeholder": "000000", "inputmode": "numeric"}),
    )


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "profile_image", "about"]


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "description"]