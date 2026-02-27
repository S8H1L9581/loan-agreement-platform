import React from 'react';
import { motion } from 'framer-motion';
import { RadialBarChart, RadialBar, PolarAngleAxis, ResponsiveContainer } from 'recharts';
import type { RiskScore } from '../services/api';

interface Props {
  risk: RiskScore;
}

const CATEGORY_COLORS: Record<string, string> = {
  LOW: '#22c55e',
  MEDIUM: '#f59e0b',
  HIGH: '#ef4444',
  CRITICAL: '#dc2626',
};

const CATEGORY_BG: Record<string, string> = {
  LOW: 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800',
  MEDIUM: 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800',
  HIGH: 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800',
  CRITICAL: 'bg-red-100 dark:bg-red-900/30 border-red-300 dark:border-red-700',
};

export const RiskMeter: React.FC<Props> = ({ risk }) => {
  const color = CATEGORY_COLORS[risk.risk_category] || '#6b7280';
  const bg = CATEGORY_BG[risk.risk_category] || '';
  
  const gaugeData = [{ value: risk.total_score, fill: color }];
  
  const breakdown = [
    { label: 'EMI Deviation', score: risk.emi_deviation_score, max: 25 },
    { label: 'Hidden Fees', score: risk.hidden_fee_score, max: 20 },
    { label: 'RBI Violations', score: risk.rbi_violation_score, max: 25 },
    { label: 'Penal Stacking', score: risk.penal_stacking_score, max: 10 },
    { label: 'Transparency', score: risk.transparency_score, max: 10 },
    { label: 'Ambiguity', score: risk.ambiguity_score, max: 10 },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm"
    >
      <h3 className="text-base font-bold text-gray-900 dark:text-white mb-6">Risk Intelligence</h3>
      
      <div className="flex flex-col sm:flex-row items-center gap-8">
        {/* Gauge */}
        <div className="relative w-48 h-48 flex-shrink-0">
          <ResponsiveContainer width="100%" height="100%">
            <RadialBarChart
              cx="50%" cy="50%"
              innerRadius="65%" outerRadius="85%"
              data={gaugeData}
              startAngle={220} endAngle={-40}
            >
              <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
              <RadialBar
                background={{ fill: '#e5e7eb' }}
                dataKey="value"
                angleAxisId={0}
                cornerRadius={8}
              />
            </RadialBarChart>
          </ResponsiveContainer>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <motion.span
              initial={{ opacity: 0, scale: 0.5 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.3, type: 'spring' }}
              className="text-3xl font-black"
              style={{ color }}
            >
              {Math.round(risk.total_score)}
            </motion.span>
            <span className="text-xs text-gray-400">/ 100</span>
          </div>
        </div>

        {/* Details */}
        <div className="flex-1 w-full">
          <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full border text-sm font-bold mb-4 ${bg}`}
            style={{ color }}>
            {risk.risk_category} RISK
          </div>
          
          <div className="space-y-2">
            {breakdown.map(({ label, score, max }) => (
              <div key={label} className="flex items-center gap-3">
                <span className="text-xs text-gray-500 dark:text-gray-400 w-28 flex-shrink-0">{label}</span>
                <div className="flex-1 h-1.5 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${(score / max) * 100}%` }}
                    transition={{ duration: 0.8, delay: 0.3 }}
                    className="h-full rounded-full"
                    style={{ backgroundColor: color }}
                  />
                </div>
                <span className="text-xs font-mono text-gray-500 w-12 text-right">
                  {score.toFixed(1)}/{max}
                </span>
              </div>
            ))}
          </div>

          <div className="mt-4 p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-200 dark:border-blue-800">
            <p className="text-xs text-gray-500 dark:text-gray-400">Appeal Success Probability</p>
            <p className="text-lg font-black text-blue-600 dark:text-blue-400">
              {(risk.appeal_success_probability * 100).toFixed(0)}%
            </p>
          </div>
        </div>
      </div>
    </motion.div>
  );
};
