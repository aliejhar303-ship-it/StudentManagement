from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator, MinLengthValidator

phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message="Phone number must be 10 digits."
)

class Student(models.Model):
    name = models.CharField(max_length=100)

    age = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(120)
        ]
    )

    phone = models.CharField(
        max_length=10,
        validators=[phone_validator]
    )

    course = models.CharField(max_length=100)

    address = models.TextField(
        validators=[MinLengthValidator(5)]
    )

    def __str__(self):
        return self.name