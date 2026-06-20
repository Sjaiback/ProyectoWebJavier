from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Pedido, Producto, Material
from django.contrib import messages

# ==========================================================================
# 1. VISTAS PÚBLICAS (ACCESO PARA CLIENTES EN LA WEB)
# ==========================================================================

# Coincide exacto con: views.rastreo_pedido
def rastreo_pedido(request):
    pedido = None
    error_msg = None
    
    if request.method == 'POST':
        codigo = request.POST.get('codigo_rastreo', '').strip().upper()
        if codigo:
            try:
                pedido = Pedido.objects.get(codigo_rastreo=codigo)
            except Pedido.DoesNotExist:
                error_msg = "No se encontró ningún pedido con ese código. Verifica e intenta de nuevo."
    
    return render(request, 'taller/rastreo.html', {'pedido': pedido, 'error_msg': error_msg})


# Coincide exacto con: views.catalogo_publico
def catalogo_publico(request):
    # Filtra los productos unificados que tengan el check activo
    productos = Producto.objects.filter(mostrar_en_web=True)
    return render(request, 'taller/catalogo.html', {'productos': productos})


# ==========================================================================
# 2. VISTAS PRIVADAS (ACCESO RESTRINGIDO - /GESTIONAR/)
# ==========================================================================

@login_required
def panel_gestion(request):
    # 1. Traer datos para el control de pedidos y saldos
    pedidos_activos = Pedido.objects.exclude(estado='LISTO').order_by('fecha_creacion')
    pedidos_listos = Pedido.objects.filter(estado='LISTO').order_by('-fecha_creacion')
    materiales = Material.objects.all()

    # 2. Lógica para procesar la subida de un nuevo producto desde el panel personalizado
    if request.method == 'POST' and 'crear_producto' in request.POST:
        nombre = request.POST.get('nombre')
        material_id = request.POST.get('material')
        color = request.POST.get('color')
        precio_base = request.POST.get('precio_base')
        descripcion_comercial = request.POST.get('descripcion_comercial')
        mostrar_web = request.POST.get('mostrar_en_web') == 'on'
        precio_oferta = request.POST.get('precio_oferta') or None
        imagen = request.FILES.get('imagen')

        material = Material.objects.get(id=material_id) if material_id else None

        nuevo_prod = Producto.objects.create(
            nombre=nombre,
            material=material,
            color=color,
            precio_base=precio_base,
            descripcion_comercial=descripcion_comercial,
            mostrar_en_web=mostrar_web,
            precio_oferta=precio_oferta,
            imagen=imagen
        )
        messages.success(request, f"¡Producto '{nuevo_prod.nombre}' guardado correctamente!")
        return redirect('panel_gestion')

    context = {
        'pedidos_activos': pedidos_activos,
        'pedidos_listos': pedidos_listos,
        'materiales': materiales,
    }
    return render(request, 'taller/panel_gestion.html', context)


@login_required
def cambiar_estado_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    nuevo_estado = request.GET.get('estado')
    if nuevo_estado in ['ESPERA', 'TALLER', 'LISTO']:
        pedido.estado = nuevo_estado
        pedido.save()
        messages.success(request, f"Pedido {pedido.codigo_rastreo} actualizado a {pedido.get_estado_display()}")
    return redirect('panel_gestion')