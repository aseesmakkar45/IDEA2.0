import React, { useRef, useEffect } from 'react';
import ForceGraph2D from 'react-force-graph-2d';

const GraphView = ({ graphData }) => {
  const fgRef = useRef();

  useEffect(() => {
    // Zoom to fit once loaded
    if (graphData.nodes.length > 0 && fgRef.current) {
        fgRef.current.d3Force('charge').strength(-150);
        setTimeout(() => fgRef.current.zoomToFit(400, 20), 800);
    }
  }, [graphData]);

  if (graphData.nodes.length === 0) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center text-slate-600 bg-rfigDark bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-slate-900 to-black">
         <div className="animate-pulse flex flex-col items-center">
            <svg className="w-24 h-24 mb-4 text-slate-800" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
            <p className="text-xl font-light tracking-widest text-slate-700">AWAITING GRID INITIATION</p>
         </div>
      </div>
    );
  }

  // Map backend format to react-force-graph format
  const data = {
    nodes: graphData.nodes.map(n => ({
      ...n,
      id: n.id,
      val: Math.max(1, (n.risk_score / 20)),
      color: n.risk_score > 80 ? '#F43F5E' : n.risk_score > 50 ? '#F59E0B' : '#38BDF8'
    })),
    links: graphData.edges.map(e => ({
      source: e.source,
      target: e.target,
      weight: e.weight
    }))
  };

  return (
    <div className="w-full h-full absolute inset-0 bg-black">
      <ForceGraph2D
        ref={fgRef}
        graphData={data}
        nodeLabel={n => `${n.id} \n Risk: ${n.risk_score.toFixed(1)}`}
        nodeColor={n => n.color}
        nodeRelSize={4}
        linkColor={() => 'rgba(255,255,255,0.1)'}
        linkDirectionalParticles={2}
        linkDirectionalParticleSpeed={d => Math.min(0.01 + Math.random()*0.01, 0.05)}
        linkDirectionalParticleWidth={1.5}
        backgroundColor="#050814"
        onNodeClick={n => console.log(n)}
      />
    </div>
  );
};

export default GraphView;
