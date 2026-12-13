import { useEffect, useMemo, useRef, useState } from 'react'
import {
  Activity,
  AlertTriangle,
  Archive,
  BarChart3,
  Bell,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  CircleHelp,
  Clock3,
  FileCheck2,
  FileText,
  Fingerprint,
  LayoutDashboard,
  LogOut,
  Menu,
  MoreHorizontal,
  Printer,
  Search,
  Settings,
  ShieldAlert,
  ShieldCheck,
  SlidersHorizontal,
  UploadCloud,
  UserRound,
  Users,
  X,
  XCircle,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Pie,
  PieChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { verifyDocument } from './services/api'

const NAV_ITEMS = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'New Verification', icon: FileCheck2 },
  { label: 'Verification History', icon: Archive },
  { label: 'Document Management', icon: FileText },
  { label: 'Fraud Detection', icon: ShieldAlert },
  { label: 'Audit Trail', icon: Activity },
  { label: 'Reports', icon: BarChart3 },
  { label: 'Settings', icon: Settings },
]

const DOC_TYPES = [
  { label: "Driver's Licence", value: 'driver', short: 'DL' },
  { label: 'Vehicle Licence Disc', value: 'disc', short: 'VD' },
  { label: 'Public Transport Permit A', value: 'permit-a', short: 'A' },
  { label: 'Public Transport Permit B', value: 'permit-b', short: 'B' },
  { label: 'Public Transport Permit C', value: 'permit-c', short: 'C' },
  { label: 'Public Transport Permit D', value: 'permit-d', short: 'D' },
]

const activityData = [
  { day: 'May 12', verified: 42, review: 8 },
  { day: 'May 13', verified: 55, review: 11 },
  { day: 'May 14', verified: 48, review: 9 },
  { day: 'May 15', verified: 67, review: 13 },
  { day: 'May 16', verified: 58, review: 7 },
  { day: 'May 17', verified: 73, review: 12 },
  { day: 'May 18', verified: 68, review: 10 },
]

const categoryData = [
  { name: "Driver's licence", value: 38 },
  { name: 'Licence disc', value: 27 },
  { name: 'Permit A', value: 14 },
  { name: 'Permit B-D', value: 21 },
]

const outcomeData = [
  { name: 'Verified', value: 68, color: '#16A34A' },
  { name: 'Manual review', value: 21, color: '#F59E0B' },
  { name: 'Invalid', value: 11, color: '#DC2626' },
]

function BrandMark({ compact = false }) {
  return (
    <div className={`brand ${compact ? 'brand--compact' : ''}`}>
      <div className="brand__mark"><ShieldCheck size={22} /></div>
      {!compact && (
        <div>
          <div className="brand__name">Veri<span>Fi</span></div>
          <div className="brand__agency">Department of Traffic &amp; Transport</div>
        </div>
      )}
    </div>
  )
}

function Sidebar({ active, setActive, open, setOpen }) {
  return (
    <>
      {open && <button className="sidebar-backdrop" aria-label="Close navigation" onClick={() => setOpen(false)} />}
      <aside className={`sidebar ${open ? 'sidebar--open' : ''}`}>
        <div className="sidebar__brand"><BrandMark /></div>
        <nav className="sidebar__nav" aria-label="Primary navigation">
          {NAV_ITEMS.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={`nav-item ${active === label ? 'nav-item--active' : ''}`}
              onClick={() => { setActive(label); setOpen(false) }}
            >
              <Icon size={19} strokeWidth={1.8} />
              <span>{label}</span>
              {active === label && <span className="nav-item__dot" />}
            </button>
          ))}
        </nav>
        <div className="sidebar__user">
          <div className="avatar">TM</div>
          <div className="sidebar__user-copy">
            <strong>Thabo Molapo</strong>
            <span>DTT Verification Officer</span>
          </div>
          <button className="icon-button icon-button--dark" aria-label="Log out"><LogOut size={17} /></button>
        </div>
      </aside>
    </>
  )
}

function Topbar({ title, setOpen }) {
  return (
    <header className="topbar">
      <button className="mobile-menu" onClick={() => setOpen(true)} aria-label="Open navigation"><Menu size={21} /></button>
      <div className="topbar__title">
        <span>Veri-Fi</span>
        <ChevronRight size={14} />
        <strong>{title}</strong>
      </div>
      <div className="topbar__actions">
        <div className="system-status"><span /> System operational</div>
        <button className="icon-button" aria-label="Notifications"><Bell size={19} /><span className="notification-dot" /></button>
        <button className="profile-button"><div className="avatar avatar--small">TM</div><ChevronDown size={15} /></button>
      </div>
    </header>
  )
}

function StatCard({ title, value, change, icon: Icon, tone, detail }) {
  return (
    <div className="stat-card">
      <div className={`stat-card__icon stat-card__icon--${tone}`}><Icon size={20} /></div>
      <div className="stat-card__top">
        <span>{title}</span>
        <MoreHorizontal size={18} />
      </div>
      <strong className="stat-card__value">{value}</strong>
      <div className="stat-card__footer">
        {change && <span className={`trend trend--${tone}`}>{change}</span>}
        <span>{detail}</span>
      </div>
    </div>
  )
}

function Dashboard({ setActive }) {
  return (
    <div className="page page--dashboard">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Monday, 11 December 2026</p>
          <h1>Good morning, Thabo</h1>
          <p className="page-heading__sub">Here is an overview of document verification activity.</p>
        </div>
        <button className="primary-button" onClick={() => setActive('New Verification')}>
          <FileCheck2 size={18} /> Start New Verification
        </button>
      </div>

      <div className="demo-note"><CircleHelp size={15} /> Dashboard values are demonstration data until analytics endpoints are connected.</div>

      <div className="stats-grid">
        <StatCard title="Total documents" value="1,284" change="+12.5%" icon={FileText} tone="navy" detail="this month" />
        <StatCard title="Successfully verified" value="1,106" change="+8.2%" icon={CheckCircle2} tone="green" detail="86.1% success rate" />
        <StatCard title="Manual review" value="127" change="-3.1%" icon={Clock3} tone="amber" detail="9.9% of documents" />
        <StatCard title="Failed / incomplete" value="51" change="+1.4%" icon={XCircle} tone="red" detail="3.97% of documents" />
      </div>

      <div className="charts-grid">
        <section className="card chart-card chart-card--wide">
          <div className="card-heading">
            <div><h2>Verification activity</h2><p>Documents processed over the last 7 days</p></div>
            <button className="select-button">Last 7 days <ChevronDown size={14} /></button>
          </div>
          <div className="legend"><span><i className="legend__verified" /> Verified</span><span><i className="legend__review" /> Manual review</span></div>
          <div className="chart-area">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={activityData} margin={{ top: 10, right: 8, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="verifiedFill" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#0F9D91" stopOpacity={0.22}/><stop offset="95%" stopColor="#0F9D91" stopOpacity={0}/></linearGradient>
                </defs>
                <CartesianGrid stroke="#EDF1F5" vertical={false} />
                <XAxis dataKey="day" tick={{ fontSize: 11, fill: '#718096' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: '#718096' }} axisLine={false} tickLine={false} />
                <Tooltip />
                <Area type="monotone" dataKey="verified" stroke="#0F9D91" strokeWidth={2.5} fill="url(#verifiedFill)" />
                <Area type="monotone" dataKey="review" stroke="#F59E0B" strokeWidth={2} fill="transparent" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="card chart-card">
          <div className="card-heading"><div><h2>Verification outcome</h2><p>Current period distribution</p></div></div>
          <div className="donut-wrap">
            <ResponsiveContainer width="100%" height="190">
              <PieChart>
                <Pie data={outcomeData} cx="50%" cy="50%" innerRadius={58} outerRadius={78} paddingAngle={3} dataKey="value">
                  {outcomeData.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
                </Pie>
              </PieChart>
            </ResponsiveContainer>
            <div className="donut-center"><strong>86.1%</strong><span>Verified</span></div>
          </div>
          <div className="outcome-list">
            {outcomeData.map((item) => (
              <div key={item.name}><span><i style={{ background: item.color }} />{item.name}</span><strong>{item.value}%</strong></div>
            ))}
          </div>
        </section>
      </div>

      <div className="bottom-grid">
        <section className="card activity-card">
          <div className="card-heading">
            <div><h2>Recent verification activity</h2><p>Latest document verification events</p></div>
            <button className="text-button" onClick={() => setActive('Verification History')}>View all <ChevronRight size={15} /></button>
          </div>
          <div className="empty-table">
            <Archive size={26} />
            <strong>No verification records available</strong>
            <span>Records will appear after a verification API is connected.</span>
          </div>
        </section>
        <section className="card category-card">
          <div className="card-heading"><div><h2>By document type</h2><p>Distribution of processed documents</p></div></div>
          <div className="category-chart">
            <ResponsiveContainer width="100%" height="180">
              <BarChart data={categoryData} layout="vertical" margin={{ left: 20, right: 15 }}>
                <XAxis type="number" hide />
                <YAxis type="category" dataKey="name" width={118} tick={{ fontSize: 11, fill: '#718096' }} axisLine={false} tickLine={false} />
                <Tooltip />
                <Bar dataKey="value" fill="#172943" radius={[0, 5, 5, 0]} barSize={12} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>
    </div>
  )
}

function VerificationWorkspace() {
  const [docType, setDocType] = useState('driver')
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const inputRef = useRef(null)

  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview) }, [preview])

  const chooseFile = (selected) => {
    if (!selected) return
    if (!selected.type.startsWith('image/') && selected.type !== 'application/pdf') {
      setError('Please upload an image or PDF file.')
      return
    }
    if (selected.size > 10 * 1024 * 1024) {
      setError('The selected file exceeds the 10 MB limit.')
      return
    }
    setError('')
    setResult(null)
    setStatus('idle')
    setFile(selected)
    setPreview(URL.createObjectURL(selected))
  }

  const submit = async () => {
    if (!file) {
      setError('Select a document before starting verification.')
      return
    }
    setStatus('scanning')
    setError('')
    setResult(null)
    try {
      const response = await verifyDocument({ file, docType })
      setResult(response)
      setStatus('complete')
    } catch (requestError) {
      setError(requestError.message)
      setStatus('error')
    }
  }

  const extractedEntries = useMemo(() => {
    if (!result) return []
    const data = result.extracted_data || result.extractedFields || result.data || {}
    return Object.entries(data)
  }, [result])

  return (
    <div className="page verification-page">
      <div className="page-heading">
        <div><p className="eyebrow">Document verification</p><h1>New Verification</h1><p className="page-heading__sub">Upload a document and process it through the Veri-Fi verification workflow.</p></div>
        <div className="workflow-reference"><span>Reference</span><strong>Pending</strong></div>
      </div>

      <div className="verification-layout">
        <section className="verification-main">
          <div className="workspace-card">
            <div className="step-heading"><span>1</span><div><h2>Select document type</h2><p>Choose the document category that matches the source.</p></div></div>
            <div className="document-types">
              {DOC_TYPES.map((type) => (
                <button key={type.value} className={`document-type ${docType === type.value ? 'document-type--active' : ''}`} onClick={() => setDocType(type.value)}>
                  <span className="document-type__badge">{type.short}</span>
                  <span>{type.label}</span>
                  {docType === type.value && <CheckCircle2 size={17} />}
                </button>
              ))}
            </div>
          </div>

          <div className="workspace-card">
            <div className="step-heading"><span>2</span><div><h2>Upload document</h2><p>Use a clear, well-lit image with all edges visible.</p></div></div>
            {!file ? (
              <button className="upload-zone" onClick={() => inputRef.current?.click()}>
                <span className="upload-zone__icon"><UploadCloud size={28} /></span>
                <strong>Drop document here or <b>browse files</b></strong>
                <span>JPEG, PNG or PDF • Maximum 10 MB</span>
              </button>
            ) : (
              <div className="file-preview">
                {preview && file.type.startsWith('image/') ? <img src={preview} alt="Document preview" /> : <div className="pdf-preview"><FileText size={38} /><strong>{file.name}</strong></div>}
                <div className="file-preview__details">
                  <div><strong>{file.name}</strong><span>{(file.size / 1024 / 1024).toFixed(2)} MB</span></div>
                  <button className="icon-button" onClick={() => { setFile(null); setPreview(''); setResult(null); setStatus('idle') }} aria-label="Remove document"><X size={18} /></button>
                </div>
              </div>
            )}
            <input ref={inputRef} className="hidden-input" type="file" accept="image/jpeg,image/png,application/pdf" onChange={(event) => chooseFile(event.target.files[0])} />
            {error && <div className="inline-error"><AlertTriangle size={16} /> {error}</div>}
          </div>

          <div className="workspace-card">
            <div className="step-heading"><span>3</span><div><h2>Process &amp; verify</h2><p>Submit the document to the configured Veri-Fi OCR backend.</p></div></div>
            {status === 'scanning' ? (
              <div className="processing">
                <div className="processing__spinner" />
                <div><strong>Processing document</strong><span>Waiting for an actual response from the verification backend...</span></div>
              </div>
            ) : (
              <button className="primary-button primary-button--wide" onClick={submit} disabled={!file}>
                <ShieldCheck size={18} /> Start Verification
              </button>
            )}
          </div>
        </section>

        <aside className="results-panel">
          <div className="results-panel__heading"><div><span>Verification results</span><strong>{status === 'complete' ? 'Response received' : 'Awaiting document'}</strong></div><ShieldCheck size={22} /></div>
          {status === 'idle' && (
            <div className="results-empty"><Fingerprint size={42} /><strong>Results will appear here</strong><p>Upload a document and run verification to see extracted fields and assessment outcomes.</p></div>
          )}
          {status === 'scanning' && (
            <div className="process-status">
              {['Document detection', 'Image preprocessing', 'OCR processing', 'Information extraction', 'Verification assessment'].map((label, index) => (
                <div key={label} className={index === 0 ? 'process-status__active' : ''}><span>{index === 0 ? <div className="mini-spinner" /> : <Clock3 size={14} />}</span><div><strong>{label}</strong><small>{index === 0 ? 'In progress' : 'Waiting for backend status'}</small></div></div>
              ))}
            </div>
          )}
          {status === 'error' && (
            <div className="results-error"><XCircle size={28} /><strong>Verification could not be completed</strong><p>{error}</p></div>
          )}
          {status === 'complete' && result && (
            <div className="assessment">
              <div className="assessment__status"><Clock3 size={18} /><div><span>Overall assessment</span><strong>{result.outcome || result.status || 'Backend response received'}</strong></div></div>
              <div className="extracted-list">
                <h3>Extracted information</h3>
                {extractedEntries.length ? extractedEntries.map(([key, value]) => (
                  <div className="extracted-row" key={key}><span>{key.replace(/_/g, ' ')}</span><strong>{String(value ?? '—')}</strong></div>
                )) : <div className="no-fields">No extracted fields were returned by the backend.</div>}
              </div>
            </div>
          )}
        </aside>
      </div>
    </div>
  )
}

function EmptyFeature({ icon: Icon, title, subtitle, planned = false }) {
  return (
    <div className="page empty-feature-page">
      <div className="page-heading"><div><p className="eyebrow">Veri-Fi workspace</p><h1>{title}</h1><p className="page-heading__sub">{subtitle}</p></div></div>
      <section className="card feature-empty">
        <div className="feature-empty__icon"><Icon size={28} /></div>
        <h2>{planned ? 'No integration available yet' : 'Ready for connected data'}</h2>
        <p>{planned ? 'This interface is prepared for future implementation. No information or blockchain records are fabricated.' : 'This view currently has no backend records to display.'}</p>
        {planned && <span className="planned-badge">Planned functionality</span>}
      </section>
    </div>
  )
}

function SettingsPage() {
  return (
    <div className="page settings-page">
      <div className="page-heading"><div><p className="eyebrow">Account &amp; system</p><h1>Settings</h1><p className="page-heading__sub">Manage profile, preferences and system connection.</p></div></div>
      <div className="settings-grid">
        <section className="card settings-card"><h2>Officer profile</h2><div className="profile-form"><div className="avatar avatar--large">TM</div><label>Full name<input defaultValue="Thabo Molapo" /></label><label>Role<input defaultValue="DTT Verification Officer" /></label></div></section>
        <section className="card settings-card"><h2>System information</h2><div className="system-info"><div><span>Backend API</span><strong className="status-not-connected">Not configured</strong></div><div><span>Authentication</span><strong>Not connected</strong></div><div><span>OCR service</span><strong>Not connected</strong></div></div></section>
      </div>
    </div>
  )
}

export default function App() {
  const [active, setActive] = useState('Dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const content = {
    Dashboard: <Dashboard setActive={setActive} />,
    'New Verification': <VerificationWorkspace />,
    'Verification History': <EmptyFeature icon={Archive} title="Verification History" subtitle="Search and review previous document verification records." />,
    'Document Management': <EmptyFeature icon={FileText} title="Document Management" subtitle="Manage supported document categories and records." />,
    'Fraud Detection': <EmptyFeature icon={ShieldAlert} title="Fraud Detection" subtitle="Present available image-analysis findings alongside document previews." planned />,
    'Audit Trail': <EmptyFeature icon={Activity} title="Audit Trail" subtitle="Review verification actions and officer activity." planned />,
    Reports: <EmptyFeature icon={BarChart3} title="Reports &amp; Analytics" subtitle="Generate operational verification reports." planned />,
    Settings: <SettingsPage />,
  }

  return (
    <div className="app-shell">
      <Sidebar active={active} setActive={setActive} open={sidebarOpen} setOpen={setSidebarOpen} />
      <div className="main-shell">
        <Topbar title={active} setOpen={setSidebarOpen} />
        <main className="main-content">{content[active]}</main>
      </div>
    </div>
  )
}
