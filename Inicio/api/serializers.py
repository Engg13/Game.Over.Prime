from rest_framework import serializers
from ..models import (
    Producto, Marca, TipoProd, Modelo,
    Venta, Detalle, Usuario
)

class MarcaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Marca
        fields = ["idMarca", "nombreMarca"]

class TipoProdSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoProd
        fields = ["idTiporod", "nombreTipoProd"]

class ModeloSerializer(serializers.ModelSerializer):
    marca = MarcaSerializer(read_only=True)
    marca_id = serializers.PrimaryKeyRelatedField(
        queryset=Marca.objects.all(), source="marca", write_only=True
    )

    class Meta:
        model = Modelo
        fields = ["idModelo", "nombreModelo", "marca", "marca_id"]

class ProductoSerializer(serializers.ModelSerializer):
    marca = MarcaSerializer(read_only=True)
    marca_id = serializers.PrimaryKeyRelatedField(
        queryset=Marca.objects.all(), source="marca", write_only=True
    )
    tipoprod = TipoProdSerializer(read_only=True)
    tipoprod_id = serializers.PrimaryKeyRelatedField(
        queryset=TipoProd.objects.all(), source="tipoprod", write_only=True
    )

    class Meta:
        model = Producto
        fields = [
            "idProducto", "nombreProducto", "precioProducto", "especificacionProd",
            "stockProd", "imagenProd", "marca", "marca_id", "tipoprod", "tipoprod_id"
        ]

# --- Ventas ---
class UsuarioMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ["username", "nombre", "apellido", "email"]

class DetalleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Detalle
        fields = ["idDetalle", "cantidad", "subTotal", "producto", "venta"]

class VentaSerializer(serializers.ModelSerializer):
    usuario = UsuarioMiniSerializer(read_only=True)

    class Meta:
        model = Venta
        fields = ["idVenta", "fechaVenta", "usuario"]
