import React from 'react';
import { motion } from 'framer-motion';
import { Check, Loader2 } from 'lucide-react';

const STAGES = [
  { id: 1, label: 'Extracting', desc: 'Parsing document structure' },
  { id: 2, label: 'Recalculating', desc: 'Running EMI engine' },
  { id: 3, label: 'Validating', desc: 'RBI compliance check' },
  { id: 4, label: 'Detecting', desc: 'Hidden charge analysis' },
  { id: 5, label: 'Generating', desc: 'Creating escalation letters' },
];

interface Props {
  currentStage: number;
  isVisible: boolean;
}

export const AnalysisStages: React.FC<Props> = ({ currentStage, isVisible }) => {
  if (!isVisible) return null;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      className="w-full max-w-3xl mx-auto mt-8"
    >
      <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-lg">
        <h3 className="text-sm font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider mb-6">
          Analysis Pipeline
        </h3>
        <div className="flex items-center gap-2">
          {STAGES.map((stage, index) => {
            const isDone = stage.id < currentStage;
            const isActive = stage.id === currentStage;
            const isPending = stage.id > currentStage;

            return (
              <React.Fragment key={stage.id}>
                <div className="flex flex-col items-center gap-2 flex-1">
                  <motion.div
                    animate={isActive ? { scale: [1, 1.1, 1] } : {}}
                    transition={{ repeat: Infinity, duration: 1.5 }}
                    className={`w-10 h-10 rounded-full flex items-center justify-center border-2 transition-all duration-500 ${
                      isDone
                        ? 'bg-green-500 border-green-500'
                        : isActive
                        ? 'bg-brand-600 border-brand-600'
                        : 'bg-gray-100 dark:bg-gray-700 border-gray-200 dark:border-gray-600'
                    }`}
                  >
                    {isDone ? (
                      <Check className="w-5 h-5 text-white" />
                    ) : isActive ? (
                      <Loader2 className="w-5 h-5 text-white animate-spin" />
                    ) : (
                      <span className="text-xs font-bold text-gray-400">{stage.id}</span>
                    )}
                  </motion.div>
                  <div className="text-center">
                    <p className={`text-xs font-semibold ${
                      isDone ? 'text-green-500' : isActive ? 'text-brand-600 dark:text-brand-400' : 'text-gray-400'
                    }`}>
                      {stage.label}
                    </p>
                    {isActive && (
                      <motion.p
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="text-xs text-gray-400 mt-0.5"
                      >
                        {stage.desc}
                      </motion.p>
                    )}
                  </div>
                </div>
                {index < STAGES.length - 1 && (
                  <div className={`flex-1 h-0.5 transition-all duration-700 ${
                    isDone ? 'bg-green-400' : 'bg-gray-200 dark:bg-gray-600'
                  }`} />
                )}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </motion.div>
  );
};
