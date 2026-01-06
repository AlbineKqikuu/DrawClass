import React, { useRef, useEffect, useState } from 'react';

const StudentCard = ({ name, img, activeSketch }) => {
    const canvasRef = useRef(null);
    const sketchCanvasRef = useRef(null);
    const lastPos = useRef({ x: 320, y: 240 });
    const [color, setColor] = useState('#' + Math.floor(Math.random() * 16777215).toString(16));

    useEffect(() => {
        let interval;
        if (activeSketch) {
            const ctx = canvasRef.current.getContext('2d');
            interval = setInterval(() => {
                // AI Scribble Logic
                const x = lastPos.current.x + (Math.random() - 0.5) * 50;
                const y = lastPos.current.y + (Math.random() - 0.5) * 50;

                ctx.beginPath();
                ctx.strokeStyle = color;
                ctx.lineWidth = 10;
                ctx.lineCap = 'round';
                ctx.moveTo(lastPos.current.x, lastPos.current.y);
                ctx.lineTo(x, y);
                ctx.stroke();

                lastPos.current = {
                    x: Math.max(50, Math.min(590, x)),
                    y: Math.max(50, Math.min(430, y))
                };

                // Occasional color change
                if (Math.random() > 0.98) {
                    setColor('#' + Math.floor(Math.random() * 16777215).toString(16));
                }
            }, 100);
        } else {
            const ctx = canvasRef.current?.getContext('2d');
            if (ctx) ctx.clearRect(0, 0, 640, 480);
        }
        return () => clearInterval(interval);
    }, [activeSketch, color]);

    useEffect(() => {
        const ctx = sketchCanvasRef.current.getContext('2d');
        ctx.clearRect(0, 0, 640, 480);
        if (activeSketch) {
            const imgObj = new Image();
            imgObj.src = activeSketch.url;
            imgObj.onload = () => {
                ctx.drawImage(imgObj, 0, 0, 640, 480);
            };
        }
    }, [activeSketch]);

    return (
        <div className="student-card group">
            <img src={img} alt={name} className="transition-transform duration-500 group-hover:scale-110" />
            <canvas ref={canvasRef} width={640} height={480} className="w-full h-full" />
            <canvas
                ref={sketchCanvasRef}
                width={640}
                height={480}
                className="w-full h-full opacity-80"
                style={{ mixBlendMode: 'multiply' }}
            />
            <div className="student-label">{name}</div>
        </div>
    );
};

export default StudentCard;
