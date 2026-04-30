from django.urls import path
from .views import GenerarPlanIAView, ListaReportesView, MatrizNecesidadesView, PlanDetalleView, RecomendacionesIAListView, descargar_reporte_pdf

urlpatterns = [
    # Frontend: Matriz de necesidades
    path('matriz/', MatrizNecesidadesView.as_view(), name='matriz_necesidades'),
    path('plan/<int:pk>/', PlanDetalleView.as_view(), name='plan_detalle'),
    path('reportes/', ListaReportesView.as_view(), name='reporte_list'),
    path('reporte-pdf/<int:pk>/', descargar_reporte_pdf, name='descargar_pdf'),
    path('recomendaciones/', RecomendacionesIAListView.as_view(), name='recomendaciones_list'),
    
    # API: Lógica de IA
    path('api/generar-plan/<int:evaluacion_id>/', GenerarPlanIAView.as_view(), name='generar_plan_ia'),
]