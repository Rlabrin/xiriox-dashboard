import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell, Legend } from 'recharts';
import { motion } from 'framer-motion';
import { DollarSign, FileText, TrendingUp, FolderKanban, Users, RefreshCw, ArrowUpRight, ArrowDownRight, Activity, Award } from 'lucide-react';

const COLORS = { primary: '#3b82f6', success: '#10b981', warning: '#f59e0b', danger: '#ef4444', purple: '#8b5cf6', pink: '#ec4899', cyan: '#06b6d4' };
const CHART_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4'];

const formatCLP = (v) => { if(v===null||v===undefined||isNaN(v))return "$0"; if(v>=1e9)return '$'+(v/1e9).toFixed(1)+'B'; if(v>=1e6)return '$'+(v/1e6).toFixed(1)+'M'; if(v>=1e3)return '$'+(v/1e3).toFixed(0)+'K'; return '$'+v.toLocaleString('es-CL'); };
const formatNumber = (v) => v.toLocaleString('es-CL');

const KPICard = ({ title, value, subtitle, icon: Icon, color, delay = 0, trend }) => (
  <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, delay }} whileHover={{ scale: 1.02, y: -5 }}
    style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)', cursor: 'pointer', position: 'relative', overflow: 'hidden' }}>
    <motion.div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: '3px', background: 'linear-gradient(90deg, transparent, '+color+', transparent)', backgroundSize: '200% 100%' }} animate={{ backgroundPosition: ['200% center', '-200% center'] }} transition={{ duration: 3, repeat: Infinity, ease: 'linear' }} />
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
      <div>
        <p style={{ color: '#94a3b8', fontSize: '14px', marginBottom: '8px', fontWeight: 500 }}>{title}</p>
        <motion.h2 style={{ fontSize: '32px', fontWeight: 700, color: '#f1f5f9', marginBottom: '4px' }} initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: 'spring', stiffness: 200, delay: delay + 0.2 }}>{value}</motion.h2>
        {subtitle && <p style={{ color: '#64748b', fontSize: '13px', display: 'flex', alignItems: 'center', gap: '4px' }}>{trend === 'up' && <ArrowUpRight size={14} color={COLORS.success} />}{trend === 'down' && <ArrowDownRight size={14} color={COLORS.danger} />}{subtitle}</p>}
      </div>
      <motion.div whileHover={{ rotate: 15, scale: 1.1 }} style={{ background: 'linear-gradient(135deg, '+color+'20, '+color+'40)', borderRadius: '12px', padding: '12px', border: '1px solid '+color+'30' }}><Icon size={24} color={color} /></motion.div>
    </div>
  </motion.div>
);

const CurrencyCard = ({ name, value, delay = 0 }) => {
  const flags = { USD: '🇺🇸', EUR: '🇪🇺', UF: '🇨🇱' };
  return (
    <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.4, delay }} whileHover={{ scale: 1.05, x: 5 }}
      style={{ background: 'rgba(30,41,59,0.6)', borderRadius: '12px', padding: '16px 20px', display: 'flex', alignItems: 'center', gap: '16px', border: '1px solid rgba(255,255,255,0.05)', cursor: 'pointer' }}>
      <span style={{ fontSize: '28px' }}>{flags[name] || ''}</span>
      <div style={{ flex: 1 }}><p style={{ color: '#94a3b8', fontSize: '12px', fontWeight: 500 }}>{name}</p><motion.p style={{ color: '#f1f5f9', fontSize: '20px', fontWeight: 600 }} key={value} initial={{ opacity: 0 }} animate={{ opacity: 1 }}>${formatNumber(value)}</motion.p></div>
      <Activity size={16} color={COLORS.cyan} />
    </motion.div>
  );
};

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (<motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} style={{ background: 'rgba(15,23,42,0.95)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px', padding: '12px 16px' }}>
      <p style={{ color: '#94a3b8', fontSize: '12px', marginBottom: '8px' }}>{label}</p>
      {payload.map((item, i) => (<p key={i} style={{ color: item.color, fontSize: '14px', fontWeight: 600 }}>{item.name}: {formatCLP(item.value)}</p>))}
    </motion.div>);
  }
  return null;
};

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [mesesMostrar, setMesesMostrar] = useState(24);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [datosAnuales, setDatosAnuales] = useState([]);
  const [topClientes, setTopClientes] = useState([]);
  const [facturasPorCobrar, setFacturasPorCobrar] = useState({ cantidad: 0, total_pendiente: 0 });
  const [porFacturar, setPorFacturar] = useState({ cantidad: 0, monto_total: 0 });
  const [showMetrics, setShowMetrics] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/dashboard/completo');
      const json = await res.json();
      setData(json);
      setLastUpdate(new Date());
      // Fetch Por Facturar
      try {
        const porFacturarRes = await fetch('/api/por-facturar');
        const porFacturarJson = await porFacturarRes.json();
        setPorFacturar(porFacturarJson);
      } catch (err) { console.error('Error fetching por-facturar:', err); }
    } catch (e) { console.error('Error:', e); }
    setLoading(false);
  };

  const fetchMetrics = async () => {
    try {
      const [anualRes, clientesRes] = await Promise.all([
        fetch('/api/datos/anual'),
        fetch('/api/datos/top-clientes')
      ]);
      const anual = await anualRes.json();
      const clientes = await clientesRes.json();
      setDatosAnuales(anual);
      setTopClientes(clientes);
      setShowMetrics(true);
    } catch (e) { console.error('Error fetching metrics:', e); }
  };

  useEffect(() => { fetchData(); }, []);

  if (loading || !data) return (<div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}><motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}><RefreshCw size={48} color={COLORS.primary} /></motion.div></div>);

  const datosFiltrados = data.mensual ? data.mensual.slice(-mesesMostrar) : [];
  const maxYAnual = datosAnuales.length > 0 ? Math.max(...datosAnuales.map(d => Math.max(d.ingresos || 0, d.gastos || 0, d.margen || 0))) : 0;
  const maxY = Math.max(...datosFiltrados.map(d => Math.max(d.ingresos || 0, d.gastos || 0)), 0);

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)', padding: '32px', color: '#f1f5f9' }}>
      <div style={{ maxWidth: '1600px', margin: '0 auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px' }}>
          <div><h1 style={{ fontSize: '28px', fontWeight: 700, marginBottom: '4px' }}>Dashboard Ejecutivo</h1><p style={{ color: '#64748b', fontSize: '14px' }}>Xiriox Soluciones de Ingeniería</p></div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            {lastUpdate && <p style={{ color: '#64748b', fontSize: '13px' }}>Actualizado: {lastUpdate.toLocaleTimeString('es-CL')}</p>}
            <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }} onClick={fetchData} style={{ background: 'linear-gradient(135deg, #3b82f6, #2563eb)', border: 'none', borderRadius: '12px', padding: '12px 24px', color: 'white', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 600 }}><RefreshCw size={18} />Actualizar</motion.button>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '24px', marginBottom: '32px' }}>
          <KPICard title="Facturas por Cobrar" value={formatCLP(data.facturas?.emitidas?.monto || 0)} subtitle={`${data.facturas?.emitidas?.cantidad || 0} facturas`} icon={FileText} color={COLORS.success} delay={0.1} trend="up" />
          <KPICard title="Facturas en Borrador" value={formatCLP(data.facturas?.borrador?.monto || 0)} subtitle={`${data.facturas?.borrador?.cantidad || 0} pendientes`} icon={FileText} color={COLORS.warning} delay={0.2} />
          <KPICard title="Pipeline CRM" value={formatCLP(data.crm_total || 0)} subtitle={`${data.crm?.length || 0} oportunidades`} icon={TrendingUp} color={COLORS.primary} delay={0.3} trend="up" />
          <KPICard title="Por Facturar" value={formatCLP(porFacturar.monto_total || 0)} subtitle={`${porFacturar.cantidad || 0} ordenes pendientes`} icon={FileText} color={COLORS.orange} delay={0.4} />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '280px 1fr', gap: '24px', marginBottom: '32px' }}>
          <motion.div initial={{ opacity: 0, x: -30 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.5, delay: 0.5 }} style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)' }}>
            <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}><DollarSign size={18} color={COLORS.success} />Tipos de Cambio</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {data.monedas && Object.entries(data.monedas).map(([name, info], i) => (<CurrencyCard key={name} name={name} value={info.valor} delay={0.6 + i * 0.1} />))}
            </div>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, delay: 0.6 }} 
            onClick={() => !showMetrics && fetchMetrics()}
            style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)', cursor: showMetrics ? 'default' : 'pointer' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600 }}>Ingresos vs Gastos</h3>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                {!showMetrics && <span style={{ color: '#64748b', fontSize: '12px' }}>Clic para ver más métricas</span>}
                <select value={mesesMostrar} onChange={(e) => setMesesMostrar(Number(e.target.value))} style={{ background: 'rgba(30,41,59,0.8)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: '8px', padding: '8px 12px', color: '#f1f5f9', cursor: 'pointer' }}>
                  <option value={3}>3 meses</option>
                  <option value={6}>6 meses</option>
                  <option value={12}>12 meses</option>
                  <option value={24}>24 meses</option>
                  <option value={36}>3 años</option>
                  <option value={48}>4 años</option>
                  <option value={60}>5 años</option>
                  <option value={72}>6 años</option>
                </select>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={datosFiltrados}>
                <defs>
                  <linearGradient id="colorIng" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor={COLORS.success} stopOpacity={0.4}/><stop offset="95%" stopColor={COLORS.success} stopOpacity={0}/></linearGradient>
                  <linearGradient id="colorGas" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor={COLORS.danger} stopOpacity={0.4}/><stop offset="95%" stopColor={COLORS.danger} stopOpacity={0}/></linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" /><XAxis dataKey="mes" stroke="#64748b" fontSize={12} interval={Math.max(0, Math.floor(datosFiltrados.length / 12) - 1)} angle={mesesMostrar > 24 ? -45 : 0} textAnchor={mesesMostrar > 24 ? "end" : "middle"} height={mesesMostrar > 24 ? 60 : 30} /><YAxis stroke="#64748b" fontSize={12} tickFormatter={formatCLP} domain={[0, maxY]} /><Tooltip content={<CustomTooltip />} /><Legend />
                <Area type="monotone" dataKey="ingresos" name="Ingresos" stroke={COLORS.success} fillOpacity={1} fill="url(#colorIng)" strokeWidth={2} />
                <Area type="monotone" dataKey="gastos" name="Gastos" stroke={COLORS.danger} fillOpacity={1} fill="url(#colorGas)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </motion.div>
        </div>

        {showMetrics && (
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', marginBottom: '32px' }}>
            <motion.div style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)' }}>
              <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}><TrendingUp size={18} color={COLORS.primary} />Acumulado por Año</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={datosAnuales}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                  <XAxis dataKey="anio" stroke="#64748b" fontSize={12} />
                  <YAxis stroke="#64748b" fontSize={12} tickFormatter={formatCLP} domain={[0, maxYAnual]} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Bar dataKey="ingresos" name="Ingresos" fill={COLORS.success} radius={[4, 4, 0, 0]} />
                  <Bar dataKey="gastos" name="Gastos" fill={COLORS.danger} radius={[4, 4, 0, 0]} />
                  <Bar dataKey="margen" name="Margen" fill={COLORS.primary} radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </motion.div>

            <motion.div style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)' }}>
              <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}><Award size={18} color={COLORS.warning} />Top 10 Clientes</h3>
              <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
                {topClientes.map((cliente, i) => (
                  <motion.div key={i} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.05 }}
                    style={{ display: 'flex', alignItems: 'center', padding: '12px', borderBottom: '1px solid rgba(255,255,255,0.05)', gap: '12px' }}>
                    <div style={{ width: '28px', height: '28px', borderRadius: '50%', background: CHART_COLORS[i % CHART_COLORS.length], display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '12px', fontWeight: 700 }}>{i + 1}</div>
                    <div style={{ flex: 1 }}>
                      <p style={{ color: '#f1f5f9', fontSize: '14px', fontWeight: 500, marginBottom: '2px' }}>{cliente.cliente}</p>
                      <p style={{ color: '#64748b', fontSize: '12px' }}>{cliente.num_facturas} facturas</p>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                      <p style={{ color: COLORS.success, fontSize: '14px', fontWeight: 600 }}>{formatCLP(cliente.total_facturado)}</p>
                    </div>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          </motion.div>
        )}

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, delay: 0.7 }} style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)' }}>
            <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}><Users size={18} color={COLORS.primary} />Pipeline CRM por Etapa</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={data.crm.etapas} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" /><XAxis type="number" stroke="#64748b" fontSize={12} tickFormatter={formatCLP} /><YAxis dataKey="etapa" type="category" stroke="#64748b" fontSize={11} width={100} /><Tooltip content={<CustomTooltip />} />
                <Bar dataKey="pipeline_total" name="Pipeline" radius={[0, 8, 8, 0]}>{(data.crm?.etapas||[]).map((e, i) => (<Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />))}</Bar>
              </BarChart>
            </ResponsiveContainer>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, delay: 0.8 }} style={{ background: 'linear-gradient(135deg, rgba(30,41,59,0.8) 0%, rgba(15,23,42,0.9) 100%)', borderRadius: '16px', padding: '24px', border: '1px solid rgba(255,255,255,0.1)' }}>
            <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}><FolderKanban size={18} color={COLORS.purple} />Proyectos por Estado</h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart><Pie data={data.proyectos.estados} cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={5} dataKey="cantidad" nameKey="estado" label={({ estado, percent }) => estado+' ('+(percent*100).toFixed(0)+'%)'} labelLine={false}>{(data.proyectos?.estados||[]).map((e, i) => (<Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />))}</Pie><Tooltip /></PieChart>
            </ResponsiveContainer>
          </motion.div>
        </div>

        <motion.footer initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 1 }} style={{ textAlign: 'center', marginTop: '40px', padding: '20px', color: '#64748b', fontSize: '13px' }}><p>Dashboard Ejecutivo Xiriox © 2026 | Datos en tiempo real desde Odoo 19</p></motion.footer>
      </div>
    </div>
  );
}

export default App;
