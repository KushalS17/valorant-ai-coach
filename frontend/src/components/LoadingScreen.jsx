import React from "react";
import { motion } from "framer-motion";
import { FaWifi, FaTimes } from "react-icons/fa";

export default function LoadingScreen({ connected }) {
  return (
    <div className="loading-wrap">
      <motion.div
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        className="logo"
      >
        VALORANT AI COACH
      </motion.div>
      
      <div className="dotwrap">
        <motion.div
          className={`dot ${connected ? "green" : "red"}`}
          animate={connected ? 
            { scale: [1, 1.2, 1], opacity: [1, 0.7, 1] } :
            { scale: [1, 1.3, 1], opacity: [1, 0.5, 1] }
          }
          transition={{ duration: 2, repeat: Infinity }}
        />
        <motion.div
          className={`dot ${connected ? "green" : "red"}`}
          animate={connected ? 
            { scale: [1, 1.2, 1], opacity: [1, 0.7, 1] } :
            { scale: [1, 1.3, 1], opacity: [1, 0.5, 1] }
          }
          transition={{ duration: 2, repeat: Infinity, delay: 0.3 }}
        />
        <motion.div
          className={`dot ${connected ? "green" : "red"}`}
          animate={connected ? 
            { scale: [1, 1.2, 1], opacity: [1, 0.7, 1] } :
            { scale: [1, 1.3, 1], opacity: [1, 0.5, 1] }
          }
          transition={{ duration: 2, repeat: Infinity, delay: 0.6 }}
        />
      </div>
      
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="flex items-center gap-2 text-xs"
      >
        {connected ? (
          <>
            <FaWifi className="text-green-400" />
            <span className="text-green-400 font-medium">Backend connected</span>
          </>
        ) : (
          <>
            <FaTimes className="text-red-400" />
            <span className="text-red-400 font-medium">Backend offline</span>
          </>
        )}
      </motion.div>
    </div>
  );
}
