from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    wallet=models.DecimalField(decimal_places=2,max_digits=12,default=10000)

    def __str__(self):
        return f"{self.username} (кошелёк: {self.wallet})"


class Product(models.Model):
    name=models.CharField(max_length=255)
    description=models.TextField(blank=True)
    price=models.DecimalField(decimal_places=2,max_digits=10)
    image = models.ImageField(upload_to="products/",blank=True,null=True)
    stock=models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name} (на складе: {self.stock})"


class Purchase(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='purchases')
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='purchases')
    quantity=models.PositiveIntegerField()
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Покупка #{self.id}: {self.user} -> {self.product} x {self.quantity}"


class Return(models.Model):
    purchase=models.OneToOneField(Purchase,on_delete=models.CASCADE,related_name='returns')
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Возврат по покупке #{self.purchase.id} от {self.purchase.user}"





