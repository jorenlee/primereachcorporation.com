from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower


class UserRole(models.Model):
    class Role(models.TextChoices):
        SUPER_ADMIN = 'Super Admin', 'Super Admin'
        ADMIN = 'Admin', 'Admin'
        STAFF = 'Staff', 'Staff'

    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STAFF)

    class Meta:
        ordering = ['name', 'id']
        constraints = [models.UniqueConstraint(Lower('email'), name='unique_role_email_case_insensitive')]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.name} ({self.role})'


class NamedModel(models.Model):
    name = models.CharField(max_length=120, unique=True)

    class Meta:
        abstract = True
        ordering = ['name']

    def __str__(self):
        return self.name


class Principal(NamedModel):
    """Manufacturer or distributor shown in the catalog's top filter row."""
    code = models.CharField(max_length=20, unique=True)


class Category(NamedModel):
    class Meta(NamedModel.Meta):
        verbose_name_plural = 'categories'


class Brand(NamedModel):
    pass


class Product(models.Model):
    sku = models.CharField('SKU', max_length=40, unique=True)
    name = models.CharField(max_length=200)
    principal = models.ForeignKey(Principal, on_delete=models.PROTECT, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='products')
    description = models.TextField(blank=True)
    packaging = models.CharField(max_length=150, blank=True, help_text='Example: 30 BAG x 50 PCS x 4 G')
    image_url = models.URLField(blank=True)
    last_delivery_date = models.DateField(null=True, blank=True)
    is_new = models.BooleanField(default=False)
    is_promo = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    stock_on_hand = models.PositiveIntegerField(default=0, editable=False, help_text='Base pieces; change through stock movements.')
    reorder_level = models.PositiveIntegerField(default=0, help_text='Base pieces')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name', 'sku']

    def __str__(self):
        return f'{self.sku} - {self.name}'


class ProductUnit(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='units')
    code = models.CharField(max_length=20, help_text='PCS, PACK, CTN, or CAR')
    pieces_per_unit = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    price = models.DecimalField('Price (PHP)', max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        ordering = ['product', 'pieces_per_unit', 'code']
        constraints = [
            models.UniqueConstraint(fields=['product', 'code'], name='unique_product_unit'),
            models.CheckConstraint(condition=models.Q(price__gte=0), name='nonnegative_unit_price'),
            models.CheckConstraint(condition=models.Q(pieces_per_unit__gte=1), name='positive_unit_pieces'),
        ]

    def __str__(self):
        return f'{self.product.sku} / {self.code}'


class StockMovement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='stock_movements')
    quantity = models.IntegerField(help_text='Signed base pieces: positive to receive, negative to issue.')
    reference = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']
        constraints = [models.CheckConstraint(condition=~models.Q(quantity=0), name='nonzero_stock_movement')]

    def __str__(self):
        return f'{self.product.sku}: {self.quantity:+d}'
