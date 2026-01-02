import React from "react";
import { motion } from "framer-motion";

const steps = [
  { key: "waiting", label: "Waiting" },
  { key: "buy_phase_detected", label: "Buy Phase" },
  { key: "recording_started", label: "Recording" },
  { key: "analyzing", label: "Analyzing" },
  { key: "feedback_ready", label: "Feedback Ready" }
];

export default function Timeline({ history = [] }) {
  const currentStatus = history[0]?.status || "waiting";
  
  const getStepStatus = (stepKey) => {
    const stepIndex = steps.findIndex(s => s.key === stepKey);
    const currentIndex = steps.findIndex(s => s.key === currentStatus);
    
    if (stepIndex < currentIndex) return "completed";
    if (stepIndex === currentIndex) return "active";
    return "pending";
  };

  const currentStepIndex = steps.findIndex(s => s.key === currentStatus);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-black/30 backdrop-blur-sm rounded-2xl border border-white/10 p-6"
    >
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-xl font-bold text-white">Round Timeline</h3>
        <div className="text-sm text-gray-400">
          {history.length} events
        </div>
      </div>

      {/* Vertical Timeline with Straight Line */}
      <div className="relative flex justify-center">
        <div className="relative">
          {/* Vertical Line Track */}
          <div className="absolute left-1/2 transform -translate-x-1/2 top-0 bottom-0 w-0.5 bg-gray-700">
            {/* Progress Line */}
            <motion.div
              className="absolute top-0 left-1/2 transform -translate-x-1/2 w-0.5 bg-gradient-to-b from-red-500 to-orange-500"
              initial={{ height: "0%" }}
              animate={{ 
                height: `${((currentStepIndex + 1) / steps.length) * 100}%` 
              }}
              transition={{ duration: 0.8, ease: "easeOut" }}
            />
          </div>

          {/* Steps in Straight Line */}
          <div className="relative space-y-12">
            {steps.map((step, idx) => {
              const status = getStepStatus(step.key);
              
              return (
                <div key={step.key} className="flex items-center justify-center">
                  {/* Step Label on the right */}
                  <div className="absolute left-8 text-left">
                    <p className={`text-sm font-medium ${
                      status === "completed" || status === "active" ? "text-white" : "text-gray-500"
                    }`}>
                      {step.label}
                    </p>
                  </div>
                  
                  {/* Step Dot on the line */}
                  <div className="w-3 h-3 rounded-full border-2 transition-all duration-300 bg-gray-800 border-gray-600" />
                </div>
              );
            })}
          </div>

          {/* Moving Red Glowing Dot */}
          <motion.div
            className="absolute left-1/2 transform -translate-x-1/2 w-4 h-4 bg-red-500 rounded-full"
            initial={{ top: 0 }}
            animate={{ 
              top: `${currentStepIndex * 48}px` // 48px spacing between steps
            }}
            transition={{ duration: 0.5, ease: "easeInOut" }}
            style={{
              boxShadow: '0 0 20px rgba(239, 68, 68, 0.8), 0 0 40px rgba(239, 68, 68, 0.4), 0 0 60px rgba(239, 68, 68, 0.2)'
            }}
          >
            {/* Intense Glow Effect */}
            <div className="absolute inset-0 bg-red-500 rounded-full animate-ping opacity-75" />
            <div className="absolute inset-0 bg-red-400 rounded-full animate-pulse" />
          </motion.div>
        </div>
      </div>

      {/* Recent Events */}
      {history.length > 0 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="mt-8 space-y-3"
        >
          <h4 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Recent Events</h4>
          <div className="space-y-2 max-h-32 overflow-y-auto">
            {history.slice(0, 5).map((event, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.6 + idx * 0.1 }}
                className="flex items-center justify-between p-2 bg-white/5 rounded-lg border border-white/10"
              >
                <div className="flex items-center space-x-3">
                  <div className={`w-2 h-2 rounded-full ${
                    event.status === "recording_started" ? "bg-red-500" :
                    event.status === "analyzing" ? "bg-yellow-500" :
                    event.status === "feedback_ready" ? "bg-green-500" :
                    "bg-gray-500"
                  }`} />
                  <span className="text-sm text-gray-300 capitalize">
                    {event.status.replace('_', ' ')}
                  </span>
                </div>
                <span className="text-xs text-gray-500">
                  {new Date(event.timestamp || Date.now()).toLocaleTimeString()}
                </span>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
