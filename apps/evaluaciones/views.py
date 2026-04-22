from rest_framework.views import APIView
from rest_framework.response import Response
from .services import obtener_metricas_por_carrera, obtener_ranking_necesidades
from django.shortcuts import render, redirect
from django.views import View
from .models import Evaluacion, DetalleEvaluacion, CriterioEvaluacion
from .forms import EvaluacionForm
from django.db import transaction
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView

class RegistrarEvaluacionView(View):
    template_name = 'evaluaciones/evaluacion_form.html'

    def get(self, request, docente_id=None):
        # Si viene un docente_id, lo pasamos como valor inicial al formulario
        initial_data = {}
        if docente_id:
            initial_data['docente'] = docente_id
            
        form = EvaluacionForm(initial=initial_data)
        criterios = CriterioEvaluacion.objects.filter(estado=True)
        return render(request, self.template_name, {'form': form, 'criterios': criterios})

    @transaction.atomic
    def post(self, request, docente_id=None):
        form = EvaluacionForm(request.POST)
        criterios = CriterioEvaluacion.objects.filter(estado=True)
        
        if form.is_valid():
            try:
                # Guardamos la evaluación base
                evaluacion = form.save(commit=False)
                
                # Procesamos los puntajes de cada criterio enviados desde el form
                total_puntaje = 0
                detalles_a_crear = []
                
                for criterio in criterios:
                    puntaje = request.POST.get(f'criterio_{criterio.id}')
                    if puntaje:
                        val_puntaje = float(puntaje)
                        total_puntaje += val_puntaje
                        detalles_a_crear.append(DetalleEvaluacion(
                            evaluacion=evaluacion,
                            criterio=criterio,
                            puntaje=val_puntaje
                        ))
                
                # Calcular el promedio general
                if criterios.count() > 0:
                    evaluacion.promedio_general = total_puntaje / criterios.count()
                
                evaluacion.save()
                
                # Guardamos todos los detalles en bloque
                DetalleEvaluacion.objects.bulk_create(detalles_a_crear)

                # Notificación de éxito
                messages.success(request, "¡Evaluación guardada correctamente!")
                
                return redirect('docente_list') # Redirigimos al listado si es exitoso
            
            except Exception as e:
                messages.error(request, f"Error al guardar: {str(e)}")
        else:
            # Manejo amigable de errores globales (como el duplicado)
            for error in form.non_field_errors():
                if "already exists" in str(error).lower():
                    messages.error(request, "Aviso: Este docente ya ha sido evaluado por este estudiante en el periodo seleccionado. No se permiten duplicados.")
                else:
                    messages.error(request, f"Nota: {error}")
            
            # Errores de campos específicos
            for field, errors in form.errors.items():
                if field != '__all__': 
                    nombre_campo = form.fields[field].label
                    for error in errors:
                        messages.error(request, f"Campo '{nombre_campo}': {error}")
            
        return render(request, self.template_name, {'form': form, 'criterios': criterios})

class ReporteCarreraView(APIView):
    def get(self, request, carrera_id):
        data = obtener_metricas_por_carrera(carrera_id)
        return Response(data)

class RankingNecesidadesView(APIView):
    """
    Módulo 5: Reporte de ranking de necesidades de capacitación.
    """
    def get(self, request):
        ranking = obtener_ranking_necesidades()
        return Response(ranking)
    
    
class EvaluacionesPendientesView(ListView):
    model = Evaluacion
    template_name = 'evaluaciones/evaluaciones_list.html'
    context_object_name = 'evaluaciones'
    
    def get_queryset(self):
        return Evaluacion.objects.all().order_by('-fecha')
    

class CriterioListView(ListView):
    model = CriterioEvaluacion
    template_name = 'evaluaciones/criterio_list.html'
    context_object_name = 'criterios'

class CriterioCreateView(CreateView):
    model = CriterioEvaluacion
    template_name = 'evaluaciones/criterio_form.html'
    fields = ['nombre_criterio', 'descripcion', 'peso', 'estado']
    success_url = reverse_lazy('criterio_list')

class CriterioUpdateView(UpdateView):
    model = CriterioEvaluacion
    template_name = 'evaluaciones/criterio_form.html'
    fields = ['nombre_criterio', 'descripcion', 'peso', 'estado']
    success_url = reverse_lazy('criterio_list')