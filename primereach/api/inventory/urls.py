from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('roles', views.UserRoleViewSet)
router.register('principals', views.PrincipalViewSet)
router.register('categories', views.CategoryViewSet)
router.register('brands', views.BrandViewSet)
router.register('products', views.ProductViewSet)
router.register('product-units', views.ProductUnitViewSet)
router.register('stock-movements', views.StockMovementViewSet)
urlpatterns = router.urls
