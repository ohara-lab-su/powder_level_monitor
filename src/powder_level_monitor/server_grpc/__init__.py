"""粉体監視サービスのgRPC公開インターフェース。"""

# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
from grpc_frame import DeviceProxy, register_device_proxy

from .async_client import AsyncPowderLevelGrpcClient
from .powder_level_grpc_client import PowderLevelGrpcClient
from .powder_level_grpc_service import PowderLevelGrpcService

DEVICE_PROXY_NAME = 'PowderControlDeviceClass'
DEVICE_PROXY_ALIASES = ['powder_level_monitor']

register_device_proxy(
    DEVICE_PROXY_NAME,
    async_client_cls=AsyncPowderLevelGrpcClient,
    sync_client_cls=PowderLevelGrpcClient,
    default_async_mode=False,
    aliases=DEVICE_PROXY_ALIASES,
)
