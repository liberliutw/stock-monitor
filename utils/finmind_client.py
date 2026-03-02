"""
FinMind API 共用客戶端
集中管理 DataLoader 初始化和 token 設定
"""
import os
from FinMind.data import DataLoader


_client = None


def get_client():
    """
    取得共用的 FinMind DataLoader 實例

    Returns:
        DataLoader: FinMind DataLoader 實例
    """
    global _client
    if _client is None:
        _client = DataLoader()
        token = os.environ.get('FINMIND_TOKEN')
        if token:
            _client.login_by_token(api_token=token)
    return _client
