from django.db import models


class Product(models.Model):

    CATEGORY_CHOICES = [
        ('T', 'Toy'),
        ('G', 'Grocery'),
        ('CL', 'Clothing'),
        ('FT', 'Footwear'),
        ('AC', 'Accessories'),
    ]

    name = models.CharField(max_length=100)

    category = models.CharField(
        max_length=2,
        choices=CATEGORY_CHOICES
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    description = models.TextField()

    image = models.ImageField(
    upload_to='products/',
    blank=True,
    null=True
    )

    product_specification = models.TextField()

  

def __str__(self):
 return self.name


   