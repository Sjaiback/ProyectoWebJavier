from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
# 1. IMPORTACIONES LIMPIAS (Quitamos Catalogo porque ya está unificado en Producto)
from .models import Cliente, Producto, Pedido, Material

admin.site.register(Cliente)
admin.site.register(Producto)

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    # Dejamos tus columnas limpias y funcionales
    list_display = ('codigo_rastreo', 'cliente', 'producto', 'precio_total', 'adelanto', 'get_saldo', 'color_estado')
    list_filter = ('estado', 'producto', 'fecha_creacion')
    search_fields = ('codigo_rastreo', 'cliente__nombre')
    
    # Mantenemos tu acción masiva para cambiar estados en un clic
    actions = ['marcar_como_listo']

    # Muestra el saldo pendiente calculado
    def get_saldo(self, obj):
        return f"S/. {obj.saldo_pendiente:.2f}"
    get_saldo.short_description = "Saldo Pendiente"

    # Tu semáforo inteligente de estados con la alerta de cobros
    def color_estado(self, obj):
        if obj.alerta_cobro:
            return format_html(
                '<span style="background-color: #c0392b; color: white; padding: 5px 10px; border-radius: 4px; font-weight: bold; display: inline-block;">{}</span>',
                "⚠️ Por Cobrar"
            )
        colores = {
            'ESPERA': '#f1c40f',  # Amarillo
            'TALLER': '#e67e22',  # Naranja
            'LISTO': '#2ecc71',   # Verde
        }
        color = colores.get(obj.estado, '#7f8c8d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 4px; font-weight: bold; display: inline-block;">{}</span>',
            color, obj.get_estado_display()
        )
    color_estado.short_description = "Estado actual"

    # TU ACCIÓN MASIVA: MARCAR COMO LISTO
    @admin.action(description="📥 Marcar seleccionados como LISTO PARA RECOJO")
    def marcar_como_listo(self, request, queryset):
        filas_actualizadas = queryset.update(estado='LISTO')
        self.message_user(
            request, 
            f"¡Listo! Se actualizaron {filas_actualizadas} pedidos al estado 'Listo para recojo'.", 
            messages.SUCCESS
        )

# 2. REGISTRAMOS EL MÓDULO DE MATERIALES (Quitamos la línea de Catalogo)
admin.site.register(Material)  # Para que salga el botón "+" en la sección de materiales

# Títulos de tu Panel
admin.site.site_header = "Sistema Taller El Ruso"
admin.site.index_title = "Panel de Control de Pedidos"