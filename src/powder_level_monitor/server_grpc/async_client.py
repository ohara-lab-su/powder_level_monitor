# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""機器の公開操作を gRPC で呼び出す非同期クライアント。"""

from typing import Any, Optional

from grpc_frame import AsyncGrpcClient


class AsyncPowderLevelGrpcClient(AsyncGrpcClient):
    """公開された機器操作を名前付きの非同期メソッドとして提供する。"""

    def __init__(
        self,
        server_ip: str,
        grpc_port: int,
        logger: Optional[Any] = None,
        log_level: Optional[str] = None,
        timeout_sec: Optional[float] = None,
        max_message_mb: int = 64,
    ) -> None:
        max_message_bytes = int(max_message_mb) * 1024 * 1024
        super().__init__(
            server_ip=server_ip,
            server_port=grpc_port,
            logger=logger,
            log_level=log_level,
            timeout_sec=timeout_sec,
            grpc_options=(
                ("grpc.max_receive_message_length", max_message_bytes),
                ("grpc.max_send_message_length", max_message_bytes),
            ),
        )
