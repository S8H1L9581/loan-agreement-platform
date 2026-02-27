import React from 'react';
import { motion } from 'framer-motion';
import { Building2, User, Calendar, TrendingUp, CreditCard, Clock } from 'lucide-react';
import type { LoanExtraction, EMIAnalysis } from '../services/api';

interface Props {
  extraction: LoanExtraction;
  emi: EMIAnalysis;
}

const fmt = (n: number) => `₹${n.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
const fmtRate = (n: number) => `${n.toFixed(2)}%`;

export const LoanSummaryCard: React.FC<Props> = ({ extraction, emi }) => {
  const fields = [
    { icon: CreditCard, label: 'Principal', value: fmt(extraction.principal), highlight: true },
    { icon: TrendingUp, label: 'Interest Rate', value: fmtRate(extraction.interest_rate) },
    { icon: TrendingUp, label: 'Effective APR', value: fmtRate(emi.effective_interest_rate), highlight: emi.apr_mismatch },
    { icon: Clock, label: 'Tenure', value: `${extraction.tenure_months} months` },
    { icon: CreditCard, label: 'Expected EMI', value: fmt(emi.expected_emi) },
    { icon: CreditCard, label: 'Stated EMI', value: fmt(emi.stated_emi), highlight: emi.emi_flag },
    { icon: CreditCard, label: 'Processing Fee', value: fmt(extraction.processing_fee) },
    { icon: CreditCard, label: 'Overcharge Est.', value: fmt(emi.overcharge_estimate), highlight: emi.overcharge_estimate > 0 },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm"
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Building2 className="w-4 h-4 text-brand-500" />
            <span className="text-sm font-medium text-gray-500 dark:text-gray-400">
              {extraction.lender_name || 'Unknown Lender'}
            </span>
          </div>
          <h3 className="text-lg font-bold text-gray-900 dark:text-white capitalize">
            {extraction.loan_type.replace('_', ' ')} Agreement
          </h3>
        </div>
        <div className="text-right text-sm text-gray-400">
          <div className="flex items-center gap-1 justify-end">
            <User className="w-3 h-3" />
            <span>{extraction.borrower_name || 'N/A'}</span>
          </div>
          <div className="flex items-center gap-1 justify-end mt-1">
            <Calendar className="w-3 h-3" />
            <span>{extraction.agreement_date || 'N/A'}</span>
          </div>
        </div>
      </div>

      {/* Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {fields.map(({ icon: Icon, label, value, highlight }) => (
          <div
            key={label}
            className={`rounded-xl p-3 ${
              highlight
                ? 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800'
                : 'bg-gray-50 dark:bg-gray-700/50'
            }`}
          >
            <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">{label}</p>
            <p className={`text-sm font-bold ${highlight ? 'text-red-600 dark:text-red-400' : 'text-gray-900 dark:text-white'}`}>
              {value}
            </p>
          </div>
        ))}
      </div>

      {/* Flags */}
      <div className="flex flex-wrap gap-2 mt-4">
        {extraction.floating_rate && (
          <span className="text-xs bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400 px-2 py-1 rounded-full">
            ⚠️ Floating Rate
          </span>
        )}
        {extraction.bank_discretion_clause && (
          <span className="text-xs bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400 px-2 py-1 rounded-full">
            🚨 Bank Discretion Clause
          </span>
        )}
        {extraction.auto_debit_consent && (
          <span className="text-xs bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-400 px-2 py-1 rounded-full">
            📱 Auto-Debit Mandate
          </span>
        )}
        {extraction.recovery_agent_clause && (
          <span className="text-xs bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-400 px-2 py-1 rounded-full">
            👤 Recovery Agent Auth
          </span>
        )}
      </div>
    </motion.div>
  );
};
