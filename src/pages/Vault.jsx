import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";

import VaultCard from "../components/VaultCard";
import { fetchWorkspaces } from "../services/api";

export default function Vault() {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let isMounted = true;

    fetchWorkspaces()
      .then((results) => {
        if (isMounted) {
          setItems(results);
        }
      })
      .catch((requestError) => {
        if (isMounted) {
          setError(
            requestError.response?.data?.detail ||
              requestError.message ||
              "Could not load saved workspaces."
          );
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <div className="space-y-8">
      <motion.section
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="glass-panel rounded-[32px] p-7 sm:p-8"
      >
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <div className="space-y-3">
            <p className="section-title">Knowledge Vault</p>
            <h1 className="font-sans text-4xl font-bold text-slate-900 sm:text-5xl">
              Approved learning workspaces
            </h1>
            <p className="max-w-2xl text-base leading-8 text-slate-600">
              Each accepted item stores embeddings, metadata, and a reusable workspace ID for
              grounded answers later.
            </p>
          </div>
          <button
            type="button"
            onClick={() => navigate("/")}
            className="rounded-2xl border border-sky-200 bg-sky-50 px-5 py-3 font-sans font-semibold text-slate-900 transition hover:bg-sky-100"
          >
            New Workspace
          </button>
        </div>
      </motion.section>

      {error ? (
        <div className="rounded-[24px] border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-700">
          {error}
        </div>
      ) : null}

      {!items.length && !error ? (
        <div className="glass-panel rounded-[28px] p-8 text-center">
          <h2 className="font-sans text-2xl font-semibold text-slate-900">No saved items yet</h2>
          <p className="mt-3 text-slate-600">
            Accept a workspace from the preview page and it will appear here.
          </p>
        </div>
      ) : (
        <section className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {items.map((item) => (
            <VaultCard
              key={item.workspace_id}
              item={item}
              onOpen={() => navigate(`/workspace/${item.workspace_id}`)}
            />
          ))}
        </section>
      )}
    </div>
  );
}
