import React, { useRef, useEffect, useState } from 'react';
import * as HandsNS from '@mediapipe/hands';
import * as CamNS from '@mediapipe/camera_utils';
import * as DrawingUtils from '@mediapipe/drawing_utils';
import { Mic, Video, Share, Settings, X, Palette, Eraser, Trash2, VideoOff, MicOff, Users, Terminal } from 'lucide-react';
import StudentCard from './StudentCard';
import { getFuzzyThickness } from '../utils/fuzzy';

const SKETCHES = [
    { id: 'cat', name: 'Cute Cat', url: '/sketches/cat.png' },
    { id: 'house', name: 'Small House', url: '/sketches/house.png' },
    { id: 'flower', name: 'Flower Pot', url: '/sketches/flower.png' },
];

const COLORS = ['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6', '#ec4899', '#000000'];

const AI_STUDENTS = [
    { id: 1, name: 'Albina', img: '/assets/child1.png' },
    { id: 2, name: 'Drilon', img: '/assets/child2.png' },
    { id: 3, name: 'Ledia', img: '/assets/child3.png' },
    { id: 4, name: 'Artes', img: '/assets/child1.png' }, // AI Student
];

const Classroom = ({ teacherName, onExit }) => {
    const videoRef = useRef(null);
    const canvasRef = useRef(null);
    const debugCanvasRef = useRef(null);
    const sketchCanvasRef = useRef(null);
    const [currentSketch, setCurrentSketch] = useState(null);
    const [currentColor, setCurrentColor] = useState('#3b82f6');
    const currentColorRef = useRef('#3b82f6');
    const [baseThickness, setBaseThickness] = useState(10);
    const baseThicknessRef = useRef(10);
    const [isMuted, setIsMuted] = useState(false);
    const [isVideoOn, setIsVideoOn] = useState(true);
    const [error, setError] = useState(null);
    const [feedback, setFeedback] = useState(null);
    const [isHandDetected, setIsHandDetectedState] = useState(false);
    const isHandDetectedRef = useRef(false);
    const [isAiReady, setIsAiReady] = useState(false);
    const [logs, setLogs] = useState([]);
    const [showLogs, setShowLogs] = useState(false);
    const [showHandSkeleton, setShowHandSkeleton] = useState(false);
    const showHandSkeletonRef = useRef(false);

    const prevPos = useRef(null);
    const prevWrist = useRef(null);
    const prevTime = useRef(Date.now());
    const prevPinkyX = useRef(0);
    const gestureCooldown = useRef(0);
    const colorIndex = useRef(3);

    const addLog = (msg) => {
        setLogs(prev => [msg, ...prev].slice(0, 5));
    };

    useEffect(() => {
        let handsInstance;
        let camera;
        let modelLoaded = false;

        const init = async () => {
            try {
                const HandsClass = window.Hands || HandsNS.Hands || HandsNS;
                const CameraClass = window.Camera || CamNS.Camera || CamNS;

                if (!HandsClass || typeof HandsClass !== 'function') {
                    setError("MediaPipe Libraries failed to load.");
                    return;
                }

                handsInstance = new HandsClass({
                    locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands@0.4.1675469240/${file}`,
                });

                handsInstance.setOptions({
                    maxNumHands: 1,
                    modelComplexity: 1,
                    minDetectionConfidence: 0.4,
                    minTrackingConfidence: 0.5,
                    selfieMode: true,
                });

                handsInstance.onResults((results) => {
                    if (!modelLoaded) {
                        modelLoaded = true;
                        setIsAiReady(true);
                    }
                    onResults(results);
                });

                if (videoRef.current && CameraClass) {
                    camera = new CameraClass(videoRef.current, {
                        onFrame: async () => {
                            if (handsInstance) await handsInstance.send({ image: videoRef.current });
                        },
                        width: 640,
                        height: 480,
                    });
                    camera.start();
                }
            } catch (err) {
                setError(`Startup Error: ${err.message}`);
            }
        };

        init();
        return () => {
            if (handsInstance) handsInstance.close();
            if (camera) camera.stop();
        };
    }, []);

    const onResults = (results) => {
        try {
            const ctx = canvasRef.current?.getContext('2d');
            const dCtx = debugCanvasRef.current?.getContext('2d');
            if (!ctx) return;

            if (dCtx) dCtx.clearRect(0, 0, debugCanvasRef.current.width, debugCanvasRef.current.height);

            if (!results.multiHandLandmarks?.length) {
                prevPos.current = null;
                if (isHandDetectedRef.current) {
                    isHandDetectedRef.current = false;
                    setIsHandDetectedState(false);
                }
                return;
            }

            const landmarks = results.multiHandLandmarks[0];
            if (!isHandDetectedRef.current) {
                isHandDetectedRef.current = true;
                setIsHandDetectedState(true);
            }

            if (dCtx) {
                try {
                    if (showHandSkeletonRef.current) {
                        const utils = window.drawingUtils || DrawingUtils;
                        const drawConn = utils.drawConnectors || window.drawConnectors;
                        const drawLand = utils.drawLandmarks || window.drawLandmarks;
                        const connections = HandsNS.HAND_CONNECTIONS || window.HAND_CONNECTIONS;

                        if (drawConn && connections) {
                            drawConn(dCtx, landmarks, connections, { color: '#00FF00', lineWidth: 1 });
                        }
                        if (drawLand) {
                            drawLand(dCtx, landmarks, { color: '#FF0000', lineWidth: 1, radius: 2 });
                        }
                    }
                } catch (e) {
                    // Fail silently for debug drawing to preserve main logic
                }
            }

            const width = canvasRef.current.width;
            const height = canvasRef.current.height;

            // --- GESTURE LOGIC (SYNCED WITH PYTHON) ---
            const isThumbUp = landmarks[4].x < landmarks[3].x;
            const isIndexUp = landmarks[8].y < landmarks[6].y;
            const isMiddleUp = landmarks[12].y < landmarks[10].y;
            const isRingUp = landmarks[16].y < landmarks[14].y;
            const isPinkyUp = landmarks[20].y < landmarks[18].y;

            const wrist = landmarks[0];
            const currTime = Date.now();
            let handSpeed = 0;
            if (prevWrist.current) {
                const d = Math.sqrt(Math.pow(wrist.x - prevWrist.current.x, 2) + Math.pow(wrist.y - prevWrist.current.y, 2));
                const dt = (currTime - prevTime.current) / 1000;
                if (dt > 0) handSpeed = Math.min(100, (d / dt) * 50);
            }
            prevWrist.current = wrist;
            prevTime.current = currTime;

            const ys = landmarks.map(lm => lm.y);
            const handSize = (Math.max(...ys) - Math.min(...ys)) * 100;

            let thickness = baseThicknessRef.current;
            try {
                thickness = getFuzzyThickness(handSize, handSpeed);
                thickness = thickness * (baseThicknessRef.current / 10);
            } catch (e) {
                thickness = baseThicknessRef.current * Math.max(0.5, handSize / 50);
            }

            // Pinky Color Change
            const onlyPinkyUp = isPinkyUp && !isIndexUp && !isMiddleUp && !isRingUp;
            if (onlyPinkyUp) {
                const currPinkyX = landmarks[20].x;
                if (prevPinkyX.current > 0) {
                    const diffX = prevPinkyX.current - currPinkyX;
                    if (Math.abs(diffX) > 0.03 && gestureCooldown.current === 0) {
                        const nextIndex = (colorIndex.current + 1) % COLORS.length;
                        colorIndex.current = nextIndex;
                        const nextColor = COLORS[nextIndex];
                        currentColorRef.current = nextColor;
                        setCurrentColor(nextColor);
                        gestureCooldown.current = 15;
                        setFeedback("COLOR CHANGED!");
                        setTimeout(() => setFeedback(null), 1200);
                    }
                }
                prevPinkyX.current = currPinkyX;
            } else {
                prevPinkyX.current = 0;
            }
            if (gestureCooldown.current > 0) gestureCooldown.current--;

            const distIM = Math.sqrt(Math.pow(landmarks[8].x - landmarks[12].x, 2) + Math.pow(landmarks[8].y - landmarks[12].y, 2));
            const close = distIM < 0.06;
            const x = landmarks[8].x * width;
            const y = landmarks[8].y * height;

            if (isIndexUp && !isMiddleUp && !isRingUp && !isPinkyUp && !close) {
                if (prevPos.current) {
                    ctx.beginPath();
                    ctx.strokeStyle = currentColorRef.current;
                    ctx.lineWidth = thickness;
                    ctx.lineCap = 'round';
                    ctx.lineJoin = 'round';
                    ctx.moveTo(prevPos.current.x, prevPos.current.y);
                    ctx.lineTo(x, y);
                    ctx.stroke();
                }
                prevPos.current = { x, y };
            } else if (isThumbUp && !isIndexUp && !isMiddleUp) {
                const tx = landmarks[4].x * width;
                const ty = landmarks[4].y * height;
                ctx.globalCompositeOperation = 'destination-out';
                ctx.beginPath();
                ctx.arc(tx, ty, 50, 0, Math.PI * 2);
                ctx.fill();
                ctx.globalCompositeOperation = 'source-over';
                prevPos.current = null;
            } else if (isIndexUp && isMiddleUp && isRingUp && isPinkyUp && isThumbUp) {
                ctx.clearRect(0, 0, width, height);
                prevPos.current = null;
            } else {
                prevPos.current = null;
            }

        } catch (err) { console.error(err); }
    };

    const selectSketch = (sketch) => {
        setCurrentSketch(sketch);
        const ctx = canvasRef.current?.getContext('2d');
        const sCtx = sketchCanvasRef.current?.getContext('2d');
        if (ctx) ctx.clearRect(0, 0, canvasRef.current.width, canvasRef.current.height);
        if (sCtx) sCtx.clearRect(0, 0, sketchCanvasRef.current.width, sketchCanvasRef.current.height);

        if (sketch) {
            const img = new Image();
            img.src = sketch.url;
            img.onload = () => {
                const canvasW = sketchCanvasRef.current.width;
                const canvasH = sketchCanvasRef.current.height;

                // Draw smaller (60% of screen) and centered
                const scale = 0.6;
                const renderW = canvasW * scale;
                const renderH = canvasH * scale;
                const x = (canvasW - renderW) / 2;
                const y = (canvasH - renderH) / 2;

                sCtx.drawImage(img, x, y, renderW, renderH);
            };
        }
    };

    if (error) return <div className="p-20 text-red-500 font-bold uppercase">{error}</div>;

    return (
        <div className="classroom-container">
            <div className="teacher-main shadow-2xl border-2 border-white/10 flex flex-col min-h-0">
                {/* Sketch Selector at the Top */}
                <div className="flex gap-2 p-4 bg-black/20 overflow-x-auto z-50">
                    <div className={`sketch-thumbnail w-16 h-16 flex-shrink-0 cursor-pointer rounded-lg border-2 ${!currentSketch ? 'border-green-400' : 'border-transparent'}`} onClick={() => selectSketch(null)}>
                        <div className="flex items-center justify-center h-full bg-gray-200 rounded-lg"><Trash2 className="text-gray-500" /></div>
                    </div>
                    {SKETCHES.map(s => (
                        <div key={s.id} className={`sketch-thumbnail w-16 h-16 flex-shrink-0 cursor-pointer rounded-lg border-2 ${currentSketch?.id === s.id ? 'border-green-400' : 'border-transparent'}`} onClick={() => selectSketch(s)}>
                            <img src={s.url} alt={s.name} className="w-full h-full object-contain rounded-lg bg-white" />
                        </div>
                    ))}
                </div>

                {/* Main Video Area */}
                <div className="relative flex-1 bg-black overflow-hidden">
                    <video ref={videoRef} className="teacher-preview scale-x-[-1] absolute inset-0 w-full h-full object-cover" autoPlay playsInline />
                    <canvas ref={canvasRef} width={1280} height={720} className="drawing-layer w-full h-full pointer-events-none absolute inset-0 z-10" />
                    <canvas ref={sketchCanvasRef} width={1280} height={720} className="sketch-layer w-full h-full pointer-events-none opacity-90 absolute inset-0 z-20" style={{ mixBlendMode: 'multiply' }} />
                    <canvas ref={debugCanvasRef} width={1280} height={720} className="debug-layer w-full h-full pointer-events-none absolute inset-0 z-30" />
                </div>

                {/* Controls Bar */}
                <div className="controls-bar">
                    <button className={`control-btn ${showHandSkeleton ? 'active' : ''}`} onClick={() => { setShowHandSkeleton(!showHandSkeleton); showHandSkeletonRef.current = !showHandSkeleton; }}>
                        <Users />
                    </button>
                    <button className="control-btn" onClick={() => setIsMuted(!isMuted)}>
                        {isMuted ? <MicOff /> : <Mic />}
                    </button>
                    <button className="control-btn" onClick={() => setIsVideoOn(!isVideoOn)}>
                        {isVideoOn ? <Video /> : <VideoOff />}
                    </button>
                    <div className="flex gap-2 mx-4 border-l border-white/20 pl-4">
                        {COLORS.map(c => (
                            <button
                                key={c}
                                className={`w-6 h-6 rounded-full border-2 transition-transform ${currentColor === c ? 'scale-125 border-white' : 'border-transparent'}`}
                                style={{ backgroundColor: c }}
                                onClick={() => { setCurrentColor(c); currentColorRef.current = c; }}
                            />
                        ))}
                    </div>
                    <div className="flex items-center gap-3 mx-4 border-l border-white/20 pl-4">
                        <input type="range" min="2" max="50" value={baseThickness} onChange={(e) => { setBaseThickness(parseInt(e.target.value)); baseThicknessRef.current = parseInt(e.target.value); }} className="w-24 h-1 bg-white/20 rounded-lg appearance-none cursor-pointer accent-white" />
                    </div>
                    <button className="control-btn bg-red-500" onClick={onExit}><X /></button>
                </div>

                {isHandDetected && (
                    <div className="absolute top-20 right-6 bg-green-500/80 px-3 py-1 rounded-lg text-xs font-bold text-white animate-pulse z-[100]">
                        ✋ AI SEES YOU
                    </div>
                )}

                {feedback && (
                    <div className="absolute inset-0 flex items-center justify-center pointer-events-none z-[110]">
                        <div className="bg-green-500/80 text-white px-8 py-4 rounded-3xl text-2xl font-bold animate-bounce shadow-2xl">{feedback}</div>
                    </div>
                )}
            </div>

            <div className="students-sidebar">
                <h2 className="text-white/60 font-semibold text-sm uppercase tracking-wider mb-2 flex items-center gap-2">
                    <Users size={16} /> Students ({AI_STUDENTS.length})
                </h2>
                {AI_STUDENTS.map(student => (
                    <StudentCard key={student.id} name={student.name} img={student.img} activeSketch={currentSketch} />
                ))}
            </div>
        </div>
    );
};

export default Classroom;
