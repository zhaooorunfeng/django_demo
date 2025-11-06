from django.db import models
from django.db.models import CharField, ForeignKey, IntegerField, DateTimeField, BooleanField
from encrypted_model_fields.fields import EncryptedCharField


class City(models.Model):
    name = CharField('城市名称', max_length=64, null=True, blank=True)

    class Meta:
        verbose_name = '城市'


class ComputerRoom(models.Model):
    name = CharField('机房名称', max_length=64, null=True, blank=True)

    class Meta:
        verbose_name = '机房'


class Host(models.Model):
    inner_ip = CharField('IP地址', max_length=64, null=True, blank=True)
    root_password = EncryptedCharField('root密码', max_length=64, null=True, blank=True)
    city = ForeignKey(City, on_delete=models.CASCADE)
    computer_room = ForeignKey(ComputerRoom, on_delete=models.CASCADE)
    safe_password = BooleanField('密码是否安全', default=True)

    class Meta:
        verbose_name = '主机'


class CountData(models.Model):
    city_name = CharField('城市名称', max_length=64, null=True, blank=True)
    computer_room_name = CharField('机房名称', max_length=64, null=True, blank=True)
    host_count = IntegerField('主机数量', null=True, blank=True)
    generate_time = DateTimeField('生成时间', auto_now_add=True)

    class Meta:
        verbose_name = '统计表'
