from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MarcaViewSet, TipoProdViewSet, ModeloViewSet, ProductoViewSet,
    VentaViewSet, DetalleViewSet
)

router = DefaultRouter()
# API 1: Catálogo
router.register(r"catalogo/marcas",     MarcaViewSet,    basename="marca")
router.register(r"catalogo/tipos",      TipoProdViewSet, basename="tipoprod")
router.register(r"catalogo/modelos",    ModeloViewSet,   basename="modelo")
router.register(r"catalogo/productos",  ProductoViewSet, basename="producto")
# API 2: Ventas
router.register(r"ventas",              VentaViewSet,    basename="venta")
router.register(r"detalles",            DetalleViewSet,  basename="detalle")

urlpatterns = [path("", include(router.urls))]

