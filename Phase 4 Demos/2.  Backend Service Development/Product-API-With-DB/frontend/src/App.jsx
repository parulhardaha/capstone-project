import { useEffect, useMemo, useState } from 'react'
import {
  Activity,
  Box,
  ChevronDown,
  CircleDollarSign,
  LayoutDashboard,
  PackagePlus,
  Plus,
  RefreshCw,
  Search,
  Settings,
  Sparkles,
  X,
} from 'lucide-react'

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const formatCurrency = (value) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(value)

function App() {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [apiOnline, setApiOnline] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [stockFilter, setStockFilter] = useState('all')
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState('')
  const [form, setForm] = useState({ name: '', description: '', price: '', quantity: '' })

  const loadProducts = async () => {
    setLoading(true)
    setError('')
    try {
      const response = await fetch(`${API_BASE}/products/`)
      if (!response.ok) throw new Error(`API returned ${response.status}`)
      const data = await response.json()
      setProducts(data)
      setApiOnline(true)
    } catch (requestError) {
      setApiOnline(false)
      setError(requestError.message || 'Unable to reach the product service')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadProducts()
  }, [])

  const filteredProducts = useMemo(() => {
    const term = search.trim().toLowerCase()
    return products.filter((product) => {
      const matchesSearch = !term
        || product.name.toLowerCase().includes(term)
        || product.description?.toLowerCase().includes(term)
      const matchesStock = stockFilter === 'all'
        || (stockFilter === 'low' && product.quantity < 5)
        || (stockFilter === 'available' && product.quantity >= 5)
      return matchesSearch && matchesStock
    })
  }, [products, search, stockFilter])

  const metrics = useMemo(() => {
    const inventoryValue = products.reduce((sum, product) => sum + product.price * product.quantity, 0)
    const lowStock = products.filter((product) => product.quantity < 5).length
    return {
      inventoryValue,
      lowStock,
      units: products.reduce((sum, product) => sum + product.quantity, 0),
    }
  }, [products])

  const updateField = (event) => {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  const submitProduct = async (event) => {
    event.preventDefault()
    setSubmitting(true)
    setFormError('')

    const payload = {
      name: form.name.trim(),
      description: form.description.trim() || null,
      price: Number(form.price),
      quantity: Number(form.quantity),
    }

    try {
      const response = await fetch(`${API_BASE}/products/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) {
        const detail = await response.json().catch(() => null)
        throw new Error(detail?.detail?.[0]?.msg || detail?.detail || 'Could not create product')
      }
      setForm({ name: '', description: '', price: '', quantity: '' })
      setDrawerOpen(false)
      await loadProducts()
    } catch (requestError) {
      setFormError(requestError.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark"><Sparkles size={18} /></div>
          <span>Prism</span>
        </div>
        <nav className="nav" aria-label="Main navigation">
          <button className="nav-item active"><LayoutDashboard size={18} /> Overview</button>
          <button className="nav-item"><Box size={18} /> Products <span className="nav-count">{products.length}</span></button>
          <button className="nav-item"><Activity size={18} /> Activity</button>
        </nav>
        <button className="nav-item settings"><Settings size={18} /> Settings</button>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">PRODUCT OPERATIONS</p>
            <h1>Inventory</h1>
          </div>
          <div className="topbar-actions">
            <div className={`api-status ${apiOnline ? 'online' : ''}`}>
              <span /> {apiOnline ? 'API connected' : 'API offline'}
            </div>
            <button className="icon-button" onClick={loadProducts} disabled={loading} aria-label="Refresh products">
              <RefreshCw size={17} className={loading ? 'spinning' : ''} />
            </button>
            <button className="primary-button" onClick={() => setDrawerOpen(true)}>
              <Plus size={17} /> Add product
            </button>
          </div>
        </header>

        <section className="metric-grid" aria-label="Inventory metrics">
          <article className="metric-card">
            <div className="metric-icon amber"><CircleDollarSign size={19} /></div>
            <div><p>Inventory value</p><strong>{formatCurrency(metrics.inventoryValue)}</strong></div>
          </article>
          <article className="metric-card">
            <div className="metric-icon green"><PackagePlus size={19} /></div>
            <div><p>Total units</p><strong>{metrics.units}</strong></div>
          </article>
          <article className="metric-card">
            <div className="metric-icon coral"><Activity size={19} /></div>
            <div><p>Low stock</p><strong>{metrics.lowStock}</strong></div>
          </article>
        </section>

        <section className="inventory-panel">
          <div className="panel-header">
            <div>
              <h2>All products</h2>
              <p>{filteredProducts.length} of {products.length} items</p>
            </div>
            <div className="panel-tools">
              <label className="search-box">
                <Search size={16} />
                <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search inventory" />
              </label>
              <label className="filter-select">
                <select value={stockFilter} onChange={(event) => setStockFilter(event.target.value)}>
                  <option value="all">All stock</option>
                  <option value="available">Available</option>
                  <option value="low">Low stock</option>
                </select>
                <ChevronDown size={15} />
              </label>
            </div>
          </div>

          {error ? (
            <div className="state-panel">
              <div className="state-icon"><Activity size={22} /></div>
              <h3>Service unavailable</h3>
              <p>{error}</p>
              <button className="secondary-button" onClick={loadProducts}>Try again</button>
            </div>
          ) : loading ? (
            <div className="table-skeleton">
              {[1, 2, 3, 4].map((row) => <div className="skeleton-row" key={row} />)}
            </div>
          ) : filteredProducts.length === 0 ? (
            <div className="state-panel">
              <div className="state-icon"><Box size={22} /></div>
              <h3>No products found</h3>
              <p>Change the filters or add the first product.</p>
              <button className="secondary-button" onClick={() => setDrawerOpen(true)}>Add product</button>
            </div>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Product</th><th>Unit price</th><th>Stock</th><th>Status</th><th>ID</th></tr>
                </thead>
                <tbody>
                  {filteredProducts.map((product, index) => (
                    <tr key={product.id} style={{ '--row-index': index }}>
                      <td>
                        <div className="product-cell">
                          <div className="product-avatar">{product.name.charAt(0).toUpperCase()}</div>
                          <div><strong>{product.name}</strong><span>{product.description || 'No description'}</span></div>
                        </div>
                      </td>
                      <td><strong>{formatCurrency(product.price)}</strong></td>
                      <td>{product.quantity} units</td>
                      <td><span className={`stock-badge ${product.quantity < 5 ? 'low' : ''}`}><i />{product.quantity < 5 ? 'Low stock' : 'In stock'}</span></td>
                      <td className="muted">#{String(product.id).padStart(4, '0')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </main>

      {drawerOpen && (
        <div className="drawer-backdrop" onMouseDown={(event) => event.target === event.currentTarget && setDrawerOpen(false)}>
          <aside className="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
            <div className="drawer-header">
              <div><p className="eyebrow">NEW RECORD</p><h2 id="drawer-title">Add product</h2></div>
              <button className="icon-button" onClick={() => setDrawerOpen(false)} aria-label="Close"><X size={18} /></button>
            </div>
            <form onSubmit={submitProduct}>
              <label>Product name<input name="name" value={form.name} onChange={updateField} minLength="2" maxLength="100" required placeholder="e.g. Mechanical keyboard" /></label>
              <label>Description<textarea name="description" value={form.description} onChange={updateField} maxLength="255" rows="4" placeholder="Short product description" /></label>
              <div className="form-grid">
                <label>Price (INR)<input name="price" value={form.price} onChange={updateField} type="number" min="0.01" step="0.01" required placeholder="0.00" /></label>
                <label>Quantity<input name="quantity" value={form.quantity} onChange={updateField} type="number" min="0" step="1" required placeholder="0" /></label>
              </div>
              {formError && <div className="form-error">{formError}</div>}
              <div className="drawer-actions">
                <button type="button" className="secondary-button" onClick={() => setDrawerOpen(false)}>Cancel</button>
                <button type="submit" className="primary-button" disabled={submitting}>{submitting ? 'Adding...' : 'Create product'}</button>
              </div>
            </form>
          </aside>
        </div>
      )}
    </div>
  )
}

export default App
