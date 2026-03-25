import { Canvas } from '@react-three/fiber';
import { PerspectiveCamera } from '@react-three/drei';
import Intersection3D from './Intersection3D';
import SolutionIntersection3D from './SolutionIntersection3D';

export default function StoryMode({ onLaunch }) {
  return (
    <div className="relative w-full bg-[#0a0a0a] m-0 p-0 font-sans">
      <style>{`
        @keyframes fadeInUp {
          from { opacity: 0; transform: translateY(24px); }
          to   { opacity: 1; transform: translateY(0); }
        }
        .story-text-enter {
          animation: fadeInUp 0.7s ease forwards;
        }
      `}</style>

      {/* 1. NAVBAR (Top) */}
      <nav className="fixed top-0 left-0 w-full p-6 z-50 bg-transparent pointer-events-none">
        <div className="text-white text-sm tracking-widest font-semibold pointer-events-auto">
          Gamana
        </div>
      </nav>

      {/* 2. SECTION 1 — RIPPLE STORY */}
      <section className="relative w-full min-h-screen overflow-hidden">
        <div className="absolute inset-0 z-0">
          <Canvas shadows dpr={[1, 2]} gl={{ antialias: true }}>
            <color attach="background" args={['#0a0a0a']} />
            <fog attach="fog" args={['#0a0a0a', 30, 120]} />
            <PerspectiveCamera
              makeDefault
              position={[-38, 11, 22]}
              fov={60}
              near={0.1}
              far={300}
              onUpdate={(c) => c.lookAt(-18, 0, -2)}
            />
            <Intersection3D />
          </Canvas>
        </div>

        {/* Gradient fade — blends bottom of canvas into the text section */}
        <div
          className="absolute bottom-0 left-0 w-full z-10 pointer-events-none"
          style={{ height: '180px', background: 'linear-gradient(to bottom, transparent, #0a0a0a)' }}
        />

        {/* Dashboard button */}
        <div className="absolute bottom-8 left-1/2 -translate-x-1/2 z-20 pointer-events-none">
          <button
            onClick={onLaunch}
            className="rounded-lg border border-[#333333] bg-[#121212]/80 backdrop-blur-sm px-6 py-3 text-sm font-semibold tracking-widest text-[#A0A0A0] transition-colors hover:border-[#D4AF37] hover:text-white pointer-events-auto"
          >
            ENTER DASHBOARD
          </button>
        </div>
      </section>

      {/* 3. TEXT BREAK — same structure as Solution section below */}
      <div className="relative w-full min-h-screen flex flex-col items-center justify-center bg-[#0a0a0a]">
        <h1 className="story-text-enter text-4xl md:text-5xl font-semibold text-slate-200 text-center leading-snug">
          Traffic isn't random.<br />
          It's predictable.
        </h1>
      </div>

      {/* 4. SECTION 2 — SOLUTION STORY */}
      <section className="relative w-full min-h-screen bg-[#0a0a0a] overflow-hidden">
        <div className="absolute inset-0 z-0">
          <Canvas shadows dpr={[1, 2]} gl={{ antialias: true }}>
            <color attach="background" args={['#0a0a0a']} />
            <fog attach="fog" args={['#0a0a0a', 30, 120]} />
            <PerspectiveCamera
              makeDefault
              position={[-38, 11, 22]}
              fov={60}
              near={0.1}
              far={300}
              onUpdate={(c) => c.lookAt(-18, 0, -2)}
            />
            <SolutionIntersection3D />
          </Canvas>
        </div>
      </section>

    </div>
  );
}
