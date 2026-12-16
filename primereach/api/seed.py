"""Run `python seed.py` for 20 demo SKUs; add --configure-ui for Nuxt access."""
import argparse
import os
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path


# SKU, name, brand, category, principal code, pieces per carton, carton PHP price.
PRODUCTS = [
    ('BJFUN', 'Babble Joe Fun Mix Bubble Gum', 'Babble Joe', 'Candies', 'RGF', 1500, '1157.95'),
    ('DDFN', 'Dingdong Fruits and Nuts 35 G', 'Dingdong', 'Nuts & Seeds', 'RGF', 50, '928.90'),
    ('QM27', 'Quezo Mucho 27 G', 'Quezo Mucho', 'Chips and Curls', 'RGF', 200, '2185.60'),
    ('RBCTM', 'Rebisco Combi Triple Milk 28 G', 'Rebisco', 'Biscuits', 'RGF', 400, '2380.25'),
    ('BJO28', 'Babble Joe Orange 25+3', 'Babble Joe', 'Candies', 'RGF', 70, '1486.05'),
    ('BJTF3', 'Babble Joe Tutti Frutti 25+3', 'Babble Joe', 'Candies', 'RGF', 70, '1486.05'),
    ('BRV30', 'Bravo Chocolate Biscuits 30 G', 'Bravo', 'Biscuits', 'MFC', 100, '875.00'),
    ('BRN24', 'Barnuts Peanut Bar 24 G', 'Barnuts', 'Nuts & Seeds', 'MFC', 120, '960.00'),
    ('BSK25', 'Biskarte Butter Cookies 25 G', 'Biskarte', 'Biscuits', 'MFC', 100, '750.00'),
    ('BUD20', 'Buddy Sandwich Crackers 20 G', 'Buddy', 'Biscuits', 'MFC', 200, '1120.00'),
    ('CM30', 'Choco Mucho Milk Chocolate 30 G', 'Choco Mucho', 'Chocolates', 'RGF', 120, '1680.00'),
    ('CMC32', 'Choco Mucho Cookies 32 G', 'Choco Mucho', 'Cookies', 'RGF', 100, '1325.50'),
    ('CHB35', 'Chubby Chocolate Chews 35 G', 'Chubby', 'Candies', 'JBC', 80, '720.00'),
    ('BBRK', 'Brownie Break Chocolate Cake', 'Brownie Break', 'Cakes', 'JBC', 48, '864.00'),
    ('ACE25', 'Ace Chocolate Sandwich 25 G', 'Ace', 'Biscuits', 'JBC', 100, '850.00'),
    ('CP40', 'Cream Paste Vanilla 40 G', 'Cream Paste', 'Cream Paste', 'PFI', 60, '1080.00'),
    ('GEL20', 'Fruit Jelly Assortment 20 G', 'Fruit Joy', 'Gelatins', 'PFI', 120, '660.00'),
    ('RW50', 'Rolled Wafers Chocolate 50 G', 'Wafer Roll', 'Rolled Wafers', 'PFI', 48, '1248.00'),
    ('SB45', 'Soft Baked Butter Cake 45 G', 'Soft Bites', 'Soft Baked Goods', 'SPI', 60, '1140.00'),
    ('CC55', 'Corn Curls Cheese 55 G', 'Crunch Time', 'Chips and Curls', 'SPI', 40, '980.00'),
]


def seed_inventory():
    from django.contrib.auth import get_user_model
    from django.db import transaction
    from inventory.models import Brand, Category, Principal, Product, ProductUnit
    from inventory.services import adjust_stock

    with transaction.atomic():
        operator, created = get_user_model().objects.get_or_create(username='demo_seed')
        if created:
            operator.set_unusable_password()
            operator.save(update_fields=['password'])
        created_count = 0
        for index, (sku, name, brand_name, category_name, principal_code, pieces, price) in enumerate(PRODUCTS):
            principal, _ = Principal.objects.get_or_create(code=principal_code, defaults={'name': f'{principal_code} Demo Distribution'})
            brand, _ = Brand.objects.get_or_create(name=brand_name)
            category, _ = Category.objects.get_or_create(name=category_name)
            product, created = Product.objects.get_or_create(sku=sku, defaults={
                'name': name, 'principal': principal, 'brand': brand, 'category': category,
                'packaging': f'{pieces} PCS / CTN', 'description': 'Dummy catalog data for development.',
                'last_delivery_date': date(2026, 12, 1) - timedelta(days=index * 2),
                'is_new': index < 4, 'is_promo': index in (4, 5, 10, 12, 17),
                'reorder_level': 100,
            })
            created_count += created
            # The four reference samples were created by the earlier setup.
            # Replace their demo metadata, preserving all stock and audit history.
            if product.description.startswith('Sample transcribed from reference image.'):
                product.name, product.principal = name, principal
                product.description = 'Dummy catalog data for development.'
                product.reorder_level = 100
                product.save(update_fields=['name', 'principal', 'description', 'reorder_level', 'updated_at'])
            if not product.units.exists():
                ProductUnit.objects.create(product=product, code='CTN', pieces_per_unit=pieces, price=Decimal(price))
            ProductUnit.objects.get_or_create(product=product, code='PCS', defaults={
                'pieces_per_unit': 1, 'price': (Decimal(price) / pieces).quantize(Decimal('0.01')),
            })
            if product.stock_on_hand == 0 and not product.stock_movements.exists():
                quantity = [0, 36, 84, 120, 250, 480, 720, 960][index % 8]
                if quantity:
                    adjust_stock(product=product, quantity=quantity, user=operator,
                                 reference='DEMO-OPENING', notes='Dummy opening inventory from seed.py')
        seed_roles()
        return created_count


def seed_roles():
    from inventory.models import UserRole
    return UserRole.objects.get_or_create(email='jorenlee.luna@lsu.edu.ph', defaults={
        'name': 'Jo Renlee S. Luna', 'role': UserRole.Role.SUPER_ADMIN,
    })


def configure_ui():
    from django.contrib.auth import get_user_model
    from django.contrib.auth.models import Permission
    from rest_framework.authtoken.models import Token

    user, created = get_user_model().objects.get_or_create(username='inventory_reader')
    if user.is_staff or user.is_superuser:
        raise RuntimeError('inventory_reader must be a read-only service account.')
    if created:
        user.set_unusable_password()
        user.save(update_fields=['password'])
    user.user_permissions.set(Permission.objects.filter(
        content_type__app_label='products', codename__in=[
            'view_product', 'view_principal', 'view_category', 'view_brand',
        ],
    ))
    token, _ = Token.objects.get_or_create(user=user)
    env_path = Path(__file__).resolve().parent.parent / 'ui' / '.env'
    if not env_path.parent.is_dir():
        raise RuntimeError('Expected sibling ui directory was not found.')
    lines = env_path.read_text(encoding='utf-8').splitlines() if env_path.exists() else []
    values = {'NUXT_INVENTORY_API_BASE': 'http://127.0.0.1:8000', 'NUXT_INVENTORY_API_TOKEN': token.key}
    lines = [line for line in lines if line.split('=', 1)[0].strip() not in values]
    env_path.write_text('\n'.join(lines + [f'{key}={value}' for key, value in values.items()]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--configure-ui', action='store_true')
    args = parser.parse_args()
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
    import django
    django.setup()
    count = seed_inventory()
    print(f'Created {count} products; demo catalog contains 20 SKUs. Existing stock history preserved.')
    if args.configure_ui:
        configure_ui()
        print('Configured sibling Nuxt UI service connection. Restart its dev server to load .env changes.')
