import React, { useEffect } from "react";
import { motion } from "framer-motion";
import { Radar } from "react-chartjs-2";
import { Chart as ChartJS, RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend } from "chart.js";
import { FaChartLine, FaCrosshairs, FaShieldAlt, FaBolt, FaTrophy, FaLightbulb } from "react-icons/fa";

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend);

const CATEGORIES = ["crosshair", "rotation", "utility", "positioning", "economy"];
const prettyLabel = (key) => key.charAt(0).toUpperCase() + key.slice(1);

const categoryIcons = {
  crosshair: FaCrosshairs,
  rotation: FaBolt,
  utility: FaShieldAlt,
  positioning: FaChartLine,
  economy: FaTrophy,
};

export default function StatsPanel({ feedback }) {
  useEffect(() => {
    if (feedback) {
      // Animate stats on mount
    }
  }, [feedback]);

  if (!feedback) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-black/30 backdrop-blur-sm rounded-2xl border border-white/10 p-8"
      >
        <div className="text-center space-y-4">
          <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-r from-red-500 to-orange-500 flex items-center justify-center">
            <FaChartLine className="text-2xl text-white" />
          </div>
          <h3 className="text-xl font-bold text-white">Round Feedback</h3>
          <p className="text-gray-400">
            No feedback yet — play a round to see your AI coaching insights
          </p>
          <div className="flex justify-center space-x-2">
            {[...Array(3)].map((_, i) => (
              <motion.div
                key={i}
                className="w-2 h-2 bg-red-500 rounded-full"
                animate={{
                  scale: [1, 1.5, 1],
                  opacity: [0.5, 1, 0.5],
                }}
                transition={{
                  duration: 1.5,
                  repeat: Infinity,
                  delay: i * 0.2,
                }}
              />
            ))}
          </div>
        </div>
      </motion.div>
    );
  }

  const hasError = Boolean(feedback.error);
  const radarData = {
    labels: CATEGORIES.map(prettyLabel),
    datasets: [
      {
        label: "Performance Score",
        data: CATEGORIES.map((key) => {
          const score = feedback?.[key]?.score ?? 0;
          return Math.max(0, Math.min(1, score));
        }),
        fill: true,
        backgroundColor: "rgba(239, 68, 68, 0.2)",
        borderColor: "rgba(239, 68, 68, 0.8)",
        pointBackgroundColor: "rgba(239, 68, 68, 1)",
        pointBorderColor: "#fff",
        pointHoverBackgroundColor: "#fff",
        pointHoverBorderColor: "rgba(239, 68, 68, 1)"
      }
    ]
  };

  const insights = feedback.insights || [];
  const suggestions = feedback.suggestions || [];
  const summaryText = hasError
    ? feedback.error
    : insights[0] || "Analysis complete. Check your performance metrics below.";

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-black/30 backdrop-blur-sm rounded-2xl border border-white/10 p-8 space-y-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-2xl font-bold bg-gradient-to-r from-red-500 to-orange-500 bg-clip-text text-transparent">
          Round Feedback
        </h3>
        <div className="flex items-center space-x-2 text-sm text-gray-400">
          <span>Frames: {feedback.frames_count ?? "—"}</span>
          {feedback.round && <span>• Round: {feedback.round}</span>}
          <span>• {feedback.source ?? "live"}</span>
        </div>
      </div>

      {/* Summary Card */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.1 }}
        className="bg-gradient-to-r from-red-500/20 to-orange-500/20 rounded-xl p-6 border border-white/10"
      >
        <div className="grid md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <h4 className="text-lg font-semibold flex items-center space-x-2">
              <FaLightbulb className="text-yellow-400" />
              <span>AI Summary</span>
            </h4>
            <p className="text-gray-300 leading-relaxed">{summaryText}</p>
            
            {suggestions.length > 0 && (
              <div className="space-y-2">
                <h5 className="font-medium text-orange-400">Top Suggestions</h5>
                <div className="space-y-2">
                  {suggestions.slice(0, 3).map((item, idx) => (
                    <motion.div
                      key={idx}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.2 + idx * 0.1 }}
                      className="flex items-start space-x-2"
                    >
                      <span className="text-red-400 font-bold">{idx + 1}.</span>
                      <span className="text-sm text-gray-300">{item}</span>
                    </motion.div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="flex items-center justify-center">
            <motion.div
              initial={{ opacity: 0, rotate: -180 }}
              animate={{ opacity: 1, rotate: 0 }}
              transition={{ delay: 0.3, duration: 0.8 }}
              className="w-64 h-64"
            >
              <Radar 
                data={radarData} 
                options={{
                  responsive: true,
                  maintainAspectRatio: true,
                  plugins: {
                    legend: {
                      display: false
                    }
                  },
                  scales: {
                    r: {
                      angleLines: {
                        color: 'rgba(255, 255, 255, 0.1)'
                      },
                      grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                      },
                      pointLabels: {
                        color: 'rgba(255, 255, 255, 0.8)',
                        font: {
                          size: 11
                        }
                      },
                      ticks: {
                        color: 'rgba(255, 255, 255, 0.6)',
                        backdropColor: 'transparent'
                      }
                    }
                  }
                }}
              />
            </motion.div>
          </div>
        </div>
      </motion.div>

      {/* Detailed Breakdown */}
      <div className="space-y-4">
        <h4 className="text-lg font-semibold text-white">Performance Breakdown</h4>
        <div className="grid gap-4">
          {CATEGORIES.map((key, idx) => {
            const section = feedback[key];
            const Icon = categoryIcons[key];
            if (!section) return null;

            return (
              <motion.div
                key={key}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.4 + idx * 0.1 }}
                className="bg-white/5 rounded-lg p-4 border border-white/10 hover:border-red-500/30 transition-all duration-300"
              >
                <div className="flex items-start space-x-3">
                  <div className="w-10 h-10 rounded-lg bg-gradient-to-r from-red-500 to-orange-500 flex items-center justify-center flex-shrink-0">
                    <Icon className="text-white" />
                  </div>
                  <div className="flex-1 space-y-2">
                    <div className="flex items-center justify-between">
                      <h5 className="font-semibold text-white">{prettyLabel(key)}</h5>
                      <div className="flex items-center space-x-2">
                        <div className="w-20 bg-gray-700 rounded-full h-2 overflow-hidden">
                          <motion.div
                            className="h-full bg-gradient-to-r from-red-500 to-orange-500"
                            initial={{ width: 0 }}
                            animate={{ width: `${(section.score || 0) * 100}%` }}
                            transition={{ delay: 0.5 + idx * 0.1, duration: 0.8 }}
                          />
                        </div>
                        <span className="text-sm font-medium text-red-400">
                          {section.score !== undefined ? (section.score * 100).toFixed(0) : "—"}%
                        </span>
                      </div>
                    </div>
                    
                    {section.issue && (
                      <p className="text-sm text-gray-400">
                        <span className="text-red-400 font-medium">Issue:</span> {section.issue}
                      </p>
                    )}
                    
                    {section.suggestion && (
                      <p className="text-sm text-gray-300">
                        <span className="text-green-400 font-medium">Tip:</span> {section.suggestion}
                      </p>
                    )}
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Additional Insights */}
      {insights.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.8 }}
          className="bg-white/5 rounded-lg p-4 border border-white/10"
        >
          <h4 className="font-semibold text-white mb-3 flex items-center space-x-2">
            <FaLightbulb className="text-yellow-400" />
            <span>Additional Insights</span>
          </h4>
          <div className="space-y-2">
            {insights.map((ins, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.9 + i * 0.1 }}
                className="flex items-start space-x-2 text-sm text-gray-300"
              >
                <span className="text-red-400 mt-1">•</span>
                <span>{ins}</span>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
