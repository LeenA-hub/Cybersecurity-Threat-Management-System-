



import { useEffect, useState } from "react";
import {
  LayoutDashboard, ShieldAlert, Activity, Network, BrainCircuit,
  ClipboardList, FileText, Settings, Bell, Search, ChevronDown,
  ArrowUpRight, ArrowDownRight, RefreshCw, Menu, X, Clock,
  CheckCircle2, AlertTriangle, CircleDot, Radio, Server,
  Eye, ArrowRight, Lighthouse, CalendarDays
} from "lucide-react";
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell
} from "recharts";
import "./App.css";

const API = "http://127.0.0.1:8000";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Security Events", icon: Activity },
  { name: "Incidents", icon: ShieldAlert },
  { name: "Network", icon: Network },
  { name: "AI Analyst", icon: BrainCircuit },
  { name: "Reports", icon: FileText },
  { name: "Settings", icon: Settings },
];

const demoEvents = [
  { id: 1, event_type: "failed_login", source_ip: "192.168.1.50", severity: "high", created_at: new Date().toISOString() },
  { id: 2, event_type: "suspicious_connection", source_ip: "10.0.0.24", severity: "medium", created_at: new Date().toISOString() },
  { id: 3, event_type: "network_traffic", source_ip: "192.168.1.12", severity: "low", created_at: new Date().toISOString() },
];

const demoIncidents = [
  { id: 1, title: "Repeated authentication failures", severity: "high", status: "open", event_id: 1 },
  { id: 2, title: "Unusual network connection", severity: "medium", status: "investigating", event_id: 2 },
];

const chartData = [
  { time: "08:00", events: 12, threats: 2 },
  { time: "09:00", events: 19, threats: 4 },
  { time: "10:00", events: 15, threats: 3 },
  { time: "11:00", events: 28, threats: 8 },
  { time: "12:00", events: 22, threats: 5 },
  { time: "13:00", events: 35, threats: 11 },
  { time: "14:00", events: 26, threats: 6 },
  { time: "15:00", events: 42, threats: 13 },
];

const severityColors = ["#c94740", "#e9b84e", "#a8bb83", "#a9c2df"];

function LighthouseLogo() {
  return (
    <svg className="lighthouse-logo" viewBox="0 0 100 100" role="img" aria-label="WATCHTower lighthouse">
      <path d="M45 17 L55 17 L61 75 L39 75 Z" fill="#c83c35" stroke="#8e2926" strokeWidth="2"/>
      <path d="M42 36 H58 L59 44 H41 Z M40 55 H60 L61 63 H39 Z" fill="#fff5e7"/>
      <path d="M39 75 H61 L69 86 H31 Z" fill="#8e2926"/>
      <path d="M43 17 L46 10 H54 L57 17 Z" fill="#c83c35"/>
      <path d="M46 10 V6 H54 V10 Z" fill="#272522"/>
      <path d="M45 24 L7 12 L43 32 Z" fill="#e9bd59" opacity=".9"/>
      <path d="M57 24 L93 12 L59 32 Z" fill="#e9bd59" opacity=".9"/>
      <path d="M46 18 H54 V25 H46 Z" fill="#fff5e7"/>
    </svg>
  );
}

function Severity({ value }: { value: string }) {
  return <span className={`severity severity-${(value || "low").toLowerCase()}`}>{value || "low"}</span>;
}

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [events, setEvents] = useState<any[]>(demoEvents);
  const [incidents, setIncidents] = useState<any[]>(demoIncidents);
  const [summary, setSummary] = useState<any>(null);
  const [network, setNetwork] = useState<any>(null);
  const [connected, setConnected] = useState(false);
  const [loading, setLoading] = useState(false);
  const [analystId, setAnalystId] = useState("1");
  const [analysis, setAnalysis] = useState<any>(null);
  const [notice, setNotice] = useState("");

  async function loadData() {
    setLoading(true);
    try {
      const [dashboardRes, eventsRes, incidentsRes, networkRes] = await Promise.all([
        fetch(`${API}/dashboard/summary`),
        fetch(`${API}/events/`),
        fetch(`${API}/incidents/`),
        fetch(`${API}/network/summary`)
      ]);

      if (![dashboardRes, eventsRes, incidentsRes, networkRes].every(r => r.ok)) {
        throw new Error("API request failed");
      }

      const [dashboard, eventData, incidentData, networkData] = await Promise.all([
        dashboardRes.json(), eventsRes.json(), incidentsRes.json(), networkRes.json()
      ]);

      setSummary(dashboard);
      setEvents(eventData);
      setIncidents(incidentData);
      setNetwork(networkData);
      setConnected(true);
      setNotice("");
    } catch {
      setConnected(false);
      setNotice("Showing sample data. Start the WATCHTower backend and enable frontend access to load live data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  async function investigate() {
    setAnalysis(null);
    try {
      const response = await fetch(`${API}/analyst/investigate/${analystId}`, { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Investigation failed");
      setAnalysis(data);
    } catch (error: any) {
      setAnalysis({ error: error.message || "Could not reach the analyst API." });
    }
  }

  async function updateIncident(id: number, status: string) {
    try {
      const response = await fetch(`${API}/incidents/${id}/status`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
      if (!response.ok) throw new Error("Could not update incident");
      await loadData();
    } catch {
      setNotice("Could not update incident. Check that the backend is running and connected.");
    }
  }

  const totalEvents = summary?.overview?.total_events ?? events.length;
  const totalIncidents = summary?.overview?.total_incidents ?? incidents.length;
  const criticalCount = summary?.event_severity?.critical ?? events.filter(e => e.severity === "critical").length;
  const highCount = summary?.event_severity?.high ?? events.filter(e => e.severity === "high").length;
  const openCount = summary?.incident_status?.open ?? incidents.filter(i => i.status === "open").length;

  function PageHeading({ title, subtitle }: { title: string; subtitle: string }) {
    return (
      <div className="page-heading">
        <div><p className="eyebrow">WATCHTOWER / SECURITY OPERATIONS</p><h1>{title}</h1><p>{subtitle}</p></div>
        <button className="refresh-button" onClick={loadData}><RefreshCw size={15} className={loading ? "spin" : ""}/> Refresh</button>
      </div>
    );
  }

  function Dashboard() {
    return (
      <>
        <div className="welcome-row">
          <div><p className="eyebrow">WEDNESDAY, DECEMBER 30</p><h1>Good evening, Analyst.</h1><p>Your security operations overview is ready. Here's what's happening across your environment.</p></div>
          <div className="status-pill"><span className="pulse-dot"/> {connected ? "Backend connected" : "Demo mode"}</div>
        </div>

        {notice && <div className="notice"><AlertTriangle size={16}/>{notice}</div>}

        <div className="metric-grid">
          <div className="metric-card yellow"><div className="metric-top"><span>Total events</span><Activity/></div><strong>{totalEvents}</strong><small>Recorded security events</small><div className="metric-decoration">✳</div></div>
          <div className="metric-card pink"><div className="metric-top"><span>Active incidents</span><ShieldAlert/></div><strong>{openCount}</strong><small>Incidents requiring attention</small><div className="metric-decoration">♡</div></div>
          <div className="metric-card sage"><div className="metric-top"><span>High / critical alerts</span><AlertTriangle/></div><strong>{highCount + criticalCount}</strong><small>{criticalCount} critical · {highCount} high severity</small><div className="metric-decoration">◈</div></div>
          <div className="metric-card blue"><div className="metric-top"><span>Total incidents</span><ClipboardList/></div><strong>{totalIncidents}</strong><small>Tracked investigations</small><div className="metric-decoration">✳</div></div>
        </div>

        <div className="dashboard-grid">
          <section className="panel activity-panel">
            <div className="panel-heading"><div><h2>Security activity</h2><p>Event volume throughout the day</p></div><span className="mini-tag">TODAY</span></div>
            <div className="chart-legend"><span><i className="legend-event"/> Events</span><span><i className="legend-threat"/> Threat indicators</span></div>
            <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><AreaChart data={chartData} margin={{ top: 10, right: 8, left: -20, bottom: 0 }}><defs><linearGradient id="eventFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#d6b65e" stopOpacity={0.35}/><stop offset="100%" stopColor="#d6b65e" stopOpacity={0.02}/></linearGradient><linearGradient id="threatFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#c77ca8" stopOpacity={0.25}/><stop offset="100%" stopColor="#c77ca8" stopOpacity={0.02}/></linearGradient></defs><CartesianGrid stroke="#eae3d8" strokeDasharray="3 4" vertical={false}/><XAxis dataKey="time" tickLine={false} axisLine={false} tick={{ fill: "#898276", fontSize: 11 }}/><YAxis tickLine={false} axisLine={false} tick={{ fill: "#898276", fontSize: 11 }}/><Tooltip contentStyle={{ background: "#fffaf1", border: "1px solid #e8dfd0", borderRadius: 12 }}/><Area type="monotone" dataKey="events" stroke="#c3a04a" strokeWidth={2.5} fill="url(#eventFill)"/><Area type="monotone" dataKey="threats" stroke="#c77ca8" strokeWidth={2.5} fill="url(#threatFill)"/></AreaChart></ResponsiveContainer></div>
          </section>

          <section className="panel severity-panel">
            <div className="panel-heading"><div><h2>Event severity</h2><p>Distribution of recorded events</p></div></div>
            <div className="severity-chart"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={[{name:"Critical",value:criticalCount},{name:"High",value:highCount},{name:"Medium",value:events.filter(e=>e.severity==="medium").length},{name:"Low",value:events.filter(e=>e.severity==="low").length}]} dataKey="value" nameKey="name" innerRadius={55} outerRadius={78} paddingAngle={4}><Cell fill={severityColors[0]}/><Cell fill={severityColors[1]}/><Cell fill={severityColors[2]}/><Cell fill={severityColors[3]}/></Pie><Tooltip/></PieChart></ResponsiveContainer><div className="donut-label"><strong>{totalEvents}</strong><span>events</span></div></div>
            <div className="severity-legend">{["Critical","High","Medium","Low"].map((name,i)=><div key={name}><span><i style={{background:severityColors[i]}}/>{name}</span><b>{[criticalCount,highCount,events.filter(e=>e.severity==="medium").length,events.filter(e=>e.severity==="low").length][i]}</b></div>)}</div>
          </section>
        </div>

        <section className="panel events-panel">
          <div className="panel-heading"><div><h2>Recent security events</h2><p>The latest activity recorded by WATCHTower</p></div><button className="text-button" onClick={()=>setActivePage("Security Events")}>View all <ArrowRight size={15}/></button></div>
          <EventTable rows={events.slice(0,5)}/>
        </section>
      </>
    );
  }

  function EventTable({ rows }: { rows: any[] }) {
    return <div className="table-scroll"><table><thead><tr><th>EVENT</th><th>SOURCE IP</th><th>SEVERITY</th><th>TIME</th><th>STATUS</th></tr></thead><tbody>{rows.length ? rows.map(event=><tr key={event.id}><td><strong>{(event.event_type || "Security event").replaceAll("_"," ")}</strong><small>Event #{event.id}</small></td><td className="ip-cell">{event.source_ip || "Unknown"}</td><td><Severity value={event.severity}/></td><td>{event.created_at ? new Date(event.created_at).toLocaleString() : "Unknown"}</td><td><span className="table-status"><span/> Recorded</span></td></tr>) : <tr><td colSpan={5} className="empty-state">No security events recorded yet.</td></tr>}</tbody></table></div>;
  }

  function EventsPage() {
    return <><PageHeading title="Security events" subtitle="Review and monitor recorded security activity."/><section className="panel"><div className="panel-heading"><div><h2>Event feed</h2><p>{events.length} events currently displayed</p></div><span className="mini-tag">LATEST FIRST</span></div><EventTable rows={events}/></section></>;
  }

  function IncidentsPage() {
    return <><PageHeading title="Incident center" subtitle="Track investigations and manage incident status."/><div className="metric-grid compact"><div className="metric-card pink"><span>Open</span><strong>{openCount}</strong></div><div className="metric-card yellow"><span>Investigating</span><strong>{incidents.filter(i=>i.status==="investigating").length}</strong></div><div className="metric-card sage"><span>Resolved</span><strong>{incidents.filter(i=>i.status==="resolved").length}</strong></div><div className="metric-card blue"><span>Total</span><strong>{totalIncidents}</strong></div></div><section className="panel"><div className="panel-heading"><div><h2>Incident register</h2><p>Update the status of each investigation.</p></div></div><div className="incident-list">{incidents.map(incident=><div className="incident-row" key={incident.id}><div className="incident-icon"><ShieldAlert/></div><div className="incident-info"><strong>{incident.title}</strong><small>Incident #{incident.id} · Event #{incident.event_id ?? "N/A"}</small></div><Severity value={incident.severity}/><select value={incident.status} onChange={e=>updateIncident(incident.id,e.target.value)}><option value="open">Open</option><option value="investigating">Investigating</option><option value="resolved">Resolved</option><option value="closed">Closed</option></select></div>)}</div>{!incidents.length&&<p className="empty-state">No incidents recorded yet.</p>}</section></>;
  }

  function NetworkPage() {
    return <><PageHeading title="Network overview" subtitle="Explore network activity from ingested security events."/><div className="metric-grid compact"><div className="metric-card blue"><span>Connections</span><strong>{network?.total_connections ?? "—"}</strong></div><div className="metric-card yellow"><span>High severity</span><strong>{network?.high_severity_events ?? "—"}</strong></div><div className="metric-card sage"><span>Protocols</span><strong>{network?.protocol_distribution?.length ?? "—"}</strong></div></div><section className="panel"><div className="panel-heading"><div><h2>Protocol distribution</h2><p>Based on stored network events</p></div></div>{network?.protocol_distribution?.length ? network.protocol_distribution.map((p:any)=><div className="protocol-row" key={p.protocol}><strong>{p.protocol}</strong><div className="protocol-bar"><span style={{width:`${Math.min(100,p.count / Math.max(1,network.total_connections)*100)}%`}}/></div><b>{p.count}</b></div>) : <p className="empty-state">No live network summary available yet.</p>}</section></>;
  }

  function AnalystPage() {
    return <><PageHeading title="AI security analyst" subtitle="Request an investigation of a stored security event."/><section className="panel analyst-panel"><div className="analyst-icon"><BrainCircuit size={28}/></div><h2>Investigate a security event</h2><p>Enter an existing event ID to retrieve its rule-based investigation, ML result and recommendations.</p><div className="analyst-form"><input value={analystId} onChange={e=>setAnalystId(e.target.value)} type="number" min="1" placeholder="Event ID"/><button className="primary-button" onClick={investigate}>Investigate <ArrowRight size={16}/></button></div>{analysis&&<div className="analysis-result">{analysis.error ? <p className="error-text">{analysis.error}</p> : <><div className="result-top"><h3>Investigation result</h3><Severity value={analysis.risk_level}/></div><p>{analysis.analyst_summary}</p><h4>Observations</h4><ul>{analysis.observations?.map((item:string,i:number)=><li key={i}>{item}</li>)}</ul><h4>Recommendations</h4><ul>{analysis.recommendations?.map((item:string,i:number)=><li key={i}>{item}</li>)}</ul></>}</div>}</section></>;
  }

  function ReportsPage() {
    return <><PageHeading title="Reports & insights" subtitle="A quick overview of your current security records."/><div className="metric-grid"><div className="metric-card yellow"><span>Events recorded</span><strong>{totalEvents}</strong></div><div className="metric-card pink"><span>Incidents tracked</span><strong>{totalIncidents}</strong></div><div className="metric-card sage"><span>High alerts</span><strong>{highCount}</strong></div><div className="metric-card blue"><span>Critical alerts</span><strong>{criticalCount}</strong></div></div><section className="panel"><h2>Current data source</h2><p>{connected ? "Connected to the WATCHTower FastAPI backend." : "Using sample dashboard data because the backend connection is not available."}</p><button className="primary-button" onClick={loadData}>Refresh report <RefreshCw size={15}/></button></section></>;
  }

  function SettingsPage() {
    return <><PageHeading title="Settings" subtitle="Application status and connection details."/><section className="panel settings-panel"><div className="setting-row"><div><strong>Backend API</strong><small>{API}</small></div><span className={`status-label ${connected?"online":"offline"}`}>{connected?"Connected":"Not connected"}</span></div><div className="setting-row"><div><strong>Application</strong><small>WATCHTower 1.0.0</small></div><span className="status-label online">Running</span></div><div className="setting-row"><div><strong>Data mode</strong><small>{connected?"Live API data":"Sample fallback data"}</small></div><button className="secondary-button" onClick={loadData}>Check connection</button></div></section></>;
  }

  const pages: Record<string, () => React.ReactNode> = {
    Dashboard, "Security Events": EventsPage, Incidents: IncidentsPage,
    Network: NetworkPage, "AI Analyst": AnalystPage, Reports: ReportsPage, Settings: SettingsPage
  };

  return (
    <div className="app-shell">
      {mobileMenu && <button className="mobile-overlay" onClick={()=>setMobileMenu(false)} aria-label="Close menu"/>}
      <aside className={`sidebar ${mobileMenu?"sidebar-open":""}`}>
        <div className="brand"><LighthouseLogo/><div><strong>WATCHTower</strong><small>SECURITY OPERATIONS</small></div><button className="close-menu" onClick={()=>setMobileMenu(false)}><X/></button></div>
        <div className="nav-label">WORKSPACE</div>
        <nav>{navigation.map(item=>{const Icon=item.icon;return <button key={item.name} className={`nav-item ${activePage===item.name?"active":""}`} onClick={()=>{setActivePage(item.name);setMobileMenu(false)}}><Icon size={18}/><span>{item.name}</span>{item.name==="Incidents"&&openCount>0&&<i className="nav-count">{openCount}</i>}</button>})}</nav>
        <div className="sidebar-bottom"><div className="sidebar-status"><span className="pulse-dot"/><div><strong>WATCHTower status</strong><small>{connected?"Connected to API":"Demo environment"}</small></div></div><div className="user-profile"><div className="avatar">A</div><div><strong>Security Analyst</strong><small>Administrator</small></div><ChevronDown size={15}/></div></div>
      </aside>

      <main className="main-area">
        <header className="topbar"><button className="mobile-menu" onClick={()=>setMobileMenu(true)}><Menu/></button><div className="breadcrumb">Workspace <span>/</span> <strong>{activePage}</strong></div><div className="topbar-actions"><div className="search-box"><Search size={15}/><input placeholder="Search dashboard..."/></div><button className="icon-button" aria-label="Notifications"><Bell size={18}/><i/></button><div className="top-avatar">A</div></div></header>
        <div className="content-area">
          {pages[activePage]()}
          <footer className="footer"><span>© 2026 WATCHTower Security Operations</span><span><span className="pulse-dot"/> System monitoring interface</span></footer>
        </div>
      </main>
    </div>
  );
}

export default App;
