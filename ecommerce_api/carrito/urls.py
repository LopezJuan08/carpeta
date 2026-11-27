from rest_framework.routers import SimpleRouter
from .views import CarritoViewSet

router = SimpleRouter()
router.register(r"carritos", CarritoViewSet, basename="carrito")

urlpatterns = router.urls