import React, { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, Moon, Sun, AlertTriangle, CheckCircle, Clock } from 'lucide-react';
import { UploadSection } from '../components/UploadSection';
import { AnalysisStages } from '../components/AnalysisStages';
import { LoanSummaryCard } from '../components/LoanSummaryCard';
import { EMIGraph } from '../components/EMIGraph';
import { RiskMeter } from '../components/RiskMeter';
import { ViolationList } from '../components/ViolationList';
import { EscalationDownload } from '../components/EscalationDownload';
import { auditAPI, AuditResponse } from '../services/api';

interface Props {
  darkMode: boolean;
  toggleDark: () => void;
}

export const Dashboard: React.FC<Props> = ({ darkMode, toggleDark }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [currentStage, setCurrentStage] = useState(0);
  const [result, setResult] = useState<AuditResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const simulateStages = async (fn: () => Promise<AuditResponse>) => {
    setIsLoading(true);
    setResult(null);
    setError(null);
    setCurrentStage(1);

    const stageTimings = [800, 600, 1000, 700, 900];
    let stageIndex = 1;

    const advanceStages = setInterval(() => {
      stageIndex++;
      setCurrentStage(stageIndex);
      if (stageIndex >= 5) clearInterval(advanceStages);
    }, stageTimings[stageIndex - 1] || 800);

    try {
      const data = await fn();
      clearInterval(advanceStages);
      setCurrentStage(6);
      await new Promise((r) => setTimeout(r, 400));
      setResult(data);
    } catch (err: any) {
      clearInterval(advanceStages);
      const msg =
        err?.response?.data?.detail ||
        err?.message ||
        'Analysis failed. Please try again.';
      setError(msg);
    } finally {
      setIsLoading(false);
      setCurrentStage(0);
    }
  };

  const handleFileUpload = useCallback(
    (file: File) => simulateStages(() => auditAPI.uploadPDF(file)),
    []
  );

  const handleTextSubmit = useCallback(
    (text: string) => simulateStages(() => auditAPI.auditText(text)),
    []
  );

  const handleReset = () => {
    setResult(null);
    setError(null);
    setCurrentStage(0);
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950 transition-colors duration-300">
      {/* Navbar */}
      <nav className="sticky top-0 z-50 bg-white/80 dark:bg-gray-900/80 backdrop-blur-lg border-b border-gray-200 dark:border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="text-base font-black text-gray-900 dark:text-white tracking-tight">
                LoanGuard
              </span>
              <span className="text-xs text-brand-500 dark:text-brand-400 font-semibold ml-1">
                AI
              </span>
            </div>
            <span className="hidden sm:inline text-xs bg-brand-100 dark:bg-brand-900/30 text-brand-700 dark:text-brand-300 px-2 py-0.5 rounded-full font-medium">
              RBI Compliance Engine
            </span>
          </div>

          <div className="flex items-center gap-3">
            {result && (
              <button
                onClick={handleReset}
                className="text-xs text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 transition-all"
              >
                ↩ New Analysis
              </button>
            )}
            <button
              onClick={toggleDark}
              className="w-9 h-9 rounded-xl bg-gray-100 dark:bg-gray-800 flex items-center justify-center hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
            >
              {darkMode ? (
                <Sun className="w-4 h-4 text-yellow-400" />
              ) : (
                <Moon className="w-4 h-4 text-gray-600" />
              )}
            </button>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <AnimatePresence mode="wait">
          {!result && !isLoading && (
            <motion.div
              key="hero"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="text-center mb-12"
            >
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.1, type: 'spring' }}
                className="inline-flex items-center gap-2 bg-brand-50 dark:bg-brand-900/20 border border-brand-200 dark:border-brand-800 rounded-full px-4 py-1.5 text-sm font-medium text-brand-600 dark:text-brand-400 mb-6"
              >
                <span className="w-2 h-2 bg-brand-500 rounded-full animate-pulse" />
                Powered by Groq · llama3-70b-8192 · Free Tier
              </motion.div>

              <h1 className="text-4xl sm:text-5xl font-black text-gray-900 dark:text-white leading-tight mb-4">
                Indian Loan Agreement
                <br />
                <span className="bg-gradient-to-r from-brand-500 to-purple-500 bg-clip-text text-transparent">
                  Intelligence Platform
                </span>
              </h1>
              <p className="text-lg text-gray-500 dark:text-gray-400 max-w-2xl mx-auto mb-8">
                Upload any Indian bank, NBFC or credit card agreement. Get RBI compliance
                analysis, hidden charge detection, EMI verification, and ready-to-send
                escalation letters.
              </p>

              {/* Feature Pills */}
              <div className="flex flex-wrap justify-center gap-2 mb-12">
                {[
                  '⚡ Deterministic EMI Engine',
                  '🔍 Hidden Charge Detection',
                  '📋 RBI RAG Compliance',
                  '📊 Risk Intelligence Score',
                  '✉️ Multi-Level Escalation',
                  '🛡️ Behavioral Analysis',
                ].map((f) => (
                  <span
                    key={f}
                    className="text-xs bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-300 px-3 py-1.5 rounded-full shadow-sm"
                  >
                    {f}
                  </span>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Upload or Loading */}
        {!result && (
          <div className="space-y-4">
            <UploadSection
              onFileUpload={handleFileUpload}
              onTextSubmit={handleTextSubmit}
              isLoading={isLoading}
            />
            <AnimatePresence>
              {isLoading && (
                <AnalysisStages currentStage={currentStage} isVisible={isLoading} />
              )}
            </AnimatePresence>
          </div>
        )}

        {/* Error State */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="max-w-2xl mx-auto mt-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-2xl flex items-start gap-3"
            >
              <AlertTriangle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm font-semibold text-red-700 dark:text-red-400">
                  Analysis Failed
                </p>
                <p className="text-xs text-red-600 dark:text-red-500 mt-0.5">{error}</p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Results */}
        <AnimatePresence>
          {result && (
            <motion.div
              key="results"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.4 }}
              className="space-y-6"
            >
              {/* Summary Banner */}
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`rounded-2xl p-4 border flex items-start gap-3 ${
                  result.risk_score.risk_category === 'LOW'
                    ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800'
                    : result.risk_score.risk_category === 'CRITICAL'
                    ? 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800'
                    : 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800'
                }`}
              >
                {result.risk_score.risk_category === 'LOW' ? (
                  <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0 mt-0.5" />
                ) : (
                  <AlertTriangle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
                )}
                <div className="flex-1">
                  <p className="text-sm font-semibold text-gray-800 dark:text-gray-100">
                    {result.compliance_summary}
                  </p>
                  <div className="flex flex-wrap gap-3 mt-2">
                    <span className="text-xs text-gray-500 dark:text-gray-400 flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      Analyzed in {result.processing_time_ms.toFixed(0)}ms
                    </span>
                    <span className="text-xs text-gray-500 dark:text-gray-400">
                      System confidence: {(result.confidence_overall * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
              </motion.div>

              {/* Behavioral Alert */}
              {(result.behavioral_alert.threat_language_detected ||
                result.behavioral_alert.aggressive_tone_detected ||
                result.behavioral_alert.consent_misuse_detected ||
                result.behavioral_alert.data_abuse_clause_detected) && (
                <motion.div
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="bg-purple-50 dark:bg-purple-900/20 border border-purple-200 dark:border-purple-800 rounded-2xl p-4"
                >
                  <p className="text-sm font-bold text-purple-700 dark:text-purple-400 mb-1">
                    🧠 Behavioral Protection Alert
                  </p>
                  <p className="text-xs text-purple-600 dark:text-purple-400">
                    {result.behavioral_alert.consumer_risk_alert}
                  </p>
                </motion.div>
              )}

              {/* Main Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <LoanSummaryCard
                  extraction={result.extraction}
                  emi={result.emi_analysis}
                />
                <RiskMeter risk={result.risk_score} />
              </div>

              <EMIGraph emi={result.emi_analysis} />

              <ViolationList violations={result.violations} />

              <EscalationDownload
                escalations={result.escalations}
                extraction={result.extraction}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 dark:border-gray-800 mt-16 py-6">
        <div className="max-w-7xl mx-auto px-4 text-center text-xs text-gray-400 dark:text-gray-600">
          LoanGuard AI · Built for Indian consumers · Powered by Groq Free Tier ·
          Not a substitute for professional legal advice
        </div>
      </footer>
    </div>
  );
};
