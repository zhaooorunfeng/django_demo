import logging

from celery import shared_task
from host_management.models import City, ComputerRoom, Host, CountData
from host_management.utils import RemotePasswordChanger

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("celery")


# 每隔8小时随机修改每台主机的密码并加密记录
@shared_task
def update_password():
    hosts_data = []
    for host in Host.objects.all():
        client = RemotePasswordChanger(hostname=host.inner_ip)
        new_password = client.generate_secure_password()
        if client.connect_with_password('root', host.root_password):
            client.change_root_password(new_password, host.root_password)
            if client.verify_password_change('root', new_password):
                host.root_password = new_password
                host.safe_password = True
            else:
                host.safe_password = False
        else:
            host.safe_password = False
        hosts_data.append(host)
    Host.objects.bulk_update(hosts_data, ['root_password', 'safe_password'])


# 每天 00:00 按城市和机房维度统计主机数量，并把统计数据写入数据库
@shared_task
def count_hosts():
    count_data = []
    for city in City.objects.all():
        for room in ComputerRoom.objects.all():
            host_count = Host.objects.filter(city=city, computer_room=room).count()
            count_data.append(CountData(city_name=city.name, computer_room=room.name, host_count=host_count))
    CountData.objects.bulk_create(count_data)
