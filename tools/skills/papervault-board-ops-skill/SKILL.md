---
name: papervault-board-ops
description: PaperVault 业务操作技能，专注上传、下载、搜索、详情查询，并与 18900 看板联动。用户提到“上传论文/下载论文/搜索论文/查看摘要/按标签筛选/从 URL 导入”时使用。
---

使用本 skill 完成 PaperVault 的核心业务流：**上传 → 搜索 → 查看详情/摘要 → 下载**。

## 默认环境
- API 基址：`http://127.0.0.1:8000`
- Token：`API_TOKEN`（默认 `dev-token`）
- 看板：`http://<host-ip>:18900/`

可覆盖：

```bash
export PV_BASE_URL='http://your-host:8000'
export API_TOKEN='your-token'
```

---

## 命令与 API 对照（员工版）

| 命令 | 对应 API | 作用 |
|---|---|---|
| `pv_upload.sh` | `POST /api/v1/papers/upload` | 上传单个 PDF |
| `pv_batch_upload.sh` | `POST /api/v1/papers/upload/batch` | 批量上传 PDF |
| `pv_fetch.sh` | `POST /api/v1/papers/fetch` | 从 URL 导入 PDF |
| `pv_search.sh` | `GET /api/v1/papers` | 按关键词/标签/状态搜索 |
| `pv_get.sh` | `GET /api/v1/papers/{paper_id}` | 获取详情（含摘要 abstract） |
| `pv_download.sh` | `GET /api/v1/papers/{paper_id}/download` | 下载 PDF |
| `pv_stats.sh` | `GET /api/v1/stats` | 查看统计 |
| `pv_tags.sh` | `GET /api/v1/tags` | 查看标签 |
| `pv_collections.sh` | `GET /api/v1/collections` | 查看集合 |

---

## 快速上手

先进入脚本目录：

```bash
cd scripts
```

### 1) 上传本地 PDF

```bash
./pv_upload.sh /path/to/paper.pdf "可选标题"
```

### 2) 批量上传

```bash
./pv_batch_upload.sh /path/a.pdf /path/b.pdf
```

### 3) URL 导入

```bash
./pv_fetch.sh "https://example.com/paper.pdf" "可选标题"
```

### 4) 搜索（关键词/标签/状态/分页）

```bash
./pv_search.sh "llm" "" "reading" 1 10
# 参数: query tag read_status page page_size
```

### 5) 查看详情（含摘要）

```bash
./pv_get.sh <paper_id>
```

### 6) 下载 PDF

```bash
./pv_download.sh <paper_id> ./out.pdf
```

---

## 推荐工作流（和看板配合）

1. CLI 上传：`pv_upload.sh` / `pv_batch_upload.sh` / `pv_fetch.sh`
2. 看板 `18900` 刷新查看记录
3. CLI 搜索并拿到 `paper_id`
4. `pv_get.sh <paper_id>` 看摘要与元数据
5. `pv_download.sh <paper_id> ./xxx.pdf` 下载归档

---

## 常见问题

- `401/403`：Token 不对，检查 `API_TOKEN`
- `connection refused`：后端 `:8000` 未启动
- 搜不到：先 `pv_stats.sh` 看是否有数据，再调关键词/标签/状态
- 下载失败：先 `pv_get.sh <paper_id>` 验证 ID 是否存在
