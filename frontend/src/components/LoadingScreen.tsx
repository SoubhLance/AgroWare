import { useState, useRef } from "react";
import loadingVideo from "@/assets/agroware-loading.mp4";

interface LoadingScreenProps {
  onFinished: () => void;
}

const LoadingScreen = ({ onFinished }: LoadingScreenProps) => {
  const [fadeOut, setFadeOut] = useState(false);
  const videoRef = useRef<HTMLVideoElement>(null);

  const handleVideoEnd = () => {
    setFadeOut(true);
    setTimeout(onFinished, 600);
  };

  return (
    <div
      className={`fixed inset-0 z-50 flex items-center justify-center bg-foreground transition-opacity duration-500 ${
        fadeOut ? "opacity-0 pointer-events-none" : "opacity-100"
      }`}
    >
      <video
        ref={videoRef}
        autoPlay
        muted
        playsInline
        onEnded={handleVideoEnd}
        className="w-full h-full object-cover"
      >
        <source src={loadingVideo} type="video/mp4" />
      </video>
    </div>
  );
};

export default LoadingScreen;
