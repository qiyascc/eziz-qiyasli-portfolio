from django import forms

from .models import Message


class MessageForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = Message
        fields = ["name", "phone", "email", "text"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Adınız", "autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"placeholder": "+994 __ ___ __ __", "autocomplete": "tel", "inputmode": "tel"}),
            "email": forms.EmailInput(attrs={"placeholder": "E-poçt (istəyə görə)", "autocomplete": "email"}),
            "text": forms.Textarea(attrs={"placeholder": "Hansı iş lazımdır? Ünvan, həcm, vaxt…", "rows": 5}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("spam")
        return ""
