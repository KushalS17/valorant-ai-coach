import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FaVideo, FaUpload, FaFileVideo, FaCheckCircle, FaExclamationTriangle, FaFire, FaRocket, FaGamepad } from "react-icons/fa";

export default function VideoUpload({ onVideoUploaded, onProgressUpdate }) {
  const [uploading, setUploading] = useState(false);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState("");
  const [progress, setProgress] = useState(0);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = (file) => {
    // Validate file type
    const validTypes = ["video/mp4", "video/mkv", "video/avi", "video/quicktime"];
    if (!validTypes.includes(file.type)) {
      setError("🚫 Invalid file type! Please upload MP4, MKV, AVI, or MOV files only!");
      return;
    }

    // Validate file size (500MB max)
    const maxSize = 500 * 1024 * 1024;
    if (file.size > maxSize) {
      setError("🚫 File too large! Maximum size is 500MB!");
      return;
    }

    setError("");
    setUploadedFile(file);
    uploadFile(file);
  };

  const uploadFile = async (file) => {
    setUploading(true);
    setProgress(0);

    const formData = new FormData();
    formData.append("video", file);

    try {
      const xhr = new XMLHttpRequest();

      // Track upload progress
      xhr.upload.addEventListener("progress", (e) => {
        if (e.lengthComputable) {
          const percentComplete = (e.loaded / e.total) * 100;
          setProgress(percentComplete);
          onProgressUpdate({
            processing: true,
            progress: percentComplete,
            status: `Uploading... ${Math.round(percentComplete)}%`
          });
        }
      });

      // Handle completion
      xhr.addEventListener("load", () => {
        if (xhr.status === 200) {
          const response = JSON.parse(xhr.responseText);
          onVideoUploaded(response);
          onProgressUpdate({
            processing: true,
            progress: 100,
            status: "Processing video..."
          });
          
          // Start processing
          startProcessing(response.filename);
        } else {
          setError('🚫 Upload failed! Please try again!');
          setUploading(false);
        }
      });

      // Handle errors
      xhr.addEventListener("error", () => {
        setError('🚫 Upload failed! Check your connection!');
        setUploading(false);
      });

      // Send request
      xhr.open("POST", "http://127.0.0.1:8000/upload-video");
      xhr.send(formData);

    } catch (err) {
      setError('🚫 Upload failed! Please try again!');
      setUploading(false);
    }
  };

  const startProcessing = async (filename) => {
    try {
      const response = await fetch('http://127.0.0.1:8000/process-video', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ filename }),
      });

      const result = await response.json();
      
      if (response.ok) {
        onProgressUpdate({
          processing: false,
          progress: 100,
          feedback: result.feedback,
          status: "Analysis complete!"
        });
      } else {
        setError(result.error || '🚫 Processing failed!');
      }
    } catch (err) {
      setError('🚫 Processing failed! Please try again!');
    } finally {
      setUploading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30, rotateX: -15 }}
      animate={{ opacity: 1, y: 0, rotateX: 0 }}
      transition={{ duration: 0.8, type: "spring" }}
      className="gaming-card rounded-3xl p-8 gaming-font"
    >
      <div className="text-center space-y-6">
        {/* Header */}
        <motion.div
          initial={{ scale: 0, rotate: -180 }}
          animate={{ scale: 1, rotate: 0 }}
          transition={{ delay: 0.2, type: "spring" }}
          className="relative"
        >
          <div className="w-24 h-24 mx-auto rounded-2xl bg-gradient-to-r from-red-500 via-orange-500 to-blue-500 flex items-center justify-center relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-r from-red-500 via-orange-500 to-blue-500 animate-spin opacity-30" />
            <FaVideo className="text-4xl text-white relative z-10" />
          </div>
          <div className="absolute -top-2 -right-2">
            <FaFire className="text-2xl text-orange-500 animate-pulse" />
          </div>
          <div className="absolute -bottom-2 -left-2">
            <FaRocket className="text-2xl text-blue-500 animate-pulse" />
          </div>
        </motion.div>

        <div>
          <h3 className="text-3xl gaming-title-font gradient-text mb-3">🎮 VIDEO ANALYSIS</h3>
          <p className="text-blue-300 text-lg font-semibold">
            Upload your Valorant gameplay for EPIC AI analysis! 🚀
          </p>
        </div>

        {/* Upload Area */}
        <motion.div
          className={`relative border-4 border-dashed rounded-2xl p-10 transition-all duration-500 ${
            dragActive 
              ? 'border-red-500 bg-red-500/20 scale-105' 
              : 'border-blue-500/50 bg-blue-500/10 hover:border-purple-500 hover:bg-purple-500/10'
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          whileHover={{ scale: 1.02, rotateY: 5 }}
          whileTap={{ scale: 0.98 }}
        >
          <input
            type="file"
            accept="video/*"
            onChange={handleChange}
            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
            disabled={uploading}
          />

          <div className="space-y-6">
            <motion.div
              animate={dragActive ? { rotate: 360, scale: 1.2 } : { rotate: 0, scale: 1 }}
              transition={{ duration: 0.5 }}
              className="flex justify-center"
            >
              <FaUpload className={`text-6xl ${
                dragActive ? 'text-red-400' : 'text-blue-400'
              }`} />
            </motion.div>
            
            <div>
              <p className="text-2xl font-bold gaming-title-font text-white mb-2">
                {dragActive ? '🔥 DROP YOUR VIDEO HERE! 🔥' : '🎯 CLICK TO UPLOAD OR DRAG & DROP! 🎯'}
              </p>
              <p className="text-gray-300 text-lg">
                MP4, MKV, AVI, MOV (max 500MB) - Only the BEST gameplay! 👑
              </p>
            </div>
          </div>
        </motion.div>

        {/* Error Display */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, scale: 0.8, rotateX: -90 }}
              animate={{ opacity: 1, scale: 1, rotateX: 0 }}
              exit={{ opacity: 0, scale: 0.8, rotateX: 90 }}
              className="flex items-center justify-center space-x-3 text-red-400 bg-red-500/20 p-4 rounded-xl border-2 border-red-500/50"
            >
              <FaExclamationTriangle className="text-2xl animate-pulse" />
              <span className="text-lg font-semibold">{error}</span>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Upload Progress */}
        <AnimatePresence>
          {uploading && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="space-y-6"
            >
              <div className="flex items-center justify-between text-xl">
                <span className="text-orange-400 font-bold gaming-title-font">🚀 UPLOADING EPIC CLIP...</span>
                <span className="text-red-400 font-bold gaming-title-font">{Math.round(progress)}%</span>
              </div>
              
              <div className="w-full bg-gray-700 rounded-full h-4 overflow-hidden border-2 border-gray-600">
                <motion.div
                  className="h-full bg-gradient-to-r from-red-500 via-orange-500 to-blue-500 relative overflow-hidden"
                  initial={{ width: 0 }}
                  animate={{ width: `${progress}%` }}
                  transition={{ duration: 0.3 }}
                >
                  <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent animate-pulse" />
                </motion.div>
              </div>

              {uploadedFile && (
                <motion.div
                  initial={{ opacity: 0, x: -30 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="flex items-center justify-center space-x-4 text-lg text-gray-300 bg-white/10 p-4 rounded-xl border-2 border-white/20"
                >
                  <FaFileVideo className="text-red-400 text-2xl" />
                  <span className="font-semibold">{uploadedFile.name}</span>
                  <span className="text-blue-400">
                    ({(uploadedFile.size / 1024 / 1024).toFixed(1)} MB)
                  </span>
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Success State */}
        <AnimatePresence>
          {!uploading && uploadedFile && !error && (
            <motion.div
              initial={{ opacity: 0, scale: 0.8, rotateY: -90 }}
              animate={{ opacity: 1, scale: 1, rotateY: 0 }}
              exit={{ opacity: 0, scale: 0.8, rotateY: 90 }}
              className="flex items-center justify-center space-x-4 text-green-400 bg-green-500/20 p-6 rounded-xl border-2 border-green-500/50"
            >
              <FaCheckCircle className="text-3xl animate-pulse" />
              <span className="text-xl font-bold gaming-title-font">🎉 VIDEO UPLOADED! AI IS ANALYZING YOUR SKILLS! 🎉</span>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}
