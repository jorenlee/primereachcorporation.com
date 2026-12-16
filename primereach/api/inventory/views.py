from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import F
from django.db import transaction
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Brand, Category, Principal, Product, ProductUnit, StockMovement, UserRole
from .permissions import RolePermission, workspace_role
from .serializers import (
    BrandSerializer, CategorySerializer, PrincipalSerializer, ProductSerializer,
    ProductUnitSerializer, StockAdjustmentSerializer, StockMovementSerializer, UserRoleSerializer,
)
from .services import adjust_stock


class UserRoleViewSet(viewsets.ModelViewSet):
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [RolePermission]
    search_fields = ['name', 'email', 'role']
    ordering_fields = ['name', 'email', 'role']

    @action(detail=False, methods=['get'])
    def me(self, request):
        role = workspace_role(request)
        return Response({
            'role': role,
            'can_edit_roles': role in (UserRole.Role.SUPER_ADMIN, UserRole.Role.ADMIN),
            'can_delete_roles': role == UserRole.Role.SUPER_ADMIN,
        })

    @transaction.atomic
    def perform_update(self, serializer):
        super_admins = list(UserRole.objects.select_for_update().filter(role=UserRole.Role.SUPER_ADMIN).order_by('pk'))
        serializer.instance.refresh_from_db()
        # Recheck permissions after acquiring locks, including stale edit forms.
        serializer.validate(serializer.validated_data)
        if serializer.instance.role == UserRole.Role.SUPER_ADMIN and serializer.validated_data.get('role', serializer.instance.role) != UserRole.Role.SUPER_ADMIN and len(super_admins) <= 1:
            raise serializers.ValidationError('Keep at least one Super Admin.')
        serializer.save()

    @transaction.atomic
    def perform_destroy(self, instance):
        super_admins = list(UserRole.objects.select_for_update().filter(role=UserRole.Role.SUPER_ADMIN).order_by('pk'))
        instance.refresh_from_db()
        if instance.role == UserRole.Role.SUPER_ADMIN and len(super_admins) <= 1:
            raise serializers.ValidationError('Keep at least one Super Admin.')
        instance.delete()


class CatalogViewSet(viewsets.ModelViewSet):
    # Keep catalog records and their stock history; archive products with is_active.
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']
    search_fields = ['name']
    ordering_fields = ['name', 'id']


class PrincipalViewSet(CatalogViewSet):
    queryset = Principal.objects.all()
    serializer_class = PrincipalSerializer
    search_fields = ['name', 'code']


class CategoryViewSet(CatalogViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class BrandViewSet(CatalogViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer


class ProductViewSet(CatalogViewSet):
    queryset = Product.objects.select_related('principal', 'category', 'brand').prefetch_related('units')
    serializer_class = ProductSerializer
    search_fields = ['sku', 'name', 'brand__name', 'description']
    ordering_fields = ['sku', 'name', 'stock_on_hand', 'last_delivery_date', 'created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        for field in ('principal', 'category', 'brand'):
            if field in params:
                value = serializers.IntegerField(min_value=1).run_validation(params[field])
                queryset = queryset.filter(**{f'{field}_id': value})
        for field in ('is_new', 'is_promo', 'is_active', 'low_stock'):
            if field in params:
                value = serializers.BooleanField().run_validation(params[field])
                if field == 'low_stock':
                    condition = {'stock_on_hand__lte': F('reorder_level')}
                    queryset = queryset.filter(**condition) if value else queryset.exclude(**condition)
                else:
                    queryset = queryset.filter(**{field: value})
        return queryset

    @action(detail=True, methods=['post'], url_path='adjust-stock')
    def adjust_stock(self, request, pk=None):
        product = self.get_object()
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            movement = adjust_stock(product=product, user=request.user, **serializer.validated_data)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'quantity': exc.messages}) from exc
        return Response(StockMovementSerializer(movement).data, status=status.HTTP_201_CREATED)


class ProductUnitViewSet(CatalogViewSet):
    queryset = ProductUnit.objects.select_related('product')
    serializer_class = ProductUnitSerializer
    search_fields = ['code', 'product__sku']
    ordering_fields = ['code', 'price', 'pieces_per_unit']


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.select_related('product', 'created_by')
    serializer_class = StockMovementSerializer
    search_fields = ['product__sku', 'reference']
    ordering_fields = ['created_at', 'quantity']
