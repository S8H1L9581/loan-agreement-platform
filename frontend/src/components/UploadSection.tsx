import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, FileText, AlertCircle, Loader2 } from 'lucide-react';

interface Props {
  onFileUpload: (file: File) => void;
  onTextSubmit: (text: string) => void;
  isLoading: boolean;
}

export const UploadSection: React.FC<Props> = ({ onFileUpload, onTextSubmit, isLoading }) => {
  const [mode, setMode] = useState<'pdf' | 'text'>('pdf');
  const [rawText, setRawText] = useState('');
  const [dragActive, setDragActive] = useState(false);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0 && !isLoading) {
        onFileUpload(acceptedFiles[0]);
      }
    },
    [onFileUpload, isLoading]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    disabled: isLoading,
    onDragEnter: () => setDragActive(true),
    onDragLeave: () => setDragActive(false),
  });

  return (
    <div className="w-full max-w-3xl mx-auto">
      {/* Mode Toggle */}
      <div className="flex bg-gray-100 dark:bg-gray-800 rounded-xl p-1 mb-6">
        {(['pdf', 'text'] as const).map((m) => (
          <button
            key={m}
            onClick={() => setMode(m)}
            className={`flex-1 py-2.5 px-4 rounded-lg text-sm font-semibold transition-all duration-200 ${
              mode === m
                ? 'bg-white dark:bg-gray-700 text-brand-600 dark:text-brand-400 shadow-sm'
                : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200'
            }`}
          >
            {m === 'pdf' ? '📄 Upload PDF' : '📝 Paste Text'}
          </button>
        ))}
      </div>

      <AnimatePresence mode="wait">
        {mode === 'pdf' ? (
          <motion.div
            key="pdf"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            <div
              {...getRootProps()}
              className={`relative border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-all duration-300 ${
                isDragActive || dragActive
                  ? 'border-brand-500 bg-brand-50 dark:bg-brand-900/20 scale-[1.02]'
                  : 'border-gray-300 dark:border-gray-600 hover:border-brand-400 dark:hover:border-brand-500 bg-white dark:bg-gray-800/50'
              } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
            >
              <input {...getInputProps()} />
              <motion.div
                animate={{ scale: isDragActive ? 1.1 : 1 }}
                transition={{ type: 'spring', stiffness: 300 }}
                className="flex flex-col items-center gap-4"
              >
                {isLoading ? (
                  <Loader2 className="w-12 h-12 text-brand-500 animate-spin" />
                ) : (
                  <div className="w-16 h-16 rounded-full bg-brand-100 dark:bg-brand-900/30 flex items-center justify-center">
                    <Upload className="w-8 h-8 text-brand-600 dark:text-brand-400" />
                  </div>
                )}
                <div>
                  <p className="text-lg font-semibold text-gray-800 dark:text-gray-100">
                    {isLoading
                      ? 'Analyzing document...'
                      : isDragActive
                      ? 'Drop your PDF here'
                      : 'Drop your loan agreement PDF'}
                  </p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                    or click to browse • PDF only • Max 10MB
                  </p>
                </div>
                {!isLoading && (
                  <div className="flex gap-3 mt-2">
                    {['Personal Loan', 'Home Loan', 'NBFC Agreement', 'Credit Card'].map((label) => (
                      <span
                        key={label}
                        className="text-xs bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 px-3 py-1 rounded-full"
                      >
                        {label}
                      </span>
                    ))}
                  </div>
                )}
              </motion.div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="text"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
            className="space-y-4"
          >
            <textarea
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="Paste your loan agreement text here... (minimum 50 characters)"
              className="w-full h-48 p-4 rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-800 dark:text-gray-200 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-brand-500 transition-all"
              disabled={isLoading}
            />
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">
                {rawText.length} characters
                {rawText.length < 50 && rawText.length > 0 && (
                  <span className="text-red-400 ml-2">
                    <AlertCircle className="inline w-3 h-3 mr-1" />
                    Need at least 50 characters
                  </span>
                )}
              </span>
              <button
                onClick={() => onTextSubmit(rawText)}
                disabled={rawText.length < 50 || isLoading}
                className="px-6 py-2.5 bg-brand-600 hover:bg-brand-700 disabled:bg-gray-300 dark:disabled:bg-gray-700 text-white rounded-xl text-sm font-semibold transition-all duration-200 flex items-center gap-2"
              >
                {isLoading ? (
                  <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing...</>
                ) : (
                  <><FileText className="w-4 h-4" /> Analyze Text</>
                )}
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
