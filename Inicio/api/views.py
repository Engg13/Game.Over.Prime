from django.db import transaction
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response

from ..models import (
    Producto, Marca, TipoProd, Modelo,
    Venta, Detalle, Usuario
)
from .serializers import (
    ProductoSerializer, MarcaSerializer, TipoProdSerializer, ModeloSerializer,
    VentaSerializer, DetalleSerializer
)

# -------- API 1: CATÁLOGO --------
class MarcaViewSet(viewsets.ModelViewSet):
    queryset = Marca.objects.all().order_by("idMarca")
    serializer_class = MarcaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class TipoProdViewSet(viewsets.ModelViewSet):
    queryset = TipoProd.objects.all().order_by("idTiporod")
    serializer_class = TipoProdSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class ModeloViewSet(viewsets.ModelViewSet):
    queryset = Modelo.objects.select_related("marca").all().order_by("idModelo")
    serializer_class = ModeloSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related("marca", "tipoprod").all().order_by("-idProducto")
    serializer_class = ProductoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nombreProducto", "especificacionProd"]
    ordering_fields = ["precioProducto", "stockProd", "idProducto"]

    def get_queryset(self):
        qs = super().get_queryset()
        marca = self.request.query_params.get("marca")        # idMarca
        tipo  = self.request.query_params.get("tipoprod")     # idTiporod
        pmin  = self.request.query_params.get("min")
        pmax  = self.request.query_params.get("max")
        if marca:
            qs = qs.filter(marca_id=marca)
        if tipo:
            qs = qs.filter(tipoprod_id=tipo)
        if pmin:
            qs = qs.filter(precioProducto__gte=pmin)
        if pmax:
            qs = qs.filter(precioProducto__lte=pmax)
        return qs

# -------- API 2: VENTAS (Venta + Detalle) --------
class VentaViewSet(viewsets.ModelViewSet):
    queryset = Venta.objects.select_related("usuario").all().order_by("-idVenta")
    serializer_class = VentaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=False, methods=["post"])
    @transaction.atomic
    def crear_con_detalle(self, request):
        data = request.data
        username = data.get("username")
        fecha = data.get("fechaVenta")
        items = data.get("items", [])

        if not username or not fecha or not items:
            return Response({"detail": "username, fechaVenta e items son obligatorios."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            usuario = Usuario.objects.get(pk=username)
        except Usuario.DoesNotExist:
            return Response({"detail": "Usuario no existe."}, status=404)

        venta = Venta.objects.create(fechaVenta=fecha, usuario=usuario)

        total = 0
        detalles = []
        for item in items:
            pid = item.get("producto_id")
            cant = int(item.get("cantidad", 0))
            if not pid or cant <= 0:
                transaction.set_rollback(True)
                return Response({"detail": "Cada item requiere producto_id y cantidad > 0."},
                                status=400)
            try:
                prod = Producto.objects.get(pk=pid)
            except Producto.DoesNotExist:
                transaction.set_rollback(True)
                return Response({"detail": f"Producto {pid} no existe."}, status=404)

            sub = prod.precioProducto * cant
            total += sub
            detalles.append(Detalle(venta=venta, producto=prod, cantidad=cant, subTotal=sub))

        Detalle.objects.bulk_create(detalles)

        # Respuesta: venta + detalles
        det_ser = DetalleSerializer(Detalle.objects.filter(venta=venta), many=True)
        ven_ser = self.get_serializer(venta)
        return Response({"venta": ven_ser.data, "detalles": det_ser.data, "total": total},
                        status=201)

class DetalleViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Solo lectura de detalles (por si quieres ver líneas por venta).
    Filtra por ?venta=<idVenta>
    """
    serializer_class = DetalleSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Detalle.objects.select_related("venta", "producto").all().order_by("-idDetalle")
        v = self.request.query_params.get("venta")
        if v:
            qs = qs.filter(venta_id=v)
        return qs
