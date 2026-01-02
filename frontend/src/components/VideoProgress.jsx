import React from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FaVideo, FaBrain, FaPlay, FaChartLine, FaCheckCircle, FaExclamationTriangle, FaClock } from "react-icons/fa";

export default function VideoProgress({ progress }) {
  const { status, processing, progress: progressValue, currentRound, totalRounds, currentFrame, totalFrames } = progress || {};

  const getStatusMessage = () => {
    switch (status) {
      case 'uploading':
        return "Uploading video file...";
      case 'video_loaded':
        return "Video loaded successfully";
      case 'processing':
        return "Analyzing gameplay frames...";
      case 'recording_started':
        return `Round ${currentRound} detected - Recording frames`;
      case 'analyzing':
        return `Analyzing round ${currentRound} with AI...`;
      case 'feedback_ready':
        return "Analysis complete - Feedback ready!";
      case 'video_complete':
        return `✅ Complete! Analyzed ${totalRounds} rounds`;
      case 'error':
        return "❌ Processing error occurred";
      default:
        return "Processing video...";
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'uploading':
        return FaVideo;
      case 'video_loaded':
        return FaCheckCircle;
      case 'processing':
        return FaPlay;
      case 'recording_started':
        return FaPlay;
      case 'analyzing':
        return FaBrain;
      case 'feedback_ready':
        return FaCheckCircle;
      case 'video_complete':
        return FaChartLine;
      case 'error':
        return FaExclamationTriangle;
      default:
        return FaClock;
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'uploading':
        return "blue";
      case 'video_loaded':
        return "green";
      case 'processing':
        return "yellow";
      case 'recording_started':
        return "red";
      case 'analyzing':
        return "purple";
      case 'feedback_ready':
        return "green";
      case 'video_complete':
        return "green";
      case 'error':
        return "red";
      default:
        return "gray";
    }
  };

  if (!processing) {
    return null;
  }

  const Icon = getStatusIcon();
  const color = getStatusColor();

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-black/30 backdrop-blur-sm rounded-2xl border border-white/10 p-6"
    >
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center space-x-4">
          <motion.div
            className={`w-12 h-12 rounded-full bg-gradient-to-r from-${color}-500 to-${color}-600 flex items-center justify-center`}
            animate={{ rotate: processing ? 360 : 0 }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          >
            <Icon className="text-white text-xl" />
          </motion.div>
          
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-white">Video Processing</h3>
            <p className="text-gray-400">{getStatusMessage()}</p>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-400">Progress</span>
            <span className="text-red-400 font-medium">{Math.round(progressValue || 0)}%</span>
          </div>
          
          <div className="w-full bg-gray-700 rounded-full h-3 overflow-hidden">
            <motion.div
              className={`h-full bg-gradient-to-r from-${color}-500 to-${color}-600`}
              initial={{ width: 0 }}
              animate={{ width: `${progressValue || 0}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
        </div>

        {/* Detailed Stats */}
        <div className="grid grid-cols-2 gap-4">
          {(currentRound !== undefined && totalRounds !== undefined) && (
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="bg-white/5 rounded-lg p-3 border border-white/10"
            >
              <div className="text-2xl font-bold text-red-400">
                {currentRound} / {totalRounds}
              </div>
              <div className="text-sm text-gray-400">Rounds Processed</div>
            </motion.div>
          )}
          
          {(currentFrame !== undefined && totalFrames !== undefined) && (
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="bg-white/5 rounded-lg p-3 border border-white/10"
            >
              <div className="text-2xl font-bold text-orange-400">
                {currentFrame?.toLocaleString() || 0}
              </div>
              <div className="text-sm text-gray-400">Frames Analyzed</div>
            </motion.div>
          )}
        </div>

        {/* Processing Steps */}
        <div className="space-y-2">
          <div className="text-sm font-medium text-gray-400 uppercase tracking-wider">Processing Steps</div>
          <div className="space-y-2">
            {[
              { key: 'uploading', label: 'Upload Video', completed: ['video_loaded', 'processing', 'recording_started', 'analyzing', 'feedback_ready', 'video_complete'].includes(status) },
              { key: 'video_loaded', label: 'Load Video', completed: ['processing', 'recording_started', 'analyzing', 'feedback_ready', 'video_complete'].includes(status) },
              { key: 'processing', label: 'Detect Buy Phases', completed: ['recording_started', 'analyzing', 'feedback_ready', 'video_complete'].includes(status) },
              { key: 'recording_started', label: 'Record Rounds', completed: ['analyzing', 'feedback_ready', 'video_complete'].includes(status) },
              { key: 'analyzing', label: 'AI Analysis', completed: ['feedback_ready', 'video_complete'].includes(status) },
              { key: 'feedback_ready', label: 'Generate Feedback', completed: ['video_complete'].includes(status) },
            ].map((step, idx) => (
              <motion.div
                key={step.key}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.1 }}
                className="flex items-center space-x-3"
              >
                <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
                  step.completed 
                    ? 'bg-green-500' 
                    : status === step.key 
                    ? 'bg-red-500 animate-pulse' 
                    : 'bg-gray-600'
                }`}>
                  {step.completed ? (
                    <FaCheckCircle className="text-white text-xs" />
                  ) : (
                    <div className="w-2 h-2 bg-white rounded-full" />
                  )}
                </div>
                <span className={`text-sm ${
                  step.completed ? 'text-green-400' : status === step.key ? 'text-white' : 'text-gray-500'
                }`}>
                  {step.label}
                </span>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Status Animation */}
        <AnimatePresence>
          {status === 'analyzing' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex items-center justify-center space-x-2 text-purple-400"
            >
              <FaBrain className="animate-pulse" />
              <span className="text-sm">AI is analyzing your gameplay...</span>
            </motion.div>
          )}
          
          {status === 'processing' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex items-center justify-center space-x-2 text-yellow-400"
            >
              <div className="flex space-x-1">
                {[...Array(3)].map((_, i) => (
                  <motion.div
                    key={i}
                    className="w-2 h-2 bg-yellow-400 rounded-full"
                    animate={{ scale: [1, 1.5, 1] }}
                    transition={{ duration: 0.6, repeat: Infinity, delay: i * 0.2 }}
                  />
                ))}
              </div>
              <span className="text-sm">Detecting BUY PHASE moments...</span>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}
