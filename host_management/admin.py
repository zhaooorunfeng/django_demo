from django.contrib import admin

from host_management.models import Host, ComputerRoom, CountData, City

# Register your models here.
admin.site.register(Host)
admin.site.register(City)
admin.site.register(ComputerRoom)
admin.site.register(CountData)
