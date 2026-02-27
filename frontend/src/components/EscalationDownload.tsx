import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Download, ChevronDown, ChevronUp, Mail, Building, Scale, Loader2, CheckCircle } from 'lucide-react';
import type { EscalationLevel, LoanExtraction } from '../services/api';
import { auditAPI } from '../services/api';

interface Props {
  escalations: EscalationLevel[];
  extraction: LoanExtraction;
}

const LEVEL_CONFIG = [
  { icon: Mail, label: 'Bank Email', color: 'text-green-500', bg: 'bg-green-50 dark:bg-green-900/20', border: 'border-green-200 dark:border-green-800' },
  { icon: Building, label: 'Nodal Officer', color: 'text-orange-500', bg: 'bg-orange-50 dark:bg-orange-900/20', border: 'border-orange-200 dark:border-orange-800' },
  { icon: Scale, label: 'RBI Ombudsman', color: 'text-red-500', bg: 'bg-red-50 dark:bg-red-900/20', border: 'border-red-200 dark:border-red-800' },
];

export const EscalationDownload: React.FC<Props> = ({ escalations, extraction }) => {
  const [expanded, setExpanded] = useState<number | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [downloaded, setDownloaded] = useState(false);

  const handleDownload = async () => {
    setDownloading(true);
    try {
      const blob = await auditAPI.downloadPDF(escalations, extraction);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'escalation_letters.pdf';
      a.click();
      URL.revokeObjectURL(url);
      setDownloaded(true);
      setTimeout(() => setDownloaded(false), 3000);
    } catch (err) {
      console.error('Download failed:', err);
    } finally {
      setDownloading(false);
    }
  };

  if (escalations.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.25 }}
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-base font-bold text-gray-900 dark:text-white">
            Escalation Letters
          </h3>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
            {escalations.length}-level escalation path generated
          </p>
        </div>
        <button
          onClick={handleDownload}
          disabled={downloading}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold transition-all duration-200 ${
            downloaded
              ? 'bg-green-500 text-white'
              : 'bg-brand-600 hover:bg-brand-700 text-white'
          } disabled:opacity-60`}
        >
          {downloading ? (
            <><Loader2 className="w-4 h-4 animate-spin" /> Generating PDF...</>
          ) : downloaded ? (
            <><CheckCircle className="w-4 h-4" /> Downloaded!</>
          ) : (
            <><Download className="w-4 h-4" /> Download PDF</>
          )}
        </button>
      </div>

      {/* Timeline */}
      <div className="space-y-3">
        {escalations.map((esc, i) => {
          const cfg = LEVEL_CONFIG[i] || LEVEL_CONFIG[0];
          const Icon = cfg.icon;
          const isOpen = expanded === i;

          return (
            <div key={i} className={`rounded-xl border ${cfg.bg} ${cfg.border} overflow-hidden`}>
              <button
                className="w-full flex items-center gap-3 p-4 text-left"
                onClick={() => setExpanded(isOpen ? null : i)}
              >
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${cfg.bg} border ${cfg.border}`}>
                  <Icon className={`w-4 h-4 ${cfg.color}`} />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold text-gray-800 dark:text-gray-100">
                    Level {esc.level}: {esc.title}
                  </p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 truncate">
                    To: {esc.recipient}
                  </p>
                </div>
                {isOpen ? (
                  <ChevronUp className="w-4 h-4 text-gray-400 flex-shrink-0" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-gray-400 flex-shrink-0" />
                )}
              </button>

              <AnimatePresence>
                {isOpen && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.25 }}
                    className="overflow-hidden"
                  >
                    <div className="px-4 pb-4 border-t border-gray-100 dark:border-gray-700 pt-3 space-y-3">
                      <div>
                        <p className="text-xs text-gray-400 mb-1">Subject</p>
                        <p className="text-xs font-semibold text-gray-700 dark:text-gray-300">
                          {esc.subject}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-400 mb-1">Letter Body</p>
                        <div className="bg-white dark:bg-gray-900 rounded-lg p-3 max-h-48 overflow-y-auto border border-gray-100 dark:border-gray-700">
                          <p className="text-xs text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed font-mono">
                            {esc.body}
                          </p>
                        </div>
                      </div>
                      {esc.rbi_references.length > 0 && (
                        <div>
                          <p className="text-xs text-gray-400 mb-1">RBI References Cited</p>
                          <div className="flex flex-wrap gap-1">
                            {esc.rbi_references.map((ref, j) => (
                              <span
                                key={j}
                                className="text-xs bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 px-2 py-0.5 rounded-full font-mono"
                              >
                                {ref}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}
      </div>

      {/* CMS Portal Reference */}
      <div className="mt-4 p-3 bg-gray-50 dark:bg-gray-700/30 rounded-xl border border-gray-100 dark:border-gray-700">
        <p className="text-xs text-gray-500 dark:text-gray-400">
          📌 File RBI Ombudsman complaint online at:{' '}
          <a
            href="https://cms.rbi.org.in"
            target="_blank"
            rel="noopener noreferrer"
            className="text-brand-500 hover:text-brand-600 font-semibold"
          >
            https://cms.rbi.org.in
          </a>
        </p>
      </div>
    </motion.div>
  );
};
