import { useEffect, useRef, useState } from "react";

function PoseValidator() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [feedback, setFeedback] = useState("Waiting...");
  const [score, setScore] = useState(0);
  const wsRef = useRef(null);
  const smoothedLandmarks = useRef([]);
  const [targetPose, setTargetPose] = useState("Mountain Pose");
  const POSES = [
    "Mountain Pose",
    "Tree Pose",
    "Warrior Pose",
    "Downward Dog",
    "Cobra Pose",
  ];

  const POSE_CONNECTIONS = [
    [11, 12],[11, 23],[12, 24],[23, 24],
    [11, 13],[13, 15],[12, 14],[14, 16],
    [23, 25],[25, 27],[24, 26],[26, 28],
    [0, 1],[1, 2],[2, 3],[3, 7],[0, 4],[4, 5],[5, 6],[6, 8],[9, 10]
  ];

  // Smoothing function: simple linear interpolation
  const smoothLandmarks = (newLms) => {
    if (!smoothedLandmarks.current.length) return newLms;
    return newLms.map((lm, i) => ({
      x: smoothedLandmarks.current[i].x*0.7 + lm.x*0.3,
      y: smoothedLandmarks.current[i].y*0.7 + lm.y*0.3
    }));
  };

  useEffect(() => {
    navigator.mediaDevices.getUserMedia({ video: true }).then(stream => {
      videoRef.current.srcObject = stream;
      videoRef.current.play();
    });

    const url = `ws://localhost:8000/ws/pose?target=${encodeURIComponent(targetPose)}`;
    wsRef.current = new WebSocket(url);
    wsRef.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setFeedback(data.feedback);
      setScore(data.score);
      if (data.landmarks.length) {
        smoothedLandmarks.current = smoothLandmarks(data.landmarks);
        drawSkeleton(smoothedLandmarks.current);
      }
    };
    wsRef.current.onopen = () => {
      try {
        wsRef.current.send(JSON.stringify({ target_pose: targetPose }));
      } catch {}
    };

    const drawSkeleton = (landmarks) => {
      const canvas = canvasRef.current;
      const ctx = canvas.getContext("2d");
      const width = videoRef.current.videoWidth;
      const height = videoRef.current.videoHeight;
      canvas.width = width;
      canvas.height = height;

      ctx.clearRect(0, 0, width, height);
      ctx.drawImage(videoRef.current, 0, 0, width, height);

      // Draw connections
      ctx.lineWidth = 2;
      for (const [startIdx, endIdx] of POSE_CONNECTIONS) {
        const start = landmarks[startIdx];
        const end = landmarks[endIdx];
        if (start && end) {
          ctx.beginPath();
          ctx.moveTo(start.x*width, start.y*height);
          ctx.lineTo(end.x*width, end.y*height);
          ctx.strokeStyle = "lime";
          ctx.stroke();
        }
      }

      // Draw landmarks
      ctx.fillStyle = "red";
      for (const lm of landmarks) {
        ctx.beginPath();
        ctx.arc(lm.x*width, lm.y*height, 5, 0, 2*Math.PI);
        ctx.fill();
      }
    };

    const sendFrame = () => {
      if (!videoRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
      const canvas = document.createElement("canvas");
      canvas.width = 320;
      canvas.height = 240;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);
      canvas.toBlob((blob) => {
        if (!blob) return;
        blob.arrayBuffer().then(buffer => wsRef.current.send(buffer));
      }, "image/jpeg", 0.5);
    };

    const interval = setInterval(sendFrame, 80); // 5 FPS
    return () => {
      clearInterval(interval);
      try { wsRef.current && wsRef.current.close(); } catch {}
    };
  }, [targetPose]);

  const onChangePose = (e) => {
    const pose = e.target.value;
    setTargetPose(pose);
    try {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ target_pose: pose }));
      }
    } catch {}
  };

  return (
    <div style={{
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      minHeight: "100vh",
      textAlign: "center"
    }}>
      
      <video ref={videoRef} style={{ display: "none" }} />
      <canvas ref={canvasRef} style={{ border: "1px solid black", display: "block",borderRadius: "8px" }} />
      <div style={{ marginBottom: "12px" }}>
        <label style={{ marginRight: 8 }}>Target pose:</label>
        <select value={targetPose} onChange={onChangePose}>
          {POSES.map(p => (
            <option key={p} value={p}>{p}</option>
          ))}
        </select>
      </div>
      <h2>Feedback: {feedback}</h2>
      <div style={{ width: "320px", border: "1px solid #555", marginTop: "10px" }}>
        <div style={{
          width: `${score}%`,
          backgroundColor: "lime",
          height: "20px",
          transition: "width 0.2s"
        }} />
      </div>
      <p>Pose Accuracy: {score}%</p>
    </div>
  );
}

export default PoseValidator;
