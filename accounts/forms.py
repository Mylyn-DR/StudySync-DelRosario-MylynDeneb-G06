from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Profile, User

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(attrs={"autofocus": True, "placeholder": "Enter username or email"}),
    )

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        help_text="Required. Enter a valid, unique email address."
    )
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

# NEW: Form for updating User fields
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "email")

# NEW: Form for updating Profile fields
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("pf_picture", "bio", "status")