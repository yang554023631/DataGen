"""
Elasticsearch 连接客户端封装，批量写入工具方法，索引清空方法
"""
from typing import List, Dict, Any
from elasticsearch import Elasticsearch, helpers

from constants import ES_HOST, ES_USERNAME, ES_PASSWORD, INDICES


class ESClient:
    def __init__(self):
        self.client = Elasticsearch(
            ES_HOST,
            basic_auth=(ES_USERNAME, ES_PASSWORD)
        )

    def ping(self) -> bool:
        try:
            return self.client.ping()
        except Exception:
            return False

    def get_client(self) -> Elasticsearch:
        return self.client


def clear_all_indices(es: ESClient, indices: Dict[str, str]) -> None:
    """清空所有索引中的文档，保留索引结构"""
    client = es.get_client()
    for index_name in indices.values():
        if client.indices.exists(index=index_name):
            # Delete by query 删除所有文档，增加超时时间，忽略版本冲突继续删除
            client.delete_by_query(
                index=index_name,
                query={"match_all": {}},
                refresh=True,
                request_timeout=300,
                conflicts="proceed"
            )


def bulk_write(es: ESClient, index: str, documents: List[Dict[str, Any]], batch_size: int) -> None:
    """批量写入文档到ES"""
    client = es.get_client()
    actions = [
        {
            "_index": index,
            "_source": doc
        }
        for doc in documents
    ]
    helpers.bulk(client, actions, chunk_size=batch_size)
