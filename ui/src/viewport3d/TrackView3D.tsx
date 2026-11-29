import { useCallback, useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import type { Corridor, Telemetry } from '../api/types';
import { boundsOf } from '../circuit/geometry';
import { cameraPose, carSample, pathSegmentArrays, type ViewFace } from './scene';

export interface Renderer3D { setSize(w: number, h: number, updateStyle?: boolean): void; setPixelRatio(r: number): void; render(scene: THREE.Scene, camera: THREE.Camera): void; dispose(): void }
export type RendererFactory = (canvas: HTMLCanvasElement) => Renderer3D;
export const webglRendererFactory: RendererFactory = (canvas) => new THREE.WebGLRenderer({ canvas, antialias: true });

function niceGridSize(span: number): number {
  const power = 10 ** Math.floor(Math.log10(Math.max(span, 1)));
  const scaled = Math.ceil(span / power);
  return (scaled <= 1 ? 1 : scaled <= 2 ? 2 : scaled <= 5 ? 5 : 10) * power;
}

function disposeObject(object: THREE.Object3D) {
  object.traverse((child) => {
    if (child instanceof THREE.Mesh || child instanceof THREE.Line || child instanceof THREE.LineLoop || child instanceof THREE.LineSegments || child instanceof THREE.GridHelper) {
      child.geometry.dispose();
      if (Array.isArray(child.material)) child.material.forEach((material) => material.dispose());
      else child.material.dispose();
    }
  });
}

export function TrackView3D(props: { corridor: Corridor; telemetry?: Telemetry; face: ViewFace; zoom: number; panX: number; timeIndex: number; createRenderer?: RendererFactory; onError?: (message: string) => void }) {
  const { corridor, telemetry, face, zoom, panX, timeIndex, createRenderer, onError } = props;
  const wrapperRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const rendererRef = useRef<Renderer3D>(undefined);
  const sceneRef = useRef<THREE.Scene>(undefined);
  const cameraRef = useRef<THREE.PerspectiveCamera>(undefined);
  const markerRef = useRef<THREE.Mesh>(undefined);
  const boundsRef = useRef<ReturnType<typeof boundsOf> | null>(null);
  const spanRef = useRef(1);
  const viewRef = useRef({ face, zoom, panX });
  viewRef.current = { face, zoom, panX };
  const [error, setError] = useState<string | null>(null);
  const errorReported = useRef(false);

  const renderNow = useCallback(() => {
    const renderer = rendererRef.current;
    const scene = sceneRef.current;
    const camera = cameraRef.current;
    const wrapper = wrapperRef.current;
    const bounds = boundsRef.current;
    if (!renderer || !scene || !camera || !wrapper || !bounds) return;
    const width = wrapper.clientWidth || 800;
    const height = wrapper.clientHeight || 460;
    renderer.setPixelRatio(window.devicePixelRatio || 1);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.near = spanRef.current / 1000;
    camera.far = spanRef.current * 20;
    camera.updateProjectionMatrix();
    const pose = cameraPose(viewRef.current.face, bounds, viewRef.current.zoom, viewRef.current.panX);
    camera.position.set(...pose.position);
    camera.up.set(...pose.up);
    camera.lookAt(...pose.target);
    renderer.render(scene, camera);
  }, []);

  useEffect(() => {
    if (!canvasRef.current) return;
    try {
      rendererRef.current = (createRenderer ?? webglRendererFactory)(canvasRef.current);
      sceneRef.current = new THREE.Scene();
      cameraRef.current = new THREE.PerspectiveCamera(45, 1, 0.1, 2000);
    } catch (reason: unknown) {
      const message = reason instanceof Error ? reason.message : String(reason);
      setError(message);
      if (!errorReported.current) { errorReported.current = true; onError?.(message); }
      return;
    }
    return () => {
      rendererRef.current?.dispose();
      rendererRef.current = undefined;
      sceneRef.current = undefined;
      cameraRef.current = undefined;
    };
  }, []);

  useEffect(() => {
    const scene = sceneRef.current;
    if (!scene || !rendererRef.current) return;
    const telemetryPoints = telemetry ? (telemetry.channels.x_m?.values ?? []).map((x, index) => [x, telemetry.channels.y_m?.values[index] ?? null] as [number | null, number | null]) : [];
    const bounds = boundsOf([corridor.points, telemetryPoints]) ?? { minX: 0, maxX: 1, minY: 0, maxY: 1 };
    const span = Math.max(bounds.maxX - bounds.minX, bounds.maxY - bounds.minY, 1);
    boundsRef.current = bounds;
    spanRef.current = span;
    scene.clear();
    const grid = new THREE.GridHelper(niceGridSize(span), Math.max(1, Math.ceil(niceGridSize(span))));
    grid.rotation.x = Math.PI / 2;
    scene.add(grid);
    const centrelineGeometry = new THREE.BufferGeometry().setFromPoints(corridor.points.map(([x, y]) => new THREE.Vector3(x, y, 0)));
    const centrelineMaterial = new THREE.LineBasicMaterial({ color: '#8b98a8' });
    const centreline = corridor.closed_loop ? new THREE.LineLoop(centrelineGeometry, centrelineMaterial) : new THREE.Line(centrelineGeometry, centrelineMaterial);
    scene.add(centreline);
    const path = pathSegmentArrays(telemetry?.channels.x_m?.values ?? [], telemetry?.channels.y_m?.values ?? [], telemetry?.channels.speed_mps?.values, 0.05);
    const pathGeometry = new THREE.BufferGeometry();
    pathGeometry.setAttribute('position', new THREE.BufferAttribute(path.positions, 3));
    pathGeometry.setAttribute('color', new THREE.BufferAttribute(path.colours, 3));
    scene.add(new THREE.LineSegments(pathGeometry, new THREE.LineBasicMaterial({ vertexColors: true })));
    const marker = new THREE.Mesh(new THREE.BoxGeometry(span * 0.015, span * 0.015, span * 0.015), new THREE.MeshBasicMaterial({ color: '#f3bd54' }));
    markerRef.current = marker;
    scene.add(marker);
    renderNow();
    return () => {
      scene.traverse((object) => { if (object.parent === scene) disposeObject(object); });
      scene.clear();
      markerRef.current = undefined;
      boundsRef.current = null;
    };
  }, [corridor, telemetry]);

  useEffect(() => {
    const marker = markerRef.current;
    if (marker) {
      const sample = carSample(telemetry, timeIndex);
      marker.visible = sample !== null;
      if (sample) marker.position.set(sample.x, sample.y, spanRef.current * 0.0075);
    }
    renderNow();
  }, [renderNow, telemetry, timeIndex]);

  useEffect(() => {
    renderNow();
  }, [face, panX, renderNow, zoom]);

  useEffect(() => {
    const wrapper = wrapperRef.current;
    if (!wrapper || !rendererRef.current) return;
    const observer = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(renderNow) : undefined;
    observer?.observe(wrapper);
    renderNow();
    return () => observer?.disconnect();
  }, []);

  return <div ref={wrapperRef} className="fu-track-3d">
    <canvas ref={canvasRef} data-testid="track-view-3d" aria-label={`3D track view ${corridor.corridor_id}`} />
    {error ? <div data-testid="view3d-unavailable" role="alert">3D view unavailable: {error}</div> : null}
    <div data-testid="track-3d-claim" className="fu-track-3d-claim">{corridor.claim_level ?? 'Level-0 synthetic corridor'} · {corridor.corridor_id} · 3D view of a flat synthetic corridor</div>
  </div>;
}
