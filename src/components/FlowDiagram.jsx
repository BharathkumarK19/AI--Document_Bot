import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  Background,
  Controls,
  Handle,
  MarkerType,
  MiniMap,
  Position,
  ReactFlow,
  ReactFlowProvider
} from "@xyflow/react";

import "@xyflow/react/dist/style.css";

function LearningNode({ data }) {
  return (
    <div className="flow-node rounded-[22px] border border-sky-100 bg-white px-4 py-4 shadow-[0_18px_36px_rgba(14,116,144,0.1)]">
      <Handle type="target" position={Position.Left} className="!border-none !bg-sky-400" />
      <div className="text-xs uppercase tracking-[0.24em] text-sky-600">Step</div>
      <div className="mt-2 font-sans text-lg font-semibold text-slate-900">{data.title}</div>
      <div className="mt-2 text-sm leading-6 text-slate-600">{data.desc}</div>
      <Handle type="source" position={Position.Right} className="!border-none !bg-sky-500" />
    </div>
  );
}

const nodeTypes = { learning: LearningNode };

function buildNodes(steps, visibleCount) {
  return steps.slice(0, visibleCount).map((step, index) => ({
    id: step.id,
    type: "learning",
    position: {
      x: index * 260,
      y: index % 2 === 0 ? 40 : 210
    },
    data: {
      title: step.title,
      desc: step.desc
    }
  }));
}

function buildEdges(steps, visibleCount) {
  return steps.slice(0, visibleCount - 1).map((step, index) => ({
    id: `${step.id}-${steps[index + 1].id}`,
    source: step.id,
    target: steps[index + 1].id,
    type: "smoothstep",
    animated: true,
    markerEnd: {
      type: MarkerType.ArrowClosed
    },
    style: {
      stroke: "#38BDF8",
      strokeWidth: 2
    }
  }));
}

function FlowDiagramCanvas({ steps = [] }) {
  const [visibleCount, setVisibleCount] = useState(1);

  useEffect(() => {
    setVisibleCount(1);
    if (!steps.length) {
      return undefined;
    }

    const intervalId = window.setInterval(() => {
      setVisibleCount((current) => {
        if (current >= steps.length) {
          window.clearInterval(intervalId);
          return current;
        }
        return current + 1;
      });
    }, 360);

    return () => window.clearInterval(intervalId);
  }, [steps]);

  const nodes = useMemo(() => buildNodes(steps, visibleCount), [steps, visibleCount]);
  const edges = useMemo(() => buildEdges(steps, visibleCount), [steps, visibleCount]);

  return (
    <div className="flow-shell h-[520px] overflow-hidden rounded-[28px] border border-sky-100">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.6}
        maxZoom={1.6}
        proOptions={{ hideAttribution: true }}
      >
        <Background color="rgba(56, 189, 248, 0.15)" gap={22} />
        <MiniMap
          pannable
          zoomable
          nodeColor={() => "#38BDF8"}
          maskColor="rgba(224, 242, 254, 0.7)"
        />
        <Controls />
      </ReactFlow>
    </div>
  );
}

export default function FlowDiagram({ steps }) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="glass-panel rounded-[32px] p-6"
    >
      <div className="mb-4">
        <p className="section-title">Diagram Canvas</p>
        <h3 className="mt-2 font-sans text-2xl font-semibold text-slate-900">Interactive learning flow</h3>
      </div>

      <ReactFlowProvider>
        <FlowDiagramCanvas steps={steps} />
      </ReactFlowProvider>
    </motion.section>
  );
}
