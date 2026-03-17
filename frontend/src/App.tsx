import axios from 'axios'
import { FormEvent, useEffect, useState } from 'react'
import './styles.css'

type Tag = { id: number; name: string; slug: string }
type Collection = { id: number; name: string; description?: string | null; paper_ids: string[] }
type Activity = { id: number; action: string; paper_id?: string; detail?: string; created_at: string }
type Stats = { paper_count: number; tag_count: number; collection_count: number; storage_bytes: number }

type Paper = {
  id: string
  title: string
  authors: string[]
  tags: string[]
  filename?: string
  read_status: 'unread' | 'reading' | 'read'
  notes?: string | null
  source_url?: string | null
  category?: string | null
}
type PaperListResp = { items: Paper[]; page: number; page_size: number; total: number; total_pages: number }

type EditState = {
  title: string
  authors: string
  tags: string
  read_status: 'unread' | 'reading' | 'read'
  notes: string
  primaryCategory: string
  secondaryCategory: string
}

const apiToken = import.meta.env.VITE_API_TOKEN || 'dev-token'
axios.defaults.headers.common['X-API-Token'] = apiToken

type PageKey = 'dashboard' | 'upload' | 'papers' | 'taxonomy' | 'activities'

function getInitialPage(): PageKey {
  const hash = (window.location.hash || '').replace('#', '')
  if (hash === 'upload' || hash === 'papers' || hash === 'taxonomy' || hash === 'activities' || hash === 'dashboard') {
    return hash
  }
  return 'dashboard'
}

export default function App() {
  const [currentPage, setCurrentPage] = useState<PageKey>(getInitialPage())

  const [health, setHealth] = useState('checking...')
  const [stats, setStats] = useState<Stats | null>(null)
  const [tags, setTags] = useState<Tag[]>([])
  const [collections, setCollections] = useState<Collection[]>([])
  const [activities, setActivities] = useState<Activity[]>([])
  const [papers, setPapers] = useState<Paper[]>([])

  const [newTagName, setNewTagName] = useState('')
  const [newCollectionName, setNewCollectionName] = useState('')

  const [file, setFile] = useState<File | null>(null)
  const [batchFiles, setBatchFiles] = useState<File[]>([])
  const [title, setTitle] = useState('')
  const [fetchUrl, setFetchUrl] = useState('')
  const [fetchTitle, setFetchTitle] = useState('')

  const [search, setSearch] = useState('')
  const [filterTag, setFilterTag] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [filterPrimaryCategory, setFilterPrimaryCategory] = useState('')
  const [filterSecondaryCategory, setFilterSecondaryCategory] = useState('')
  const [page, setPage] = useState(1)
  const [pageSize] = useState(10)
  const [totalPages, setTotalPages] = useState(1)

  const [editingId, setEditingId] = useState('')
  const [selectedPaper, setSelectedPaper] = useState<Paper | null>(null)
  const [edit, setEdit] = useState<EditState>({
    title: '',
    authors: '',
    tags: '',
    read_status: 'unread',
    notes: '',
    primaryCategory: '',
    secondaryCategory: '',
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const loadBase = async () => {
    const [tagRes, collectionRes, statsRes, actRes] = await Promise.all([
      axios.get<Tag[]>('/api/v1/tags'),
      axios.get<Collection[]>('/api/v1/collections'),
      axios.get<Stats>('/api/v1/stats'),
      axios.get<Activity[]>('/api/v1/activities?limit=20'),
    ])
    setTags(tagRes.data)
    setCollections(collectionRes.data)
    setStats(statsRes.data)
    setActivities(actRes.data)
  }

  const loadPapers = async (p = page) => {
    const paperRes = await axios.get<PaperListResp>('/api/v1/papers', {
      params: {
        page: p,
        page_size: pageSize,
        q: search || undefined,
        tag: filterTag || undefined,
        read_status: filterStatus || undefined,
      },
    })

    let items = paperRes.data.items
    if (filterPrimaryCategory || filterSecondaryCategory) {
      items = items.filter((x) => {
        const [pc, sc] = (x.category || '').split('/')
        if (filterPrimaryCategory && pc !== filterPrimaryCategory) return false
        if (filterSecondaryCategory && sc !== filterSecondaryCategory) return false
        return true
      })
    }

    setPapers(items)
    setTotalPages(paperRes.data.total_pages || 1)
    setPage(paperRes.data.page)
  }

  const refreshAll = async (p = 1) => {
    setLoading(true)
    setError('')
    try {
      await Promise.all([loadBase(), loadPapers(p)])
    } catch (e: any) {
      setError(e?.response?.data?.error || e?.message || '加载失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    axios.get('/api/v1/health').then(() => setHealth('online')).catch(() => setHealth('offline'))
    refreshAll(1).catch(() => null)
  }, [])

  const createTag = async (e: FormEvent) => {
    e.preventDefault()
    if (!newTagName.trim()) return
    const slug = newTagName.trim().toLowerCase().replace(/\s+/g, '-')
    await axios.post('/api/v1/tags', { name: newTagName.trim(), slug })
    setSuccess('标签创建成功')
    setNewTagName('')
    await refreshAll(1)
  }

  const createCollection = async (e: FormEvent) => {
    e.preventDefault()
    if (!newCollectionName.trim()) return
    await axios.post('/api/v1/collections', { name: newCollectionName.trim(), paper_ids: [] })
    setSuccess('集合创建成功')
    setNewCollectionName('')
    await refreshAll(1)
  }

  const uploadPaper = async (e: FormEvent) => {
    e.preventDefault()
    if (!file) return
    const form = new FormData()
    form.append('file', file)
    await axios.post(`/api/v1/papers/upload?title=${encodeURIComponent(title || file.name)}`, form)
    setSuccess('论文上传成功')
    setFile(null)
    setTitle('')
    await refreshAll(1)
  }

  const uploadBatch = async (e: FormEvent) => {
    e.preventDefault()
    if (!batchFiles.length) return
    const form = new FormData()
    batchFiles.forEach((f) => form.append('files', f))
    await axios.post('/api/v1/papers/upload/batch', form)
    setSuccess(`批量上传成功：${batchFiles.length} 个文件`)
    setBatchFiles([])
    await refreshAll(1)
  }

  const fetchPaperByUrl = async (e: FormEvent) => {
    e.preventDefault()
    if (!fetchUrl.trim()) return
    await axios.post('/api/v1/papers/fetch', { url: fetchUrl.trim(), title: fetchTitle.trim() || undefined })
    setSuccess('URL 抓取成功')
    setFetchUrl('')
    setFetchTitle('')
    await refreshAll(1)
  }

  const onSearch = async (e: FormEvent) => {
    e.preventDefault()
    await refreshAll(1)
  }

  const beginEdit = (p: Paper) => {
    const [pc, sc] = (p.category || '').split('/')
    setEditingId(p.id)
    setEdit({
      title: p.title,
      authors: (p.authors || []).join(', '),
      tags: (p.tags || []).join(', '),
      read_status: p.read_status || 'unread',
      notes: p.notes || '',
      primaryCategory: pc || '',
      secondaryCategory: sc || '',
    })
  }

  const saveEdit = async (paperId: string) => {
    const category = [edit.primaryCategory.trim(), edit.secondaryCategory.trim()].filter(Boolean).join('/')
    await axios.put(`/api/v1/papers/${paperId}`, {
      title: edit.title,
      authors: edit.authors.split(',').map((x) => x.trim()).filter(Boolean),
      tags: edit.tags.split(',').map((x) => x.trim()).filter(Boolean),
      read_status: edit.read_status,
      notes: edit.notes,
      category: category || null,
    })
    setEditingId('')
    setSuccess('论文已更新')
    await refreshAll(page)
  }

  const deletePaper = async (paperId: string) => {
    if (!confirm('确认删除这篇论文吗？')) return
    await axios.delete(`/api/v1/papers/${paperId}`)
    setSuccess('论文已删除')
    await refreshAll(page)
  }

  return (
    <div className="app">
      <div className="header">
        <div>
          <h1 className="title">PaperVault · 学术论文管理平台</h1>
          <div className="sub">状态：API {health} ｜ 子页面分级导航已启用</div>
        </div>
      </div>

      {loading && <div className="alert">加载中...</div>}
      {error && <div className="alert err">错误：{error}</div>}
      {success && <div className="alert ok">{success}</div>}

      <div className="layout">
        <aside className="sidebar">
          <button className={`nav-btn ${currentPage === 'dashboard' ? 'active' : ''}`} onClick={() => setCurrentPage('dashboard')}>总览面板</button>
          <button className={`nav-btn ${currentPage === 'upload' ? 'active' : ''}`} onClick={() => setCurrentPage('upload')}>论文上传中心</button>
          <button className={`nav-btn ${currentPage === 'papers' ? 'active' : ''}`} onClick={() => setCurrentPage('papers')}>论文检索与管理</button>
          <button className={`nav-btn ${currentPage === 'taxonomy' ? 'active' : ''}`} onClick={() => setCurrentPage('taxonomy')}>分类体系（标签/集合）</button>
          <button className={`nav-btn ${currentPage === 'activities' ? 'active' : ''}`} onClick={() => setCurrentPage('activities')}>活动记录</button>
        </aside>

        <main className="main">
          {currentPage === 'dashboard' && (
            <>
              <h2 className="panel-title">总览面板</h2>
              <div className="grid-cards">
                <div className="metric"><div className="k">论文总数</div><div className="v">{stats?.paper_count ?? 0}</div></div>
                <div className="metric"><div className="k">标签总数</div><div className="v">{stats?.tag_count ?? 0}</div></div>
                <div className="metric"><div className="k">集合总数</div><div className="v">{stats?.collection_count ?? 0}</div></div>
              </div>
            </>
          )}

          {currentPage === 'upload' && (
            <div className="stack">
              <h2 className="panel-title">论文上传中心</h2>
              <section className="stack">
                <h3>单文件上传</h3>
                <form className="stack" onSubmit={uploadPaper}>
                  <input placeholder="标题（可选）" value={title} onChange={(e) => setTitle(e.target.value)} />
                  <input type="file" accept="application/pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} />
                  <button type="submit">上传</button>
                </form>
              </section>
              <section className="stack">
                <h3>批量上传</h3>
                <form className="stack" onSubmit={uploadBatch}>
                  <input type="file" multiple accept="application/pdf" onChange={(e) => setBatchFiles(Array.from(e.target.files || []))} />
                  <button type="submit">批量上传</button>
                </form>
              </section>
              <section className="stack">
                <h3>URL 抓取上传</h3>
                <form className="stack" onSubmit={fetchPaperByUrl}>
                  <input placeholder="PDF URL" value={fetchUrl} onChange={(e) => setFetchUrl(e.target.value)} />
                  <input placeholder="标题（可选）" value={fetchTitle} onChange={(e) => setFetchTitle(e.target.value)} />
                  <button type="submit">抓取</button>
                </form>
              </section>
            </div>
          )}

          {currentPage === 'taxonomy' && (
            <div className="stack">
              <h2 className="panel-title">分类体系管理</h2>
              <section>
                <h3>标签管理</h3>
                <form className="row" onSubmit={createTag}>
                  <input value={newTagName} onChange={(e) => setNewTagName(e.target.value)} placeholder="新增标签" />
                  <button type="submit">新增</button>
                </form>
                <div className="badges">{tags.map((t) => <span className="badge" key={t.id}>{t.name}</span>)}</div>
              </section>
              <section>
                <h3>集合管理</h3>
                <form className="row" onSubmit={createCollection}>
                  <input value={newCollectionName} onChange={(e) => setNewCollectionName(e.target.value)} placeholder="新增集合" />
                  <button type="submit">新增</button>
                </form>
                <div className="badges">{collections.map((c) => <span className="badge" key={c.id}>{c.name}</span>)}</div>
              </section>
            </div>
          )}

          {currentPage === 'activities' && (
            <div className="stack">
              <h2 className="panel-title">活动记录</h2>
              {activities.map((a) => (
                <div className="paper" key={a.id}>
                  <div><strong>{a.action}</strong> · {a.paper_id || '-'}</div>
                  <div className="meta">{a.detail || '-'} · {new Date(a.created_at).toLocaleString()}</div>
                </div>
              ))}
            </div>
          )}

          {currentPage === 'papers' && (
            <>
              <h2 className="panel-title">论文检索与分级管理</h2>
              <form className="row" onSubmit={onSearch}>
                <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="关键词" />
                <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
                  <option value="">全部状态</option>
                  <option value="unread">unread</option>
                  <option value="reading">reading</option>
                  <option value="read">read</option>
                </select>
                <input value={filterTag} onChange={(e) => setFilterTag(e.target.value)} placeholder="标签过滤" />
                <input value={filterPrimaryCategory} onChange={(e) => setFilterPrimaryCategory(e.target.value)} placeholder="一级学科（例：AI）" />
                <input value={filterSecondaryCategory} onChange={(e) => setFilterSecondaryCategory(e.target.value)} placeholder="二级方向（例：NLP）" />
                <button type="submit">搜索</button>
              </form>

              <div style={{ marginTop: 12 }} className="papers-split">
                <div>
                  <table className="papers-table">
                    <thead>
                      <tr>
                        <th>标题</th>
                        <th>状态</th>
                        <th>学术分级</th>
                        <th>操作</th>
                      </tr>
                    </thead>
                    <tbody>
                      {papers.map((p) => (
                        <tr key={p.id} onClick={() => setSelectedPaper(p)}>
                          <td>{p.title}</td>
                          <td>{p.read_status}</td>
                          <td>{p.category || '-'}</td>
                          <td>
                            <button type="button" className="ghost" onClick={(e) => { e.stopPropagation(); beginEdit(p) }}>编辑</button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="paper-detail">
                  <h4>论文详情</h4>
                  {!selectedPaper ? (
                    <div className="meta">请在左侧表格选择一篇论文</div>
                  ) : editingId === selectedPaper.id ? (
                    <div className="stack">
                      <input value={edit.title} onChange={(e) => setEdit({ ...edit, title: e.target.value })} placeholder="标题" />
                      <input value={edit.authors} onChange={(e) => setEdit({ ...edit, authors: e.target.value })} placeholder="作者（逗号分隔）" />
                      <input value={edit.tags} onChange={(e) => setEdit({ ...edit, tags: e.target.value })} placeholder="标签（逗号分隔）" />
                      <div className="row">
                        <input value={edit.primaryCategory} onChange={(e) => setEdit({ ...edit, primaryCategory: e.target.value })} placeholder="一级学科" />
                        <input value={edit.secondaryCategory} onChange={(e) => setEdit({ ...edit, secondaryCategory: e.target.value })} placeholder="二级方向" />
                      </div>
                      <select value={edit.read_status} onChange={(e) => setEdit({ ...edit, read_status: e.target.value as EditState['read_status'] })}>
                        <option value="unread">unread</option>
                        <option value="reading">reading</option>
                        <option value="read">read</option>
                      </select>
                      <textarea rows={4} value={edit.notes} onChange={(e) => setEdit({ ...edit, notes: e.target.value })} placeholder="笔记" />
                      <div className="row">
                        <button type="button" onClick={() => saveEdit(selectedPaper.id)}>保存</button>
                        <button type="button" className="ghost" onClick={() => setEditingId('')}>取消</button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <div className="meta">状态：{selectedPaper.read_status}</div>
                      <div className="meta">作者：{(selectedPaper.authors || []).join(', ') || '-'}</div>
                      <div className="meta">分级：{selectedPaper.category || '-'}</div>
                      <div className="badges">{(selectedPaper.tags || []).map((t) => <span key={`${selectedPaper.id}-${t}`} className="badge">{t}</span>)}</div>
                      <div className="meta" style={{ marginTop: 8 }}>笔记：{selectedPaper.notes || '-'}</div>
                      <div className="row" style={{ marginTop: 10 }}>
                        <button type="button" className="ghost" onClick={() => beginEdit(selectedPaper)}>编辑</button>
                        <a href={`/api/v1/papers/${selectedPaper.id}/download`} target="_blank" rel="noreferrer"><button type="button" className="ghost">下载</button></a>
                        <button type="button" className="danger" onClick={() => deletePaper(selectedPaper.id)}>删除</button>
                      </div>
                    </>
                  )}
                </div>
              </div>

              <div className="footer">
                <button className="ghost" disabled={page <= 1} onClick={() => refreshAll(page - 1)}>上一页</button>
                <span className="meta">第 {page} / {totalPages} 页</span>
                <button className="ghost" disabled={page >= totalPages} onClick={() => refreshAll(page + 1)}>下一页</button>
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  )
}
