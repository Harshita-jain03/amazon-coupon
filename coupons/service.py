from decimal import Decimal
from django.utils import timezone
from .models import Coupon


class CouponError(Exception):
    pass


def apply_coupon(cart_total: Decimal, coupon_code: str):
    """
    Validate coupon and calculate discount.
    Raises CouponError if invalid.
    """
    if cart_total <= 0:
        raise CouponError("Cart total must be greater than zero.")

    try:
        coupon = Coupon.objects.get(code__iexact=coupon_code.strip())
    except Coupon.DoesNotExist:
        raise CouponError("Invalid coupon code.")

    now = timezone.now()

    if not coupon.is_active or not coupon.is_valid():
        raise CouponError("This coupon is not active or has expired.")

    if cart_total < coupon.min_order_amount:
        raise CouponError(f"Minimum order amount for this coupon is {coupon.min_order_amount}.")

    if not coupon.discount_value:
        raise CouponError("Coupon discount value is not configured.")

    cart_total = Decimal(cart_total)

    if coupon.discount_type == "flat":
        discount = min(coupon.discount_value, cart_total)
    else:  
        raw_discount = (cart_total * coupon.discount_value) / Decimal("100")
        if coupon.max_discount_amount:
            discount = min(raw_discount, coupon.max_discount_amount)
        else:
            discount = raw_discount

    discount = discount.quantize(Decimal("0.01"))
    final_total = (cart_total - discount).quantize(Decimal("0.01"))

    return {
        "coupon": coupon,
        "discount": discount,
        "final_total": final_total,
    }
