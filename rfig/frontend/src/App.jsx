import React, { useState } from 'react';
import GraphView from './components/GraphView';
import ExplainabilityView from './components/ExplainabilityView';
import { generateData, buildGraph, extractFeatures, trainModel, getGraphData } from './api';
import { Database, Network, Cpu, ShieldAlert, CheckCircle, RefreshCw } from 'lucide-react';

function App() {
  const [pipelineState, setPipelineState] = useState(0);
  const [loading, setLoading] = useState(false);
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  const [logs, setLogs] = useState([]);

  const addLog = (msg) => setLogs(prev => [msg, ...prev].slice(0, 5));

  const handlePipelineStep = async (step) => {
    setLoading(true);
    try {
      if (step === 1) {
        addLog("Generating synthetic transactional graph...");
        const res = await generateData({ num_accounts: 500, num_transactions: 2000 });
        addLog(`Data generated. Fraud transactions: ${res.fraudulent_transactions}`);
        setPipelineState(1);
      } else if (step === 2) {
        addLog("Building NetworkX directed graph...");
        const res = await buildGraph();
        addLog(`Graph built: ${res.nodes} nodes, ${res.edges} edges`);
        setPipelineState(2);
      } else if (step === 3) {
         addLog("Mining features & embeddings natively...");
         const res = await extractFeatures();
         addLog(`Features pulled. Detected Patterns: ${JSON.stringify(res.patterns_detected)}`);
         setPipelineState(3);
      } else if (step === 4) {
         addLog("Training Isolation Forest ML Model...");
         const res = await trainModel();
         addLog(`Model Trained. Total Anomalies detected: ${res.anomalies_detected}`);
         setPipelineState(4);
         
         // Auto load Graph
         const gRes = await getGraphData(200);
         setGraphData(gRes);
         addLog("Loaded risk graph for visualization.");
      }
    } catch (err) {
      addLog(`Error: ${err.message}`);
    }
    setLoading(false);
  };

  return (
    <div className="flex h-screen w-full bg-rfigDark overflow-hidden text-slate-100">
      
      {/* Sidebar Controls */}
      <div className="w-80 bg-rfigCard flex flex-col items-center py-6 px-4 shadow-2xl z-10 border-r border-slate-700">
        <div className="mb-8 text-center flex flex-col items-center">
          <div className="w-16 h-16 rounded-full bg-rfigAccent bg-opacity-20 flex items-center justify-center mb-4 border border-rfigAccent">
             <ShieldAlert className="text-rfigAccent" size={32} />
          </div>
          <h1 className="text-2xl font-bold tracking-wider text-rfigAccent">R-FIG</h1>
          <p className="text-xs text-slate-400 mt-1 uppercase tracking-widest">Rashtriya Fraud Intel</p>
        </div>

        <div className="w-full flex flex-col gap-3">
          <Button 
            icon={<Database />} text="1. Generate Data" 
            onClick={() => handlePipelineStep(1)} 
            active={pipelineState >= 1} loading={loading && pipelineState === 0}
          />
          <Button 
            icon={<Network />} text="2. Build Graph" 
            onClick={() => handlePipelineStep(2)} 
            disabled={pipelineState < 1} active={pipelineState >= 2} loading={loading && pipelineState === 1}
          />
          <Button 
            icon={<RefreshCw />} text="3. Extract Features" 
            onClick={() => handlePipelineStep(3)} 
            disabled={pipelineState < 2} active={pipelineState >= 3} loading={loading && pipelineState === 2}
          />
          <Button 
            icon={<Cpu />} text="4. Train ML Model" 
            onClick={() => handlePipelineStep(4)} 
            disabled={pipelineState < 3} active={pipelineState >= 4} loading={loading && pipelineState === 3}
          />
        </div>

        <div className="mt-auto w-full">
           <div className="text-xs font-semibold text-slate-500 mb-2 uppercase tracking-wide">System Logs</div>
           <div className="h-32 w-full bg-slate-900 rounded p-2 overflow-y-auto text-[10px] font-mono text-slate-400 border border-slate-800">
             {logs.map((L, i) => <div key={i} className="mb-1 border-b border-slate-800 pb-1">{L}</div>)}
           </div>
        </div>
      </div>

      {/* Main Graph Area */}
      <div className="flex-1 flex flex-col relative h-full">
         <GraphView graphData={graphData} />
      </div>

      {/* Explainability Panel */}
      <div className="w-96 bg-rfigCard h-full shadow-2xl border-l border-slate-700 z-10 flex flex-col">
          <ExplainabilityView />
      </div>

    </div>
  );
}

const Button = ({ icon, text, onClick, disabled, active, loading }) => {
  return (
    <button 
      onClick={onClick}
      disabled={disabled || loading}
      className={`relative w-full flex items-center gap-3 px-4 py-3 rounded-lg font-semibold transition-all duration-300 overflow-hidden
        ${disabled ? 'opacity-50 cursor-not-allowed bg-slate-800 text-slate-500' : 'hover:-translate-y-1 hover:shadow-[0_0_15px_rgba(56,189,248,0.3)] bg-slate-800 text-slate-300'}
        ${active ? 'border-rfigAccent border text-white' : 'border border-transparent'}
      `}
    >
      {loading ? <RefreshCw className="animate-spin text-rfigAccent" size={20} /> : React.cloneElement(icon, { size: 20 })}
      <span>{text}</span>
      {active && !loading && <CheckCircle className="absolute right-4 text-rfigSuccess" size={16} />}
    </button>
  )
}

export default App;
