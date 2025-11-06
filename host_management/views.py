from django.shortcuts import render
from rest_framework.decorators import action
from custom_respone import Success, Fail
from rest_framework.viewsets import ModelViewSet
from pythonping import ping
from host_management.models import Host, City, ComputerRoom, CountData
from host_management.serializers import HostSerializer, CountDataSerializer


# Create your views here.
class HostViewSet(ModelViewSet):
    queryset = Host.objects.all()
    serializer_class = HostSerializer

    @action(detail=True, methods=['get'], url_path='can_ping')
    def can_ping(self, request, *args, **kwargs):
        host = self.get_object()
        result = ping(host.inner_ip, count=4)
        if result.success():
            return Success()
        else:
            return Fail()

class CityViewSet(ModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer

class ComputerRoomViewSet(ModelViewSet):
    queryset = ComputerRoom.objects.all()
    serializer_class = ComputerRoomSerializer

class CountDataViewSet(ModelViewSet):
    queryset = CountData.objects.all()
    serializer_class = CountDataSerializer

