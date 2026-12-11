from rest_framework.routers import DefaultRouter
from .views import CategoriaViewSet, GeneroViewSet, NoticiaViewSet, PeliculaViewSet, ReservaViewSet

router = DefaultRouter()
router.register('categorias', CategoriaViewSet, basename='categoria')
router.register('generos', GeneroViewSet, basename='genero')
router.register('noticias', NoticiaViewSet, basename='noticia')
router.register('peliculas', PeliculaViewSet, basename='pelicula')
router.register('reservas', ReservaViewSet, basename='reserva')

urlpatterns = router.urls
