import time
import logging
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings

logger = logging.getLogger('host_management')


class RequestTimingMiddleware(MiddlewareMixin):
    """请求耗时统计中间件"""

    def process_request(self, request):
        """请求开始时记录时间"""
        request.start_time = time.time()
        return None

    def process_response(self, request, response):
        """请求结束时计算耗时并记录"""
        if hasattr(request, 'start_time'):
            # 计算耗时（毫秒）
            duration = (time.time() - request.start_time) * 1000

            # 记录日志
            self._log_request(request, response, duration)

            # 添加响应头（可选）
            if getattr(settings, 'REQUEST_TIMING_ADD_HEADER', True):
                response['X-Request-Duration'] = f'{duration:.2f}ms'

    def _log_request(self, request, response, duration):
        """记录请求日志"""
        log_data = {
            'method': request.method,
            'path': request.path,
            'status': response.status_code,
            'duration_ms': round(duration, 2),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            'ip': self._get_client_ip(request),
            'user': getattr(request.user, 'username', 'anonymous') if hasattr(request.user,
                                                                              'username') else 'anonymous',
        }

        # 根据耗时和状态码决定日志级别
        if duration > 1000:  # 超过1秒
            logger.warning(f"慢请求: {log_data}")
        elif response.status_code >= 500:
            logger.error(f"服务器错误: {log_data}")
        elif response.status_code >= 400:
            logger.warning(f"客户端错误: {log_data}")
        else:
            logger.info(f"请求统计: {log_data}")


    def _get_client_ip(self, request):
        """获取客户端真实IP"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
