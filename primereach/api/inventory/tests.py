from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import Permission

from .models import Brand, Category, Principal, Product, ProductUnit, StockMovement
from .services import adjust_stock


class InventoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser('testadmin', password='test-password-594!')
        cls.user = get_user_model().objects.create_user('regular', password='test-password-594!')
        cls.principal = Principal.objects.create(code='TEST', name='Test Principal')
        cls.brand = Brand.objects.create(name='Babble Joe')
        cls.category = Category.objects.create(name='Candies')
        cls.product = Product.objects.create(
            sku='BJFUN', name='Fun Mix Bubble Gum', principal=cls.principal,
            brand=cls.brand, category=cls.category, is_new=True, reorder_level=5,
        )
        ProductUnit.objects.create(product=cls.product, code='CTN', pieces_per_unit=1500, price=Decimal('1157.95'))

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.admin)

    def test_inventory_is_staff_only(self):
        self.api.force_authenticate(None)
        self.assertIn(self.api.get('/api/products/').status_code, (401, 403))
        self.api.force_authenticate(self.user)
        self.assertEqual(self.api.get('/api/products/').status_code, 403)

    def test_search_filters_prices_and_low_stock(self):
        response = self.api.get('/api/products/', {'search': 'BJFUN', 'is_new': 'true', 'category': self.category.pk, 'low_stock': 'true'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        product = response.data['results'][0]
        self.assertEqual(product['currency'], 'PHP')
        self.assertEqual(product['units'][0]['price'], '1157.95')
        self.assertEqual(product['units'][0]['pieces_per_unit'], 1500)
        self.assertEqual(self.api.get('/api/products/', {'is_promo': 'true'}).data['count'], 0)
        self.assertEqual(self.api.get('/api/products/', {'brand': 'bad'}).status_code, 400)
        self.assertEqual(self.api.get('/api/products/', {'is_new': 'bad'}).status_code, 400)

    def test_receipts_and_issues_have_audit_history(self):
        url = f'/api/products/{self.product.pk}/adjust-stock/'
        for quantity in (20, -8):
            response = self.api.post(url, {'quantity': quantity, 'reference': 'DELIVERY-1'}, format='json')
            self.assertEqual(response.status_code, 201)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_on_hand, 12)
        self.assertEqual(StockMovement.objects.count(), 2)
        self.assertEqual(StockMovement.objects.first().created_by, self.admin)

    def test_invalid_stock_changes_leave_balance_and_history_unchanged(self):
        url = f'/api/products/{self.product.pk}/adjust-stock/'
        for quantity in (-1, 0, '1.5'):
            self.assertEqual(self.api.post(url, {'quantity': quantity}, format='json').status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_on_hand, 0)
        self.assertFalse(StockMovement.objects.exists())
        with self.assertRaises(ValidationError):
            adjust_stock(product=self.product, quantity=True, user=self.admin)

    def test_stock_balance_cannot_be_edited_directly(self):
        response = self.api.patch(f'/api/products/{self.product.pk}/', {'stock_on_hand': 500}, format='json')
        self.assertEqual(response.status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_on_hand, 0)
        self.assertEqual(self.api.delete(f'/api/products/{self.product.pk}/').status_code, 405)

    def test_stock_history_is_read_only(self):
        movement = adjust_stock(product=self.product, quantity=5, user=self.admin)
        self.assertEqual(self.api.patch(f'/api/stock-movements/{movement.pk}/', {'quantity': 100}).status_code, 405)
        self.assertEqual(self.api.delete(f'/api/stock-movements/{movement.pk}/').status_code, 405)

    def test_unique_sku_and_valid_unit_pricing(self):
        response = self.api.post('/api/products/', {
            'sku': 'BJFUN', 'name': 'Duplicate', 'principal': self.principal.pk,
            'category': self.category.pk, 'brand': self.brand.pk,
        }, format='json')
        self.assertEqual(response.status_code, 400)
        for fields in ({'price': '-1', 'pieces_per_unit': 1}, {'price': '10', 'pieces_per_unit': 0}):
            response = self.api.post('/api/product-units/', {'product': self.product.pk, 'code': 'PACK', **fields}, format='json')
            self.assertEqual(response.status_code, 400)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ProductUnit.objects.create(product=self.product, code='INVALID', price=-1)

    def test_admin_login_and_stock_entry(self):
        self.assertTrue(self.client.login(username='testadmin', password='test-password-594!'))
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.get('/admin/products/product/').status_code, 200)
        response = self.client.post('/admin/products/stockmovement/add/', {
            'product': self.product.pk, 'quantity': 15, 'reference': 'ADMIN-1', 'notes': '', '_save': 'Save',
        })
        self.assertEqual(response.status_code, 302)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_on_hand, 15)
        self.assertEqual(StockMovement.objects.count(), 1)
        response = self.client.post('/admin/products/stockmovement/add/', {
            'product': self.product.pk, 'quantity': -16, 'reference': '', 'notes': '', '_save': 'Save',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Insufficient stock')
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_on_hand, 15)

    def test_sample_seed_preserves_existing_products_and_stock(self):
        adjust_stock(product=self.product, quantity=7, user=self.admin)
        call_command('seed_catalog', verbosity=0)
        call_command('seed_catalog', verbosity=0)
        self.assertEqual(Product.objects.count(), 20)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Fun Mix Bubble Gum')
        self.assertEqual(self.product.stock_on_hand, 7)

    def test_read_only_service_token_and_placeholder(self):
        self.user.user_permissions.add(Permission.objects.get(codename='view_product', content_type__app_label='products'))
        token = Token.objects.create(user=self.user)
        self.api.force_authenticate(None)
        self.api.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.api.get('/api/products/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['results'][0]['image_url'].endswith('/static/inventory/no-image.svg'))
        self.assertEqual(self.api.post('/api/products/', {}, format='json').status_code, 403)
        self.assertEqual(self.api.post(f'/api/products/{self.product.pk}/adjust-stock/', {'quantity': 1}).status_code, 403)
        self.assertEqual(self.api.get('/api/stock-movements/').status_code, 403)

    def test_seed_does_not_repeat_opening_balances(self):
        from seed import seed_inventory
        seed_inventory()
        balances = dict(Product.objects.values_list('sku', 'stock_on_hand'))
        count = StockMovement.objects.count()
        seed_inventory()
        self.assertEqual(dict(Product.objects.values_list('sku', 'stock_on_hand')), balances)
        self.assertEqual(StockMovement.objects.count(), count)
        self.assertEqual(Product.objects.count(), 20)
