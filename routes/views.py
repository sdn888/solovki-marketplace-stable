from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Route, Waypoint
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator

def route_list(request):
    routes = Route.objects.filter(is_active=True).prefetch_related('tips', 'waypoints')
    return render(request, 'routes/route_list.html', {'routes': routes})

def route_detail(request, pk):
    route = get_object_or_404(Route, pk=pk, is_active=True)
    waypoints = route.waypoints.all().order_by('order').prefetch_related('images')
    tips = route.tips.all().order_by('order')
    return render(request, 'routes/route_detail.html', {
        'route': route,
        'waypoints': waypoints,
        'tips': tips
    })

def route_geojson(request, pk):
    route = get_object_or_404(Route, pk=pk)
    waypoints = route.waypoints.all().order_by('order')

    features = []

    # Добавляем точки маршрута
    for waypoint in waypoints:
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [waypoint.longitude, waypoint.latitude]
            },
            "properties": {
                "name": waypoint.name,
                "type": waypoint.waypoint_type,
                "order": waypoint.order,
                "description": waypoint.description,
                "stay_minutes": waypoint.estimated_stay_minutes
            }
        })

    # Добавляем линию маршрута (если есть координаты)
    if waypoints.count() > 1:
        coordinates = [[wp.longitude, wp.latitude] for wp in waypoints]
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "LineString",
                "coordinates": coordinates
            },
            "properties": {
                "name": f"Маршрут: {route.title}",
                "color": "#3388ff",
                "weight": 4
            }
        })

    geojson = {
        "type": "FeatureCollection",
        "features": features
    }

    return JsonResponse(geojson)


def manager_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.is_manager(),
        login_url='/login/'
    )
    if function:
        return actual_decorator(function)
    return actual_decorator


def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.is_admin(),
        login_url='/login/'
    )
    if function:
        return actual_decorator(function)
    return actual_decorator


# Панель управления для менеджеров
@method_decorator([login_required, manager_required], name='dispatch')
class ManagerDashboardView(TemplateView):
    template_name = 'routes/manager_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Статистика для менеджера
        context['total_routes'] = Route.objects.count()
        context['active_routes'] = Route.objects.filter(is_active=True).count()
        context['total_waypoints'] = Waypoint.objects.count()
        return context


# Панель управления для администраторов
@method_decorator([login_required, admin_required], name='dispatch')
class AdminDashboardView(TemplateView):
    template_name = 'routes/admin_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from users.models import CustomUser
        context['total_users'] = CustomUser.objects.count()
        context['managers_count'] = CustomUser.objects.filter(role='manager').count()
        context['admins_count'] = CustomUser.objects.filter(role='admin').count()
        return context

def debug_images(request):
    routes = Route.objects.filter(is_active=True).prefetch_related(
        'route_images',
        'waypoints__images'
    )
    return render(request, 'debug_images.html', {'routes': routes})