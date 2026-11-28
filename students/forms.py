from PIL import Image, UnidentifiedImageError
from django import forms

from .models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["name", "email", "age", "photo"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Jane Doe", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@college.edu", "autocomplete": "email"}),
            "age": forms.NumberInput(attrs={"min": "1", "max": "120", "placeholder": "Age"}),
            "photo": forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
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
        if not photo or not hasattr(photo, "content_type"):
            # An existing FieldFile has no upload content_type; keep it when editing other fields.
            return photo
        if photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Photo must be 5 MB or smaller.")

        try:
            image = Image.open(photo)
            image.verify()
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise forms.ValidationError("Upload a JPG, PNG, or WebP image.")
            photo.seek(0)
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise forms.ValidationError("The uploaded file is not a valid supported image.")
        return photo
