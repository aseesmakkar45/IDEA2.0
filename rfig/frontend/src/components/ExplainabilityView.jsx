import React, { useState } from 'react';
import { getExplainability } from '../api';
import { Search, AlertTriangle, ShieldCheck, Activity } from 'lucide-react';

const ExplainabilityView = () => {
  const [nodeId, setNodeId] = useState('');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!nodeId.trim()) return;
    
    setLoading(true);
    setError('');
    setData(null);
    try {
      const res = await getExplainability(nodeId);
      if (res.error) {
        setError(res.error);
      } else {
        setData(res);
      }
    } catch (err) {
      setError("Failed to fetch node explainability or node not loaded.");
    }
    setLoading(false);
  };

  return (
    <div className="w-full h-full flex flex-col bg-rfigCard text-slate-200">
      <div className="p-6 border-b border-slate-700 bg-slate-900/50">
        <h2 className="text-xl font-bold mb-4 text-white flex items-center gap-2">
           <Activity className="text-rfigAccent" /> Neural Explainability
        </h2>
        <form onSubmit={handleSearch} className="relative">
           <input 
             type="text" 
             placeholder="Search Account ID (e.g. ACC_000010)"
             value={nodeId}
             onChange={(e) => setNodeId(e.target.value)}
             className="w-full bg-slate-950 border border-slate-700 rounded-lg py-3 px-4 pl-10 text-sm focus:outline-none focus:border-rfigAccent transition-colors text-white"
           />
           <Search size={18} className="absolute left-3 top-3.5 text-slate-500" />
           <button type="submit" className="hidden"></button>
        </form>
      </div>

      <div className="flex-1 overflow-y-auto p-6">
         {loading && <div className="text-center text-slate-500 py-10">Running inference...</div>}
         {error && <div className="text-rfigDanger text-sm bg-rfigDanger/10 p-4 rounded-lg border border-rfigDanger/20">{error}</div>}
         
         {data && !loading && !error && (
           <div className="animate-fade-in flex flex-col gap-6">
             
             {/* Risk Score Widget */}
             <div className="bg-slate-900 rounded-xl p-5 border shadow-inner flex flex-col items-center justify-center 
                ${data.risk_score > 75 ? 'border-rfigDanger' : data.risk_score > 40 ? 'border-yellow-500' : 'border-rfigSuccess'}">
                <div className={`text-4xl font-extrabold pb-1
                  ${data.risk_score > 75 ? 'text-rfigDanger' : data.risk_score > 40 ? 'text-yellow-500' : 'text-rfigSuccess'}`}>
                  {data.risk_score.toFixed(1)}<span className="text-xl text-slate-500 opacity-50">%</span>
                </div>
                <div className="text-xs uppercase tracking-widest text-slate-400 font-semibold mb-3">Model Risk Confidence</div>
                <div className={`px-4 py-1 rounded-full text-xs font-bold uppercase tracking-wide flex items-center gap-2
                    ${data.risk_score > 75 ? 'bg-rfigDanger/20 text-rfigDanger' : 'bg-rfigSuccess/20 text-rfigSuccess'}
                `}>
                   {data.risk_score > 75 ? <AlertTriangle size={14}/> : <ShieldCheck size={14} />}
                   {data.risk_score > 75 ? 'Critical Fraud Threat' : 'Nominal Activity'}
                </div>
             </div>

             {/* Detection Reasons */}
             <div>
                <h3 className="text-xs text-slate-400 uppercase tracking-widest mb-3 border-b border-slate-700 pb-2">Heuristic Match Logic</h3>
                <ul className="space-y-3">
                   {data.reasons.map((r, i) => (
                     <li key={i} className="bg-slate-800/50 p-3 rounded-lg text-sm text-slate-300 border border-slate-700/50 shadow-sm">
                       {r}
                     </li>
                   ))}
                </ul>
             </div>

             {/* Multivariate Anomalies */}
             <div>
                <h3 className="text-xs text-slate-400 uppercase tracking-widest mb-3 border-b border-slate-700 pb-2">Multivariate Anomalies</h3>
                <div className="flex flex-col gap-2">
                   {Object.keys(data.top_features).length === 0 && <span className="text-sm text-slate-500 italic">No significant univariate deviations detected. Flagged via abstract embeddings network topology.</span>}
                   {Object.entries(data.top_features).map(([key, val], i) => (
                      <div key={i} className="flex justify-between items-center bg-slate-900 p-3 rounded text-sm border-l-2 border-rfigAccent">
                         <span className="font-mono text-rfigAccent">{key}</span>
                         <span className="text-slate-400 text-xs">{val}</span>
                      </div>
                   ))}
                </div>
             </div>

           </div>
         )}
      </div>
    </div>
  )
}

export default ExplainabilityView;
