import { OrbitControls, Text } from "@react-three/drei";
import { Canvas } from "@react-three/fiber";
import { useMemo } from "react";
import * as THREE from "three";

function Word({ word, weight, position }) {
  const scale = 0.6 + weight * 1.4;
  const color = new THREE.Color().setHSL(0.6 - weight * 0.4, 0.8, 0.6);
  return (
    <group position={position} scale={scale}>
      <Text fontSize={0.35} color={color} anchorX="center" anchorY="middle">
        {word}
      </Text>
    </group>
  );
}

function WordsGroup({ words }) {
  const positioned = useMemo(() => {
    const arr = [];
    const radius = 3;
    words.forEach((w, i) => {
      const phi = Math.acos(1 - 2 * (i + 0.5) / words.length);
      const theta = Math.PI * (1 + Math.sqrt(5)) * i;
      const x = radius * Math.cos(theta) * Math.sin(phi);
      const y = radius * Math.sin(theta) * Math.sin(phi);
      const z = radius * Math.cos(phi);
      arr.push({ ...w, position: [x, y, z] });
    });
    return arr;
  }, [words]);

  return (
    <group>
      {positioned.map((item, idx) => (
        <Word key={item.word + idx} {...item} />
      ))}
    </group>
  );
}

export default function WordCloud3D({ words = [] }) {
  return (
    <Canvas camera={{ position: [0, 0, 8], fov: 50 }}>
      <color attach="background" args={["#020617"]} />
      <ambientLight intensity={0.8} />
      <directionalLight position={[5, 5, 5]} intensity={1.2} />
      <group rotation={[0.3, 0.3, 0]}>
        <WordsGroup words={words} />
      </group>
      <OrbitControls enableZoom enablePan enableRotate />
    </Canvas>
  );
}
