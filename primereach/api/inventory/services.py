from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import Product, StockMovement


@transaction.atomic
def adjust_stock(*, product, quantity, user, reference='', notes=''):
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity == 0:
        raise ValidationError('Quantity must be a nonzero integer of base pieces.')
    # A conditional UPDATE prevents concurrent issues from making stock negative.
    products = Product.objects.filter(pk=product.pk)
    if quantity < 0:
        products = products.filter(stock_on_hand__gte=-quantity)
    if not products.update(stock_on_hand=F('stock_on_hand') + quantity, updated_at=timezone.now()):
        raise ValidationError('Insufficient stock for this issue.')
    return StockMovement.objects.create(
        product=product, quantity=quantity, created_by=user, reference=reference, notes=notes,
    )
