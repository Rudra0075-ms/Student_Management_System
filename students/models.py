from django.conf import settings
from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    age = models.PositiveSmallIntegerField()
    photo = models.ImageField(upload_to="student_photos/", blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="student_records",
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.name
