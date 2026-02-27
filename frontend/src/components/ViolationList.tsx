import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, ChevronUp, AlertTriangle, AlertCircle, Info, ShieldAlert } from 'lucide-react';
import type { Violation } from '../services/api';

interface Props {
  violations: Violation[];
}

const SEVERITY_CONFIG = {
  CRITICAL: {
    icon: ShieldAlert,
    bg: 'bg-red-50 dark:bg-red-900/20',
    border: 'border-red-200 dark:border-red-800',
    badge: 'bg-red-600 text-white',
    text: 'text-red-700 dark:text-red-400',
  },
  HIGH: {
    icon: AlertTriangle,
    bg: 'bg-orange-50 dark:bg-orange-900/20',
    border: 'border-orange-200 dark:border-orange-800',
    badge: 'bg-orange-500 text-white',
    text: 'text-orange-700 dark:text-orange-400',
  },
  MEDIUM: {
    icon: AlertCircle,
    bg: 'bg-yellow-50 dark:bg-yellow-900/20',
    border: 'border-yellow-200 dark:border-yellow-800',
    badge: 'bg-yellow-500 text-white',
    text: 'text-yellow-700 dark:text-yellow-400',
  },
  LOW: {
    icon: Info,
    bg: 'bg-blue-50 dark:bg-blue-900/20',
    border: 'border-blue-200 dark:border-blue-800',
    badge: 'bg-blue-500 text-white',
    text: 'text-blue-700 dark:text-blue-400',
  },
};

export const ViolationList: React.FC<Props> = ({ violations }) => {
  const [expanded, setExpanded] = useState<number | null>(0);

  const sorted = [...violations].sort((a, b) => {
    const order = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 };
    return (order[a.severity] ?? 4) - (order[b.severity] ?? 4);
  });

  if (violations.length === 0) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-2xl p-8 text-center"
      >
        <div className="text-4xl mb-3">✅</div>
        <p className="text-green-700 dark:text-green-400 font-semibold">No RBI violations detected</p>
        <p className="text-sm text-green-600 dark:text-green-500 mt-1">This agreement appears compliant</p>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.15 }}
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm"
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-base font-bold text-gray-900 dark:text-white">
          RBI Violations ({violations.length})
        </h3>
        <div className="flex gap-2">
          {(['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'] as const).map((sev) => {
            const count = violations.filter((v) => v.severity === sev).length;
            if (count === 0) return null;
            return (
              <span
                key={sev}
                className={`text-xs px-2 py-0.5 rounded-full font-bold ${SEVERITY_CONFIG[sev].badge}`}
              >
                {count} {sev}
              </span>
            );
          })}
        </div>
      </div>

      <div className="space-y-3">
        {sorted.map((violation, i) => {
          const cfg = SEVERITY_CONFIG[violation.severity] || SEVERITY_CONFIG.LOW;
          const Icon = cfg.icon;
          const isOpen = expanded === i;

          return (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
              className={`rounded-xl border ${cfg.bg} ${cfg.border} overflow-hidden`}
            >
              <button
                className="w-full flex items-center gap-3 p-4 text-left"
                onClick={() => setExpanded(isOpen ? null : i)}
              >
                                <Icon className={`w-4 h-4 flex-shrink-0 ${cfg.text}`} />
                <div className="flex-1 min-w-0">
                  <p className={`text-sm font-semibold ${cfg.text}`}>
                    {violation.issue_type}
                  </p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 truncate">
                    {violation.rule_triggered}
                  </p>
                </div>
                <div className="flex items-center gap-3 flex-shrink-0">
                  {violation.financial_impact > 0 && (
                    <span className="text-xs font-mono font-bold text-red-500">
                      ₹{violation.financial_impact.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
                    </span>
                  )}
                  <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${cfg.badge}`}>
                    {violation.severity}
                  </span>
                  {isOpen ? (
                    <ChevronUp className="w-4 h-4 text-gray-400" />
                  ) : (
                    <ChevronDown className="w-4 h-4 text-gray-400" />
                  )}
                </div>
              </button>

              <AnimatePresence>
                {isOpen && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <div className="px-4 pb-4 grid grid-cols-1 sm:grid-cols-2 gap-3 border-t border-gray-100 dark:border-gray-700 pt-3">
                      <div>
                        <p className="text-xs text-gray-400 mb-0.5">Rule Triggered</p>
                        <p className="text-xs font-medium text-gray-700 dark:text-gray-300">
                          {violation.rule_triggered || '—'}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-400 mb-0.5">Clause Reference</p>
                        <p className="text-xs font-medium text-gray-700 dark:text-gray-300">
                          {violation.clause_reference || '—'}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-400 mb-0.5">Financial Impact</p>
                        <p className="text-xs font-bold text-red-500">
                          ₹{violation.financial_impact.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-400 mb-0.5">Detection Confidence</p>
                        <div className="flex items-center gap-2">
                          <div className="flex-1 h-1.5 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-brand-500 rounded-full"
                              style={{ width: `${violation.confidence_score * 100}%` }}
                            />
                          </div>
                          <span className="text-xs font-mono text-gray-500">
                            {(violation.confidence_score * 100).toFixed(0)}%
                          </span>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          );
        })}
      </div>
    </motion.div>
  );
};

