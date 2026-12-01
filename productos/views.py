import csv, io
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q,F,Sum,Count,DecimalField,ExpressionWrapper
from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponse,JsonResponse,Http404
from django.core.paginator import Paginator
from django.forms import modelform_factory
from django.views.decorators.http import require_POST
from .models import Producto,Movimiento,Categoria,Proveedor,Ubicacion,Auditoria
from .forms import ProductoForm,MovimientoForm
from .services import mover

def filtrados(request):
    qs=Producto.objects.select_related('categoria','proveedor','ubicacion').filter(activo=request.GET.get('estado')!='inactivo')
    q=request.GET.get('q','').strip()
    if q: qs=qs.filter(Q(nombre__icontains=q)|Q(sku__icontains=q)|Q(marca__icontains=q)|Q(modelo__icontains=q))
    estado=request.GET.get('estado')
    if estado=='agotado': qs=qs.filter(cantidad=0)
    if estado=='bajo': qs=qs.filter(cantidad__gt=0,cantidad__lte=F('stock_minimo'))
    if estado=='disponible': qs=qs.filter(cantidad__gt=F('stock_minimo'))
    for campo in ('categoria','proveedor','ubicacion'):
        val=request.GET.get(campo,'')
        if val.isdigit(): qs=qs.filter(**{campo+'_id':int(val)})
    orden={'nombre':'nombre','stock':'cantidad','precio':'-precio'}.get(request.GET.get('orden'),'nombre')
    return qs.order_by(orden,'pk')
@login_required
def inicio(request):
    qs=Producto.objects.filter(activo=True)
    stats=qs.aggregate(unidades=Sum('cantidad',default=0),valor=Sum(ExpressionWrapper(F('precio')*F('cantidad'),output_field=DecimalField(max_digits=20,decimal_places=2)),default=0))
    cats=list(qs.values('categoria__nombre').annotate(total=Count('id')).order_by('-total')[:8])
    for c in cats: c['porcentaje']=round(100*c['total']/max(qs.count(),1))
    return render(request,'productos/inicio.html',{'total':qs.count(),'unidades':stats['unidades'],'valor':stats['valor'],'bajo':qs.filter(cantidad__gt=0,cantidad__lte=F('stock_minimo')).count(),'agotado':qs.filter(cantidad=0).count(),'alertas':qs.filter(cantidad__lte=F('stock_minimo'))[:8],'movimientos':Movimiento.objects.select_related('producto','usuario')[:7],'categorias':cats})
@login_required
def lista_productos(request):
    page=Paginator(filtrados(request),12).get_page(request.GET.get('page'))
    params=request.GET.copy();params.pop('page',None)
    return render(request,'productos/lista.html',{'page':page,'productos':page.object_list,'params':params.urlencode(),'categorias':Categoria.objects.all(),'proveedores':Proveedor.objects.all(),'ubicaciones':Ubicacion.objects.all()})
@login_required
def detalle(request,pk):
    return render(request,'productos/detalle.html',{'p':get_object_or_404(Producto,pk=pk)})
@login_required
def editar(request,pk=None):
    permiso='productos.change_producto' if pk else 'productos.add_producto'
    if not request.user.has_perm(permiso): from django.core.exceptions import PermissionDenied; raise PermissionDenied
    p=get_object_or_404(Producto,pk=pk) if pk else None
    form=ProductoForm(request.POST or None,request.FILES or None,instance=p)
    if request.method=='POST' and form.is_valid():
        with transaction.atomic():
            obj=form.save(commit=False)
            if pk:
                campos=[f for f in form.Meta.fields if f != "imagen"]+["imagen","actualizado"]
                obj.save(update_fields=campos)
            else: obj.save()
            Auditoria.objects.create(usuario=request.user,accion=f'Producto {"editado" if pk else "creado"}: {obj.sku}')
            if not pk and form.cleaned_data.get('cantidad_inicial'): mover(obj,'entrada',form.cleaned_data['cantidad_inicial'],'Inventario inicial',request.user)
        messages.success(request,'Producto guardado correctamente.');return redirect('detalle',pk=obj.pk)
    return render(request,'productos/formulario.html',{'form':form,'titulo':'Editar producto' if pk else 'Nuevo producto'})
@permission_required('productos.delete_producto',raise_exception=True)
@require_POST
def eliminar(request,pk):
    with transaction.atomic():
        p=get_object_or_404(Producto,pk=pk)
        if p.activo and not Producto.objects.filter(pk=pk,cantidad=0,activo=True).update(activo=False): messages.error(request,'Debes retirar las existencias antes de desactivar.');return redirect('detalle',pk=pk)
        if not p.activo: Producto.objects.filter(pk=pk).update(activo=True)
        Auditoria.objects.create(usuario=request.user,accion=f'Estado modificado: {p.sku}')
    messages.success(request,'Estado actualizado.');return redirect('lista_productos')
@login_required
def movimientos(request):
    qs=Movimiento.objects.select_related('producto','usuario')
    if request.GET.get('tipo') in ('entrada','salida'): qs=qs.filter(tipo=request.GET['tipo'])
    return render(request,'productos/movimientos.html',{'page':Paginator(qs,20).get_page(request.GET.get('page')),'params':'tipo='+request.GET['tipo'] if request.GET.get('tipo') in ('entrada','salida') else ''})
@permission_required('productos.add_movimiento',raise_exception=True)
def nuevo_movimiento(request):
    form=MovimientoForm(request.POST or None,initial={'producto':request.GET.get('producto')})
    if request.method=='POST' and form.is_valid():
        try: mover(usuario=request.user,**form.cleaned_data)
        except ValidationError as e: form.add_error(None,e)
        else: messages.success(request,'Movimiento registrado.');return redirect('movimientos')
    return render(request,'productos/formulario.html',{'form':form,'titulo':'Registrar movimiento'})
@login_required
def catalogo(request,tipo):
    modelo={'categorias':Categoria,'proveedores':Proveedor,'ubicaciones':Ubicacion}.get(tipo)
    if not modelo: raise Http404
    permiso=f'productos.add_{modelo._meta.model_name}'
    form=modelform_factory(modelo,fields='__all__')(request.POST or None)
    puede=request.user.has_perm(permiso)
    if request.method=='POST':
        if not puede: from django.core.exceptions import PermissionDenied; raise PermissionDenied
        if form.is_valid(): form.save();messages.success(request,'Registro creado.');return redirect('catalogo',tipo=tipo)
    return render(request,'productos/catalogo.html',{'titulo':tipo.capitalize(),'items':modelo.objects.all(),'form':form,'puede':puede})
@permission_required('productos.view_auditoria',raise_exception=True)
def auditoria(request): return render(request,'productos/auditoria.html',{'page':Paginator(Auditoria.objects.select_related('usuario'),30).get_page(request.GET.get('page'))})
@login_required
def reportes(request): return render(request,'productos/reportes.html')
def safe(s):
    s=str(s or '');return "'"+s if s.lstrip().startswith(('=','+','-','@')) or s.startswith(('\t','\r','\n')) else s
@permission_required('productos.change_producto',raise_exception=True)
def exportar(request,formato='csv'):
    qs=filtrados(request)
    headers=['SKU','Nombre','Categoría','Costo RD$','Cantidad','Estado']
    rows=[[safe(p.sku),safe(p.nombre),safe(p.categoria.nombre if p.categoria else ''),p.precio,p.cantidad,p.estado] for p in qs]
    if formato=='json':
        r=JsonResponse({'moneda':'DOP','productos':[{'sku':p.sku,'nombre':p.nombre,'precio':str(p.precio),'cantidad':p.cantidad,'estado':p.estado} for p in qs]},json_dumps_params={'ensure_ascii':False});ext='json'
    elif formato=='xlsx':
        from openpyxl import Workbook
        from openpyxl.styles import Font,PatternFill
        w=Workbook();s=w.active;s.title='Inventario';s.append(headers)
        for row in rows:s.append(row)
        for cell in s[1]:cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='5548D9')
        for col,width in zip('ABCDEF',[18,38,24,18,14,18]):s.column_dimensions[col].width=width
        for cell in s['D'][1:]: cell.number_format='#,##0.00'
        s.freeze_panes='A2';s.auto_filter.ref=s.dimensions
        b=io.BytesIO();w.save(b);r=HttpResponse(b.getvalue(),content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');ext='xlsx'
    elif formato=='pdf':
        from reportlab.platypus import SimpleDocTemplate,Table,TableStyle,Paragraph,Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4,landscape
        from xml.sax.saxutils import escape
        b=io.BytesIO(); styles=getSampleStyleSheet(); data=[headers]+[[Paragraph(escape(format(x, ',.2f') if i == 3 else str(x)),styles['BodyText']) for i,x in enumerate(row)] for row in rows];t=Table(data,colWidths=[90,230,120,95,65,100],repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#5548D9')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f0f1f8')]),('VALIGN',(0,0),(-1,-1),'TOP')]));SimpleDocTemplate(b,pagesize=landscape(A4)).build([Paragraph('Nexus | Inventario',styles['Title']),Spacer(1,12),t]);r=HttpResponse(b.getvalue(),content_type='application/pdf');ext='pdf'
    elif formato=='csv':
        r=HttpResponse(content_type='text/csv; charset=utf-8');r.write('\ufeff');w=csv.writer(r);w.writerow(headers);w.writerows(rows);ext='csv'
    else: raise Http404
    r['Content-Disposition']=f'attachment; filename="inventario.{ext}"';return r
