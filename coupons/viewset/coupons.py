from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from coupons.models import Coupon
from coupons.serializers import CouponSerializer, CouponApplySerializer
from coupons.service import apply_coupon, CouponError


class CouponViewSet(viewsets.ReadOnlyModelViewSet):
    """
    A viewset for viewing and applying coupons.
    """
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer
    permission_classes = [AllowAny]

    @action(detail=False, methods=["post"], url_path="apply")
    def apply_coupon_action(self, request):
        serializer = CouponApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart_total = serializer.validated_data["cart_total"]
        coupon_code = serializer.validated_data["coupon_code"]

        try:
            result = apply_coupon(cart_total, coupon_code)
        except CouponError as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "coupon_code": result["coupon"].code,
                "discount": str(result["discount"]),
                "final_total": str(result["final_total"]),
            },
            status=status.HTTP_200_OK,
        )
