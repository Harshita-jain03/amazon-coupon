from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = (
        ('flat', 'Flat Discount'),
        ('percent', 'Percentage Discount'),
    )
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(null=True,blank=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES,default='flat')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True)
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True, help_text="Applicable only for percentage discounts")  
    max_uses_per_user = models.PositiveIntegerField(default=1)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def is_valid(self):
        now = timezone.now()
        return self.is_active and self.start_at <= now <= self.end_at
    def __str__(self):
        return self.code