from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, DailyHealthLog

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'}))
    height = forms.FloatField(initial=170.0, required=True, widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Height in cm'}))
    gender = forms.ChoiceField(choices=UserProfile.GENDER_CHOICES, required=True, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password != password_confirm:
            self.add_error('password_confirm', "Passwords do not match")
        return cleaned_data


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = UserProfile
        fields = ['height', 'gender', 'birth_date', 'water_goal', 'step_goal', 'sleep_goal', 'weight_goal']
        widgets = {
            'height': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'water_goal': forms.NumberInput(attrs={'class': 'form-control'}),
            'step_goal': forms.NumberInput(attrs={'class': 'form-control'}),
            'sleep_goal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'weight_goal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.save()
            user = profile.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.email = self.cleaned_data['email']
            user.save()
        return profile


class DailyHealthLogForm(forms.ModelForm):
    class Meta:
        model = DailyHealthLog
        fields = ['date', 'weight', 'water_intake', 'sleep_duration', 'steps']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'readonly': 'readonly'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Weight in kg'}),
            'water_intake': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Water intake in ml'}),
            'sleep_duration': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Sleep duration in hours'}),
            'steps': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Step count'}),
        }
