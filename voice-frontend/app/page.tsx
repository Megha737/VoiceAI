"use client";
import { useState, useRef, useEffect } from "react";
import * as THREE from "three";

export default function AIDashboard() {
  const [isRecording, setIsRecording] = useState(false);
  const [report, setReport] = useState<any>(null);
  const [aiReask, setAiReask] = useState<string | null>(null);
  const [status, setStatus] = useState("System Ready");

  const canvasRef = useRef<HTMLDivElement>(null);
  const mediaRecorder = useRef<MediaRecorder | null>(null);
  const audioChunks = useRef<Blob[]>([]);

  // --- THREE.JS BACKGROUND (Professional Static Grid) ---
  useEffect(() => {
    if (!canvasRef.current) return;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    canvasRef.current.appendChild(renderer.domElement);

    // Static Grid instead of moving earth
    const grid = new THREE.GridHelper(20, 40, 0x1e293b, 0x0f172a);
    grid.position.y = -2;
    scene.add(grid);

    camera.position.z = 5;
    camera.position.y = 1;

    const animate = () => {
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    };
    animate();
    return () => { renderer.dispose(); };
  }, []);

  // --- VOICE CAPTURE LOGIC ---
  const startMic = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder.current = new MediaRecorder(stream);
    audioChunks.current = [];
    mediaRecorder.current.ondataavailable = (e) => audioChunks.current.push(e.data);
    mediaRecorder.current.onstop = async () => {
      setStatus("Analyzing...");
      const blob = new Blob(audioChunks.current, { type: "audio/wav" });
      sendToBackend(blob);
    };
    mediaRecorder.current.start();
    setIsRecording(true);
    setStatus("Listening...");
  };

  const stopMic = () => {
    mediaRecorder.current?.stop();
    setIsRecording(false);
  };

  const sendToBackend = async (blob: Blob) => {
    const formData = new FormData();
    formData.append("file", blob, "voice.wav");
    try {
      const res = await fetch("http://localhost:8000/api/process", { method: "POST", body: formData });
      const data = await res.json();
      
      // LOGIC: If accuracy < 95, update Box 2. Else show Box 3.
      if (data.accuracy < 95) {
        setAiReask(data.next_question);
        setReport(null);
        // AI Speaks the re-ask question
        const utterance = new SpeechSynthesisUtterance(data.next_question);
        window.speechSynthesis.speak(utterance);
        utterance.onend = () => { startMic(); }; // Auto re-open mic
      } else {
        setReport(data);
        setAiReask(null);
        setStatus("System Ready");
      }
    } catch (e) { setStatus("Offline"); }
  };

  return (
    <div className="relative min-h-screen bg-black text-white p-6 md:p-12 overflow-hidden">
      {/* Three.js Layer */}
      <div ref={canvasRef} className="fixed inset-0 z-0 opacity-30" />

      <div className="relative z-10 max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">
        
        {/* --- BOX 1: MICROPHONE (Top Left) --- */}
        <div className="bg-gray-900/80 border border-white/10 p-8 rounded-3xl backdrop-blur-md flex flex-col items-center justify-center min-h-[300px]">
          <h2 className="text-xs font-bold uppercase tracking-widest text-blue-500 mb-6 italic">Voice Input</h2>
          <button
            onClick={isRecording ? stopMic : startMic}
            className={`w-24 h-24 rounded-full border-4 flex items-center justify-center transition-all ${
              isRecording ? 'bg-red-600 border-red-400 animate-pulse' : 'bg-blue-600 border-blue-400 hover:scale-105'
            }`}
          >
            <span className="text-3xl">{isRecording ? "⏹" : "🎤"}</span>
          </button>
          <p className="mt-4 text-[10px] text-gray-500 font-bold tracking-widest uppercase">{status}</p>
        </div>

        {/* --- BOX 2: AI RE-ASK / VERIFICATION (Top Right) --- */}
        <div className="bg-gray-900/80 border border-white/10 p-8 rounded-3xl backdrop-blur-md min-h-[300px]">
          <h2 className="text-xs font-bold uppercase tracking-widest text-amber-500 mb-6 italic">AI Verification</h2>
          {aiReask ? (
            <div className="animate-pulse">
              <p className="text-amber-400 text-xs font-bold mb-2">CLARIFICATION NEEDED:</p>
              <p className="text-xl font-medium leading-relaxed">"{aiReask}"</p>
            </div>
          ) : (
            <p className="text-gray-600 italic">Awaiting low-confidence signals...</p>
          )}
        </div>

        {/* --- BOX 3: MAIN RESULT (Bottom Full Width) --- */}
        <div className="md:col-span-2 bg-gray-900 border border-blue-500/20 p-10 rounded-[40px] min-h-[400px] shadow-2xl">
          <h2 className="text-xs font-bold uppercase tracking-widest text-green-500 mb-8 italic">Processed Intelligence</h2>
          
          {report ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-10 animate-in fade-in zoom-in duration-500">
              <div className="space-y-6">
                <div>
                  <p className="text-[10px] text-gray-500 uppercase font-bold mb-1">Domain & Area</p>
                  <p className="text-3xl font-black text-blue-400 uppercase tracking-tighter">{report.domain}</p>
                </div>
                <div>
                  <p className="text-[10px] text-gray-500 uppercase font-bold mb-1">Detected Intent</p>
                  <p className="text-xl font-bold capitalize text-white">{report.intent.replace('_', ' ')}</p>
                </div>
              </div>

              <div className="bg-black/50 p-6 rounded-3xl border border-white/5">
                <p className="text-[10px] text-gray-500 uppercase font-bold mb-2">Structured Result</p>
                <div className="space-y-4">
                  <div className="flex justify-between border-b border-white/5 pb-2">
                    <span className="text-sm opacity-50 text-gray-400">Captured Value</span>
                    <span className="text-lg font-bold text-green-400">₹{report.entities?.value || "N/A"}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm opacity-50 text-gray-400">System Accuracy</span>
                    <span className="text-sm font-mono text-blue-300">{report.accuracy}%</span>
                  </div>
                </div>
              </div>
              
              <div className="col-span-full pt-6 border-t border-white/5">
                <p className="text-[10px] text-gray-500 uppercase font-bold mb-2">Final Cleaned Transcript</p>
                <p className="text-lg italic text-gray-300">"{report.cleaned_up_sentence}"</p>
              </div>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center opacity-20">
              <div className="w-16 h-1 bg-white/10 mb-2" />
              <p className="text-[10px] font-bold tracking-[0.5em] uppercase">No Result to Display</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}