from rest_framework.routers import SimpleRouter
from .views import MensajeViewSet

router = SimpleRouter()
router.register(r"contacto", MensajeViewSet, basename="contacto")

urlpatterns = router.urls