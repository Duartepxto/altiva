"use client";

import { CameraControls, CameraControlsImpl } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useRef } from "react";
import { MathUtils, PerspectiveCamera } from "three";
import { cars, type Car, type Vec3 } from "@/lib/cars";
import { bay, clampWalk, ENTRANCE, fromBlender, toGarage, viewpoint } from "@/lib/garage";
import { useStand } from "@/lib/store";

const { ACTION } = CameraControlsImpl;

/** Moves the visitor: along the aisle, up to a car, and into its seat. */
export function Rig({ car }: { car: Car | undefined }) {
  const ref = useRef<CameraControls>(null);
  const { size, gl } = useThree();
  const inside = useStand((s) => s.inside);
  const walk = useRef(ENTRANCE);
  const look = useRef({ x: 0, y: 0 });
  const fov = useRef(38);
  const first = useRef(true);
  const wide = size.width > 900;
  const calm = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  useEffect(() => {
    const c = ref.current;
    if (!c) return;
    const move = !first.current && !calm;
    first.current = false;
    c.smoothTime = 0.75;
    if (!car) {
      c.mouseButtons.left = c.mouseButtons.right = c.mouseButtons.wheel = c.mouseButtons.middle = ACTION.NONE;
      c.touches.one = c.touches.two = c.touches.three = ACTION.NONE;
      c.minDistance = 0;
      c.maxDistance = 100;
      c.minPolarAngle = 0;
      c.maxPolarAngle = Math.PI;
      c.azimuthRotateSpeed = c.polarRotateSpeed = 1;
      fov.current = wide ? 40 : 58;
      void c.setFocalOffset(0, 0, 0, move);
      void c.setLookAt(0, 1.55, walk.current, 0, 1.15, walk.current - 9, move);
      return;
    }
    const b = bay(cars.indexOf(car));
    c.mouseButtons.left = ACTION.ROTATE;
    c.touches.one = ACTION.TOUCH_ROTATE;
    c.mouseButtons.wheel = ACTION.DOLLY;
    c.touches.two = ACTION.TOUCH_DOLLY;
    c.mouseButtons.right = c.mouseButtons.middle = c.touches.three = ACTION.NONE;
    if (inside) {
      const shift = useStand.getState().ready[car.slug] ?? [0, 0, 0];
      const [from, to] = [car.olhos.de, car.olhos.para].map((p) => {
        const [x, y, z] = fromBlender(p);
        return toGarage(b, [x - shift[0], y, z - shift[2]]);
      }) as [Vec3, Vec3];
      const len = Math.hypot(to[0] - from[0], to[1] - from[1], to[2] - from[2]);
      const at = from.map((v, i) => v + ((to[i] ?? 0) - v) / len / 100) as Vec3; // orbiting a point 1 cm ahead is looking around
      c.minDistance = c.maxDistance = 0.01;
      c.minPolarAngle = 0.9;
      c.maxPolarAngle = 2.1;
      c.azimuthRotateSpeed = c.polarRotateSpeed = -0.35;
      c.mouseButtons.wheel = c.touches.two = ACTION.NONE;
      fov.current = 62;
      void c.setFocalOffset(0, 0, 0, false);
      void c.setLookAt(...from, ...at, false);
      return;
    }
    walk.current = clampWalk(b.position[2] + 7, cars.length);
    c.minDistance = 0;
    c.maxDistance = 100;
    c.minPolarAngle = 0.55;
    c.maxPolarAngle = 1.53;
    c.azimuthRotateSpeed = c.polarRotateSpeed = 0.6;
    fov.current = wide ? 34 : 52;
    const from = viewpoint(b, wide ? 7.1 : 8.4);
    void c.setLookAt(...from, b.position[0], 0.62, b.position[2], move);
    void c.setFocalOffset(wide ? -1 : 0, wide ? 0.12 : 1.05, 0, move);
    const t = window.setTimeout(() => {
      c.minDistance = 3.1;
      c.maxDistance = 8.6;
    }, 2600);
    return () => window.clearTimeout(t);
  }, [car, inside, wide, calm]);

  // Walking: wheel, drag and arrow keys, only while no car is chosen.
  useEffect(() => {
    if (car) return;
    const el = gl.domElement;
    let grip: { x: number; y: number } | null = null;
    const go = (d: number) => (walk.current = clampWalk(walk.current + d, cars.length));
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      go(-e.deltaY * 0.008);
    };
    const down = (e: PointerEvent) => (grip = { x: e.clientX, y: e.clientY });
    const moved = (e: PointerEvent) => {
      look.current = { x: (e.clientX / window.innerWidth) * 2 - 1, y: (e.clientY / window.innerHeight) * 2 - 1 };
      if (!grip) return;
      go(-(e.clientY - grip.y) * 0.03);
      grip = { x: e.clientX, y: e.clientY };
    };
    const up = () => (grip = null);
    const key = (e: KeyboardEvent) => {
      if (e.key === "ArrowUp") go(-2.6);
      if (e.key === "ArrowDown") go(2.6);
    };
    el.addEventListener("wheel", wheel, { passive: false });
    el.addEventListener("pointerdown", down);
    window.addEventListener("pointermove", moved);
    window.addEventListener("pointerup", up);
    window.addEventListener("pointercancel", up);
    window.addEventListener("keydown", key);
    return () => {
      el.removeEventListener("wheel", wheel);
      el.removeEventListener("pointerdown", down);
      window.removeEventListener("pointermove", moved);
      window.removeEventListener("pointerup", up);
      window.removeEventListener("pointercancel", up);
      window.removeEventListener("keydown", key);
    };
  }, [car, gl]);

  useFrame(({ camera }, dt) => {
    const c = ref.current;
    if (c && !car && !first.current) {
      const { x, y } = look.current;
      void c.setLookAt(x * 0.5, 1.55, walk.current, x * 2.2, 1.15 - y * 0.35, walk.current - 9, !calm);
    }
    if (camera instanceof PerspectiveCamera && Math.abs(camera.fov - fov.current) > 0.01) {
      camera.near = inside ? 0.03 : 0.12;
      camera.fov = inside || calm ? fov.current : MathUtils.damp(camera.fov, fov.current, 3, dt);
      camera.updateProjectionMatrix();
    }
  });
  return <CameraControls ref={ref} makeDefault />;
}
