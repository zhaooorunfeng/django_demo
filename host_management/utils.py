import paramiko
import logging
import secrets
import string
from typing import Tuple

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RemotePasswordChanger:
    """远程主机密码修改类"""

    def __init__(self, hostname: str, port: int = 22, timeout: int = 30):
        self.hostname = hostname
        self.port = port
        self.timeout = timeout
        self.ssh_client = None
        self.connected = False

    def connect_with_password(self, username: str, password: str) -> bool:
        """使用密码连接远程主机"""
        try:
            self.ssh_client = paramiko.SSHClient()
            self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            logger.info(f"正在连接 {username}@{self.hostname}:{self.port}")
            self.ssh_client.connect(
                hostname=self.hostname,
                port=self.port,
                username=username,
                password=password,
                timeout=self.timeout,
                look_for_keys=False
            )

            # 测试连接
            stdin, stdout, stderr = self.ssh_client.exec_command('echo "连接测试成功"')
            if stdout.channel.recv_exit_status() == 0:
                self.connected = True
                logger.info("✅ SSH连接成功")
                return True
            return False

        except paramiko.AuthenticationException:
            logger.error("❌ 认证失败，请检查用户名和密码")
            return False
        except paramiko.SSHException as e:
            logger.error(f"❌ SSH连接失败: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ 连接异常: {e}")
            return False

    def execute_command(self, command: str, sudo: bool = False, sudo_password: str = None) -> Tuple[bool, str, str]:
        """执行远程命令"""
        if not self.connected:
            return False, "", "未连接"

        try:
            if sudo and sudo_password:
                # 使用sudo执行命令
                full_command = f"echo '{sudo_password}' | sudo -S {command}"
            else:
                full_command = command

            stdin, stdout, stderr = self.ssh_client.exec_command(full_command, timeout=30)
            exit_code = stdout.channel.recv_exit_status()
            output = stdout.read().decode('utf-8', errors='ignore').strip()
            error = stderr.read().decode('utf-8', errors='ignore').strip()

            success = (exit_code == 0)
            return success, output, error

        except Exception as e:
            logger.error(f"命令执行失败: {e}")
            return False, "", str(e)

    def generate_secure_password(self, length: int = 16) -> str:
        """生成安全随机密码"""
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(characters) for _ in range(length))
        logger.info(f"🔐 生成密码: {password}")
        return password

    def change_user_password(self, username: str, new_password: str,
                             current_sudo_password: str = None) -> bool:
        """修改用户密码"""
        if not self.connected:
            logger.error("未连接到远程主机")
            return False

        logger.info(f"🔄 开始修改用户 {username} 的密码")

        logger.info("尝试使用chpasswd方法...")
        command = f"echo '{username}:{new_password}' | chpasswd"
        success, output, error = self.execute_command(command, sudo=True,
                                                      sudo_password=current_sudo_password)

        if success:
            logger.info("✅ chpasswd方法成功")
            return True

        return False

    def change_root_password(self, new_password: str, sudo_password: str) -> bool:
        """修改root密码"""
        return self.change_user_password('root', new_password, sudo_password)

    def verify_password_change(self, username: str, test_password: str) -> bool:
        """验证密码修改是否成功"""
        try:
            # 创建新的SSH连接测试新密码
            test_client = paramiko.SSHClient()
            test_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            test_client.connect(
                hostname=self.hostname,
                port=self.port,
                username=username,
                password=test_password,
                timeout=10
            )

            # 执行简单命令验证
            stdin, stdout, stderr = test_client.exec_command('whoami')
            current_user = stdout.read().decode().strip()
            test_client.close()

            if current_user == username:
                logger.info(f"✅ 密码验证成功 - 用户 {username} 可以正常登录")
                return True
            else:
                logger.error("❌ 密码验证失败")
                return False

        except paramiko.AuthenticationException:
            logger.error("❌ 密码验证失败：认证错误")
            return False
        except Exception as e:
            logger.error(f"❌ 密码验证异常: {e}")
            return False

    def disconnect(self):
        """断开连接"""
        if self.ssh_client:
            self.ssh_client.close()
            self.connected = False
            logger.info("🔌 SSH连接已关闭")
