from django import forms
from .models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["name", "email", "age", "photo"]
        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "e.g. Jane Doe",
                "autocomplete": "name",
                "maxlength": "100",
            }),
            "email": forms.EmailInput(attrs={
                "placeholder": "name@college.edu",
                "autocomplete": "email",
            }),
            "age": forms.NumberInput(attrs={
                "min": "1",
                "max": "120",
                "placeholder": "Age",
            }),
            "photo": forms.FileInput(attrs={
                "accept": "image/jpeg,image/png,image/webp",
            }),
        }

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        if len(name) < 3:
            raise forms.ValidationError("Name must contain at least 3 characters.")
        return name

    def clean_age(self):
        age = self.cleaned_data["age"]
        if not 1 <= age <= 120:
            raise forms.ValidationError("Enter an age between 1 and 120.")
        return age

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if not photo:
            return photo
        if photo.size > 3 * 1024 * 1024:
            raise forms.ValidationError("The image must be 3 MB or smaller.")
        if getattr(photo, "content_type", "") not in {"image/jpeg", "image/png", "image/webp"}:
            raise forms.ValidationError("Upload a JPEG, PNG or WebP image.")
        return photo
