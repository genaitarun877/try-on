import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Upload, Camera, Loader2, Sparkles, ChevronRight, X } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const API_URL = '/api/v1'; // Using Vite proxy

function App() {
    const [selectedCategory, setSelectedCategory] = useState('ring');
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [resultImage, setResultImage] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const categories = [
        { id: 'ring', label: 'Rings', icon: '💍', desc: 'Hand & Finger' },
        { id: 'necklace', label: 'Necklaces', icon: '📿', desc: 'Neck & Chest' },
        { id: 'earring', label: 'Earrings', icon: '💎', desc: 'Ears & Face' },
        { id: 'bangle', label: 'Bracelets', icon: '✨', desc: 'Wrist & Arm' },
    ];

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            setFile(selectedFile);
            setPreview(URL.createObjectURL(selectedFile));
            setResultImage(null);
            setError(null);
        }
    };

    const handleTryOn = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('ring_id', 'default_ring');
        formData.append('finger', 'ring');

        try {
            const endpoint = categoryEndpoints[selectedCategory];
            const response = await axios.post(`${API_URL}${endpoint}`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });

            if (response.data.status === 'success') {
                setResultImage(response.data.image_data);
            } else {
                throw new Error('Try-on failed');
            }
        } catch (err) {
            console.error(err);
            setError(err.response?.data?.detail || "Failed to process image. Please ensure hands/face are visible.");
            // Auto-dismiss error
            setTimeout(() => setError(null), 5000);
        } finally {
            setLoading(false);
        }
    };

    const categoryEndpoints = {
        'ring': '/try-on/ring',
        'necklace': '/try-on/necklace',
        'earring': '/try-on/earring',
        'bangle': '/try-on/bangle'
    };

    const clearSelection = () => {
        setFile(null);
        setPreview(null);
        setResultImage(null);
        setError(null);
    }

    return (
        <div className="min-h-screen bg-neutral-900 text-white font-sans selection:bg-yellow-500/30">
            <div className="fixed inset-0 bg-[url('https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?q=80&w=2070&auto=format&fit=crop')] bg-cover bg-center opacity-10 pointer-events-none mix-blend-overlay"></div>

            {/* Navbar */}
            <nav className="relative z-10 flex items-center justify-between px-8 py-6 border-b border-white/5 backdrop-blur-md">
                <div className="flex items-center gap-2">
                    <Sparkles className="w-5 h-5 text-yellow-400" />
                    <h1 className="text-xl font-light tracking-[0.2em] uppercase text-white">Lumière <span className="font-bold text-yellow-400">Try-On</span></h1>
                </div>
                <button className="text-xs uppercase tracking-widest text-neutral-400 hover:text-white transition-colors">
                    About
                </button>
            </nav>

            <main className="relative z-10 max-w-7xl mx-auto px-4 py-12 lg:py-20 grid lg:grid-cols-12 gap-12 items-start">

                {/* Left Panel: Controls */}
                <div className="lg:col-span-4 space-y-12">

                    <div className="space-y-4">
                        <h2 className="text-3xl font-light">Select Category</h2>
                        <div className="grid grid-cols-2 gap-3">
                            {categories.map((cat) => (
                                <button
                                    key={cat.id}
                                    onClick={() => setSelectedCategory(cat.id)}
                                    className={`relative p-4 rounded-xl border transition-all duration-300 text-left group overflow-hidden
                    ${selectedCategory === cat.id
                                            ? 'bg-gradient-to-br from-yellow-500/20 to-transparent border-yellow-500/50 shadow-[0_0_30px_-10px_rgba(234,179,8,0.3)]'
                                            : 'bg-white/5 border-white/5 hover:bg-white/10 hover:border-white/20'}`}
                                >
                                    <div className="text-2xl mb-2">{cat.icon}</div>
                                    <div className={`text-sm font-medium tracking-wide uppercase transition-colors ${selectedCategory === cat.id ? 'text-yellow-400' : 'text-neutral-300'}`}>
                                        {cat.label}
                                    </div>
                                    <div className="text-[10px] text-neutral-500 uppercase tracking-wider">{cat.desc}</div>
                                </button>
                            ))}
                        </div>
                    </div>

                    <AnimatePresence>
                        {!file ? (
                            <motion.div
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, y: -10 }}
                                className="space-y-4"
                            >
                                <h2 className="text-3xl font-light">Upload Image</h2>
                                <div className="relative group cursor-pointer">
                                    <input
                                        type="file"
                                        accept="image/*"
                                        onChange={handleFileChange}
                                        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                                    />
                                    <div className="h-64 border border-dashed border-white/20 rounded-2xl flex flex-col items-center justify-center gap-4 bg-white/5 group-hover:bg-white/10 group-hover:border-yellow-500/50 transition-all duration-500">
                                        <div className="w-16 h-16 rounded-full bg-white/5 flex items-center justify-center group-hover:scale-110 transition-transform">
                                            <Upload className="w-6 h-6 text-neutral-400 group-hover:text-yellow-400" />
                                        </div>
                                        <div className="text-center">
                                            <p className="text-sm text-neutral-300 font-medium tracking-wide">DROP IMAGE HERE</p>
                                            <p className="text-xs text-neutral-500 mt-1 uppercase tracking-widest">or click to browse</p>
                                        </div>
                                    </div>
                                </div>
                            </motion.div>
                        ) : (
                            <motion.div
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="p-6 bg-white/5 rounded-2xl border border-white/10 space-y-6"
                            >
                                <div className="flex justify-between items-center">
                                    <h3 className="text-sm uppercase tracking-widest text-neutral-400">Ready to Render</h3>
                                    <button onClick={clearSelection} className="text-xs text-red-400 hover:text-red-300 uppercase tracking-wider flex items-center gap-1">
                                        <X className="w-3 h-3" /> Remove
                                    </button>
                                </div>

                                <button
                                    onClick={handleTryOn}
                                    disabled={loading}
                                    className="w-full h-14 bg-gradient-to-r from-yellow-600 to-yellow-500 rounded-lg text-black font-bold uppercase tracking-widest text-sm hover:from-yellow-400 hover:to-yellow-300 transition-all shadow-[0_0_40px_-10px_rgba(234,179,8,0.5)] disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                                >
                                    {loading ? (
                                        <>
                                            <Loader2 className="animate-spin w-4 h-4" />
                                            Rendering...
                                        </>
                                    ) : (
                                        <>
                                            Try On Now <ChevronRight className="w-4 h-4" />
                                        </>
                                    )}
                                </button>
                            </motion.div>
                        )}
                    </AnimatePresence>

                    {error && (
                        <motion.div
                            initial={{ height: 0, opacity: 0 }}
                            animate={{ height: 'auto', opacity: 1 }}
                            className="p-4 bg-red-500/10 border border-red-500/20 rounded-lg text-red-200 text-xs text-center uppercase tracking-wide"
                        >
                            {error}
                        </motion.div>
                    )}

                </div>

                {/* Right Panel: Display */}
                <div className="lg:col-span-8 bg-black rounded-3xl overflow-hidden shadow-2xl border border-white/10 relative aspect-[4/3] lg:aspect-auto lg:h-[800px] flex items-center justify-center">
                    {!file && (
                        <div className="text-center space-y-4 opacity-30">
                            <Camera className="w-24 h-24 mx-auto stroke-1" />
                            <p className="text-sm uppercase tracking-[0.3em]">Awaiting Input</p>
                        </div>
                    )}

                    {file && (
                        <div className="relative w-full h-full">
                            {/* Background Original/Preview */}
                            <img
                                src={preview}
                                className={`absolute inset-0 w-full h-full object-contain transition-opacity duration-700 ${resultImage ? 'opacity-0' : 'opacity-100'}`}
                                alt="Preview"
                            />

                            {/* Result Layer */}
                            <AnimatePresence>
                                {resultImage && (
                                    <motion.img
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        transition={{ duration: 0.8, ease: "easeInOut" }}
                                        src={resultImage}
                                        className="absolute inset-0 w-full h-full object-contain z-10"
                                        alt="Result"
                                    />
                                )}
                            </AnimatePresence>

                            {/* Overlay Loading State */}
                            {loading && (
                                <div className="absolute inset-0 bg-black/80 backdrop-blur-sm z-20 flex flex-col items-center justify-center gap-4">
                                    <div className="w-20 h-20 border-t-2 border-l-2 border-yellow-400 rounded-full animate-spin"></div>
                                    <p className="text-yellow-400 text-xs uppercase tracking-[0.3em] animate-pulse">Processing Geometry</p>
                                </div>
                            )}

                            {/* Result Badge */}
                            {resultImage && (
                                <motion.div
                                    initial={{ y: 20, opacity: 0 }}
                                    animate={{ y: 0, opacity: 1 }}
                                    className="absolute bottom-8 left-1/2 -translate-x-1/2 px-6 py-2 bg-black/60 backdrop-blur border border-white/10 rounded-full text-xs uppercase tracking-[0.2em]"
                                >
                                    Virtual Try-On Output
                                </motion.div>
                            )}
                        </div>
                    )}
                </div>

            </main>
        </div>
    );
}

export default App;
