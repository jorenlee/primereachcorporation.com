from rest_framework import serializers
from django.templatetags.static import static

from .models import Brand, Category, Principal, Product, ProductUnit, StockMovement, UserRole
from .permissions import workspace_role


class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRole
        fields = ['id', 'name', 'email', 'role']

    def validate_email(self, value):
        value = value.strip().lower()
        matches = UserRole.objects.filter(email__iexact=value)
        if self.instance:
            matches = matches.exclude(pk=self.instance.pk)
        if matches.exists():
            raise serializers.ValidationError('This email already has a role.')
        return value

    def validate(self, attrs):
        if workspace_role(self.context['request']) == UserRole.Role.ADMIN:
            if (self.instance and self.instance.role == UserRole.Role.SUPER_ADMIN) or attrs.get('role') == UserRole.Role.SUPER_ADMIN:
                raise serializers.ValidationError('Only a Super Admin can manage Super Admin access.')
        return attrs


class PrincipalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Principal
        fields = ['id', 'code', 'name']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name']


class ProductUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductUnit
        fields = ['id', 'product', 'code', 'pieces_per_unit', 'price']


class ProductSerializer(serializers.ModelSerializer):
    units = ProductUnitSerializer(many=True, read_only=True)
    principal_name = serializers.CharField(source='principal.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    currency = serializers.SerializerMethodField()
    is_low_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'principal', 'principal_name', 'category', 'category_name',
            'brand', 'brand_name', 'description', 'packaging', 'image_url', 'last_delivery_date',
            'is_new', 'is_promo', 'is_active', 'stock_on_hand', 'reorder_level',
            'is_low_stock', 'currency', 'units', 'created_at', 'updated_at',
        ]
        read_only_fields = ['stock_on_hand', 'created_at', 'updated_at']

    def get_currency(self, obj):
        return 'PHP'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not data['image_url']:
            url = static('inventory/no-image.svg')
            request = self.context.get('request')
            data['image_url'] = request.build_absolute_uri(url) if request else url
        return data

    def get_is_low_stock(self, obj):
        return obj.stock_on_hand <= obj.reorder_level


class StockMovementSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source='product.sku', read_only=True)
    created_by = serializers.StringRelatedField()

    class Meta:
        model = StockMovement
        fields = ['id', 'product', 'sku', 'quantity', 'reference', 'notes', 'created_by', 'created_at']
        read_only_fields = fields


class StockAdjustmentSerializer(serializers.Serializer):
    quantity = serializers.IntegerField()
    reference = serializers.CharField(max_length=120, required=False, allow_blank=True, default='')
    notes = serializers.CharField(required=False, allow_blank=True, default='')

    def validate_quantity(self, value):
        if value == 0:
            raise serializers.ValidationError('Quantity cannot be zero.')
        return value
