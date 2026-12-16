from django.apps import AppConfig


class InventoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'inventory'
    # Preserve existing tables, migrations and permissions after the folder move.
    label = 'products'
    verbose_name = 'Inventory'
