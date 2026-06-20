from django.db import models
import uuid

class Cliente(models.Model):
    nombre = models.CharField(max_length=150, verbose_name="Nombre Completo")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono / WhatsApp", blank=True, null=True)
    dni_ruc = models.CharField(max_length=20, verbose_name="DNI o RUC", blank=True, null=True)

    def __str__(self):
        return self.nombre


class Material(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Material")

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materiales"

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Producto (Ej: Toldera 2x3)")
    # Regresamos el campo a su nombre limpio 'material'
    material = models.ForeignKey(Material, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Material")
    color = models.CharField(max_length=50, verbose_name="Color / Combinación")
    precio_base = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Base (S/.)")
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True, verbose_name="Foto del Producto")
    
    # NUEVOS CAMPOS DEL CATÁLOGO INTEGRADOS AQUÍ:
    descripcion_comercial = models.TextField(blank=True, null=True, verbose_name="Descripción para la Web")
    mostrar_en_web = models.BooleanField(default=False, verbose_name="¿Publicar en Catálogo Web?")
    precio_oferta = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Precio Catálogo Web (S/.) (Opcional)")

    def __str__(self):
        material_nombre = self.material.nombre if self.material else "Sin material"
        return f"{self.nombre} - {material_nombre} ({self.color})"


class Pedido(models.Model):
    ESTADOS_CHOICES = [
        ('ESPERA', 'En espera 🟡'),
        ('TALLER', 'En taller 🟠'),
        ('LISTO', 'Listo para recojo 🟢'),
    ]

    codigo_rastreo = models.CharField(max_length=10, unique=True, editable=False, verbose_name="Código T-")
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, verbose_name="Cliente")
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True, verbose_name="Producto/Servicio")
    descripcion_detallada = models.TextField(blank=True, null=True, verbose_name="Especificaciones (Medidas, tubos, etc.)")
    
    precio_total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Total (S/.)")
    adelanto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Adelanto (S/.)")
    
    estado = models.CharField(max_length=10, choices=ESTADOS_CHOICES, default='ESPERA', verbose_name="Estado del Pedido")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    @property
    def saldo_pendiente(self):
        return self.precio_total - self.adelanto

    @property
    def alerta_cobro(self):
        return self.estado == 'LISTO' and self.saldo_pendiente > 0

    def save(self, *args, **kwargs):
        if not self.codigo_rastreo:
            self.codigo_rastreo = f"T-{uuid.uuid4().hex[:4].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.codigo_rastreo} - {self.cliente.nombre}"