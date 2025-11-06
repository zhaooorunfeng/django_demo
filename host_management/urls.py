from django.urls import path, include
from rest_framework.routers import DefaultRouter

from host_management import views

router = DefaultRouter()
router.register('host', views.HostViewSet, basename='host')
router.register('city', views.CityViewSet, basename='city')
router.register('computer_room', views.ComputerRoomViewSet, basename='computer_room')
router.register('count_data', views.CountDataViewSet, basename='host')

urlpatterns = [
    # ViewSet 路由（自动生成）
    path('', include(router.urls)),
]