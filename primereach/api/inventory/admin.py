from django.contrib import admin
from django import forms
from django.db.models import F

from .models import Brand, Category, Principal, Product, ProductUnit, StockMovement
from .services import adjust_stock

admin.site.site_header = 'Prime Reach Inventory'
admin.site.site_title = 'Prime Reach Inventory'
admin.site.index_title = 'SKU catalog and stock management'


@admin.register(Principal)
class PrincipalAdmin(admin.ModelAdmin):
    list_display = ['code', 'name']
    search_fields = ['code', 'name']


@admin.register(Category, Brand)
class NamedAdmin(admin.ModelAdmin):
    search_fields = ['name']


class ProductUnitInline(admin.TabularInline):
    model = ProductUnit
    extra = 1


class LowStockFilter(admin.SimpleListFilter):
    title = 'low stock'
    parameter_name = 'low_stock'

    def lookups(self, request, model_admin):
        return [('yes', 'At or below reorder level'), ('no', 'Above reorder level')]

    def queryset(self, request, queryset):
        if self.value() == 'yes':
            return queryset.filter(stock_on_hand__lte=F('reorder_level'))
        if self.value() == 'no':
            return queryset.filter(stock_on_hand__gt=F('reorder_level'))
        return queryset


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'principal', 'category', 'brand', 'packaging', 'stock_on_hand', 'is_new', 'is_promo', 'is_active']
    list_filter = ['principal', 'category', 'brand', 'is_new', 'is_promo', 'is_active', LowStockFilter]
    search_fields = ['sku', 'name', 'brand__name']
    list_select_related = ['principal', 'category', 'brand']
    readonly_fields = ['stock_on_hand', 'created_at', 'updated_at']
    inlines = [ProductUnitInline]

    def has_delete_permission(self, request, obj=None):
        return False


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ['product', 'quantity', 'reference', 'notes']

    def clean(self):
        data = super().clean()
        product, quantity = data.get('product'), data.get('quantity')
        if quantity == 0:
            self.add_error('quantity', 'Quantity cannot be zero.')
        elif product and quantity is not None and product.stock_on_hand + quantity < 0:
            self.add_error('quantity', 'Insufficient stock for this issue.')
        return data


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    form = StockMovementForm
    list_display = ['product', 'quantity', 'reference', 'created_by', 'created_at']
    list_select_related = ['product', 'created_by']
    search_fields = ['product__sku', 'reference']
    readonly_fields = ['created_by', 'created_at']

    def get_readonly_fields(self, request, obj=None):
        return ['product', 'quantity', 'reference', 'notes', 'created_by', 'created_at'] if obj else self.readonly_fields

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        movement = adjust_stock(
            product=obj.product, quantity=obj.quantity, user=request.user,
            reference=obj.reference, notes=obj.notes,
        )
        obj.pk = movement.pk
        obj.created_by = movement.created_by
        obj.created_at = movement.created_at
        obj._state.adding = False
        obj._state.db = movement._state.db
