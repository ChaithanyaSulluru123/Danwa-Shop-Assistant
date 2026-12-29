
from django.db import models


class Shop(models.Model):

    SHOP_TYPES = [
        ('cake_hub', 'Cake Hub'),
        ('food_hub', 'Food Hub'),
        ('salon', 'Salon'),
        ('grocery', 'Grocery'),
        ('restaurant', 'Restaurant'),
        ('bakery', 'Bakery'),
    ]

    name = models.CharField(max_length=150)

    type = models.CharField(
        max_length=50,
        choices=SHOP_TYPES
    )

    distance = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    opening_time = models.TimeField()

    closing_time = models.TimeField()

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['distance']
