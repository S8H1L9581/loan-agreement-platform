import React from 'react';
import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend, ReferenceLine
} from 'recharts';
import type { EMIAnalysis } from '../services/api';

interface Props {
  emi: EMIAnalysis;
}

const fmt = (v: number) => `₹${(v / 1000).toFixed(1)}K`;

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-gray-900 text-white px-3 py-2 rounded-lg text-xs shadow-xl">
        <p className="font-semibold mb-1">{label}</p>
        {payload.map((p: any) => (
          <p key={p.name} style={{ color: p.fill }}>
            {p.name}: ₹{Number(p.value).toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export const EMIGraph: React.FC<Props> = ({ emi }) => {
  const data = [
    {
      name: 'Monthly EMI',
      Expected: emi.expected_emi,
      Stated: emi.stated_emi,
    },
    {
      name: 'Total Repayment',
      Expected: emi.total_expected_repayment,
      Stated: emi.total_stated_repayment,
    },
    {
      name: 'Hidden Fees',
      Expected: 0,
      Stated: emi.hidden_fee_impact,
    },
    {
      name: 'Penal Impact',
      Expected: 0,
      Stated: emi.penal_stacking_impact,
    },
  ];

  const deviationColor =
    emi.emi_deviation_percent > 5
      ? '#ef4444'
      : emi.emi_deviation_percent > 1.5
      ? '#f59e0b'
      : '#22c55e';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.1 }}
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm"
    >
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-base font-bold text-gray-900 dark:text-white">EMI Analysis</h3>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
            Deterministic EMI calculation vs stated values
          </p>
        </div>
        <div className="text-right">
          <div
            className="text-sm font-bold"
            style={{ color: deviationColor }}
          >
            {emi.emi_deviation_percent.toFixed(2)}% deviation
          </div>
          {emi.emi_flag && (
            <span className="text-xs text-red-500">⚠️ Exceeds 1.5% threshold</span>
          )}
        </div>
      </div>

      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} margin={{ top: 5, right: 10, left: 10, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.3} />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#9ca3af' }} />
          <YAxis tickFormatter={fmt} tick={{ fontSize: 10, fill: '#9ca3af' }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend
            wrapperStyle={{ fontSize: '12px' }}
            formatter={(value) => <span style={{ color: '#9ca3af' }}>{value}</span>}
          />
          <Bar dataKey="Expected" fill="#3b82f6" radius={[4, 4, 0, 0]} />
          <Bar dataKey="Stated" fill="#ef4444" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>

      {/* Overcharge Banner */}
      {emi.overcharge_estimate > 0 && (
        <motion.div
          initial={{ opacity: 0, x: -10 }}
          animate={{ opacity: 1, x: 0 }}
          className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl"
        >
          <p className="text-sm font-semibold text-red-700 dark:text-red-400">
            💸 Estimated Overcharge: ₹{emi.overcharge_estimate.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
          </p>
          <p className="text-xs text-red-500 mt-0.5">
            Includes EMI deviation + hidden processing fees
          </p>
        </motion.div>
      )}
    </motion.div>
  );
};
