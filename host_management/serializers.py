from rest_framework.serializers import ModelSerializer
from host_management.models import Host, City, ComputerRoom, CountData


class HostSerializer(ModelSerializer):
    class Meta:
        model = Host
        fields = ['inner_ip']

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['computer_room'] = instance.computer_room.name
        representation['city'] = instance.city.name
        return representation


class CitySerializer(ModelSerializer):
    class Meta:
        model = City
        fields = '__all__'


class ComputerRoomSerializer(ModelSerializer):
    class Meta:
        model = ComputerRoom
        fields = '__all__'


class CountDataSerializer(ModelSerializer):
    class Meta:
        model = CountData
        fields = '__all__'
