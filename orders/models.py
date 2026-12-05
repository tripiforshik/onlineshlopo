import uuid
from email.policy import default
from uuid import uuid4

from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation.trans_null import deactivate
from products.models import Product

class Order(models.Model):
    class Status(models.TextChoices):
        CART=("cart","в корзине")
        CREATED=("created","оформлен")
        TRANSIT=("transit","в пути")
        COMPLETE=("complete","доставлен")
    user=models.ForeignKey(get_user_model(),on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.PROTECT)
    status=models.CharField(max_length=12,choices=Status)
    is_paid=models.BooleanField(default=False)
    payment_key=models.UUIDField(default=uuid.uuid4,editable=False)
    payment_id=models.CharField(max_length=64,blank=True,default="")
    datetime_created = models.DateTimeField(auto_now_add=True)
    datetime_updated = models.DateTimeField(auto_now=True)
    payment_amount=models.DecimalField(max_digits=10,decimal_places=2,null=True,blank=True)
    payment_return_url=models.URLField(max_length=500,blank=True,default="")
    def __str__(self):
        return f'{self.user.username} - {self.product.name} Статус: {self.status}'
