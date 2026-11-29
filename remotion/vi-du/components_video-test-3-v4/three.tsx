// Khối 3D dùng chung (low-poly đơn sắc kiểu Nick): sân khấu, camera theo frame, két nhớ, khối ngữ cảnh, bong bóng chat.
// Mọi chuyển động tính từ frame (không useFrame / không thời gian thực) → render xác định.
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { BoxGeometry, EdgesGeometry } from "three";
import { Easing, interpolate } from "remotion";

export const COL = { dark: "#3a3b41", grey: "#74757c", light: "#a6a7ad", lit: "#f4f4f4" };
export const easeIO = Easing.inOut(Easing.cubic);
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export type V3 = [number, number, number];

/** Bay theo cung (có trọng lực) từ a → b, p 0..1. */
export const arc = (a: V3, b: V3, p: number, h = 1.6): V3 => [lerp(a[0], b[0], p), lerp(a[1], b[1], p) + Math.sin(p * Math.PI) * h, lerp(a[2], b[2], p)];

/** Camera lia vòng quanh `target`: góc ang0→ang1 (rad), bán kính r0→r1, cao h0→h1 trong [f0, f1]. */
export const CameraOrbit: React.FC<{ f: number; f0?: number; f1: number; ang: [number, number]; r: [number, number]; h: [number, number]; target?: V3 }> =
  ({ f, f0 = 0, f1, ang, r, h, target = [0, 0.8, 0] }) => {
    const { camera } = useThree();
    const p = interpolate(f, [f0, f1], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
    const a = lerp(ang[0], ang[1], p), rr = lerp(r[0], r[1], p);
    camera.position.set(target[0] + Math.sin(a) * rr, lerp(h[0], h[1], p), target[2] + Math.cos(a) * rr);
    camera.lookAt(target[0], target[1], target[2]);
    return null;
  };

/** Sân khấu 3D: nền trong suốt (nằm trên nền 2D của Stage), đèn + sàn nhận bóng. Chiếm x 0–1600 (chừa cột ô mặt). */
export const Scene3D: React.FC<{ children: React.ReactNode; left?: number; width?: number; style?: React.CSSProperties }> =
  ({ children, left = 0, width = 1600, style }) => (
    // mép trái/phải mờ dần → 3D tan vào nền, không có đường cắt cứng ở mép khung (nhất là sát cột ô mặt)
    <div style={{ position: "absolute", left, top: 0, width, height: 1080,
      WebkitMaskImage: "linear-gradient(to right, transparent 0, black 140px, black calc(100% - 180px), transparent 100%)",
      maskImage: "linear-gradient(to right, transparent 0, black 140px, black calc(100% - 180px), transparent 100%)", ...style }}>
      <ThreeCanvas width={width} height={1080} shadows gl={{ alpha: true, antialias: true }} camera={{ fov: 30 }}>
        <ambientLight intensity={0.75} />
        <directionalLight position={[5, 9, 6]} intensity={2.1} castShadow shadow-mapSize={[2048, 2048]}
          shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={10} shadow-camera-bottom={-10} />
        <directionalLight position={[-6, 4, -3]} intensity={0.35} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
          <planeGeometry args={[60, 60]} />
          <shadowMaterial opacity={0.4} />
        </mesh>
        {children}
      </ThreeCanvas>
    </div>
  );

/** Viền trắng mảnh của một hộp (cạnh), dùng cho két kính. */
const Edges: React.FC<{ size: V3; opacity: number }> = ({ size, opacity }) => {
  const geo = useMemo(() => new EdgesGeometry(new BoxGeometry(...size)), [size[0], size[1], size[2]]);
  return (
    <lineSegments geometry={geo}>
      <lineBasicMaterial color={COL.lit} transparent opacity={opacity} />
    </lineSegments>
  );
};

/** Két nhớ: hộp kính trong mờ + cạnh trắng. `rise` 0..1 nhô lên từ sàn; `glow` 0..1 cạnh sáng hơn. */
export const Vault: React.FC<{ pos?: V3; rise?: number; glow?: number; size?: V3 }> = ({ pos = [0, 0, 0], rise = 1, glow = 0, size = [2.2, 1.7, 2.2] }) => (
  <group position={[pos[0], pos[1] + (rise - 1) * size[1] + size[1] / 2, pos[2]]} scale={[1, Math.max(0.001, rise), 1]}>
    <mesh>
      <boxGeometry args={size} />
      <meshStandardMaterial color="#cfd2da" transparent opacity={0.08 + 0.05 * glow} roughness={0.2} depthWrite={false} />
    </mesh>
    <Edges size={size} opacity={0.55 + 0.45 * glow} />
    {/* đáy két nhận bóng của khối bên trong */}
    <mesh position={[0, -size[1] / 2 + 0.02, 0]} receiveShadow>
      <boxGeometry args={[size[0], 0.04, size[2]]} />
      <meshStandardMaterial color={COL.dark} />
    </mesh>
  </group>
);

/** Khối ngữ cảnh: xám → trắng khi `lit`. */
export const Token: React.FC<{ pos: V3; lit?: number; s?: number; rot?: number }> = ({ pos, lit = 0, s = 0.5, rot = 0 }) => (
  <mesh position={pos} rotation={[0, rot, 0]} scale={Math.max(0.001, s)} castShadow receiveShadow>
    <boxGeometry args={[1, 1, 1]} />
    <meshStandardMaterial color={lit > 0.5 ? COL.lit : COL.light} emissive={COL.lit} emissiveIntensity={0.25 * lit} roughness={0.6} />
  </mesh>
);

/** Bong bóng chat dạng tấm (phiến dẹt + đuôi nhỏ). */
export const Bubble: React.FC<{ pos: V3; w?: number; lit?: number; flip?: boolean }> = ({ pos, w = 1.5, lit = 0, flip = false }) => (
  <group position={pos}>
    <mesh castShadow receiveShadow>
      <boxGeometry args={[w, 0.7, 0.14]} />
      <meshStandardMaterial color={lit > 0.5 ? COL.light : COL.grey} roughness={0.8} />
    </mesh>
    <mesh position={[(flip ? 1 : -1) * (w / 2 - 0.2), -0.42, 0]} rotation={[0, 0, Math.PI / 4]} castShadow>
      <boxGeometry args={[0.2, 0.2, 0.14]} />
      <meshStandardMaterial color={lit > 0.5 ? COL.light : COL.grey} roughness={0.8} />
    </mesh>
    {/* 2 vạch "chữ" trên bóng */}
    {[0.12, -0.1].map((y, i) => (
      <mesh key={i} position={[-w * 0.08 * i, y, 0.075]}>
        <boxGeometry args={[w * (0.7 - 0.2 * i), 0.07, 0.01]} />
        <meshStandardMaterial color={COL.dark} />
      </mesh>
    ))}
  </group>
);

export const p01 = (f: number, a: number, d: number, easing = easeIO) => interpolate(f, [a, a + d], [0, 1], { ...clamp, easing });
