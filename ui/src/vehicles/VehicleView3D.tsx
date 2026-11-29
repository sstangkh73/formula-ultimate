import { useCallback, useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { Vehicle } from '../api/types';
import { webglRendererFactory, type Renderer3D, type RendererFactory } from '../viewport3d/TrackView3D';

export type { Renderer3D, RendererFactory } from '../viewport3d/TrackView3D';

function disposeObject(object: THREE.Object3D) {
  object.traverse((child) => {
    if (child instanceof THREE.Mesh || child instanceof THREE.Line || child instanceof THREE.LineSegments || child instanceof THREE.GridHelper) {
      child.geometry.dispose();
      const materials = Array.isArray(child.material) ? child.material : [child.material];
      materials.forEach((material) => material.dispose());
    }
  });
}

function addPlaceholder(scene: THREE.Scene) {
  const body = new THREE.Mesh(new THREE.BoxGeometry(3.2, 1.2, 0.7), new THREE.MeshStandardMaterial({ color: '#3b82c4' }));
  body.position.y = 0.9;
  scene.add(body);
  for (const x of [-1.1, 1.1]) for (const z of [-0.48, 0.48]) {
    const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.25, 16), new THREE.MeshStandardMaterial({ color: '#20242a' }));
    wheel.rotation.x = Math.PI / 2;
    wheel.position.set(x, 0.35, z);
    scene.add(wheel);
  }
}

const isContent = (child: THREE.Object3D) => !(child instanceof THREE.Light) && !(child instanceof THREE.GridHelper);

// Frame the camera on the vehicle's bounding box so a model of any size fits the view.
function frameCamera(scene: THREE.Scene, camera: THREE.PerspectiveCamera) {
  const box = new THREE.Box3();
  scene.children.filter(isContent).forEach((child) => box.expandByObject(child));
  if (box.isEmpty()) return;
  const center = box.getCenter(new THREE.Vector3());
  const radius = Math.max(box.getSize(new THREE.Vector3()).length() / 2, 0.01);
  const distance = (radius / Math.sin(THREE.MathUtils.degToRad(camera.fov) / 2)) * 1.1;
  camera.position.copy(center).add(new THREE.Vector3(1, 0.6, 1).normalize().multiplyScalar(distance));
  camera.near = distance / 100;
  camera.far = distance * 100;
  camera.lookAt(center);
}

export function VehicleView3D(props: { vehicle?: Vehicle; loadModel?: (id: string) => Promise<ArrayBuffer>; modelVersion?: number; createRenderer?: RendererFactory; onError?: (message: string) => void }) {
  const { vehicle, loadModel, modelVersion = 0, createRenderer, onError } = props;
  const wrapperRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const rendererRef = useRef<Renderer3D>(undefined);
  const sceneRef = useRef<THREE.Scene>(undefined);
  const cameraRef = useRef<THREE.PerspectiveCamera>(undefined);
  const [error, setError] = useState<string | null>(null);
  const errorReported = useRef(false);

  const renderNow = useCallback(() => {
    const wrapper = wrapperRef.current;
    const renderer = rendererRef.current;
    const scene = sceneRef.current;
    const camera = cameraRef.current;
    if (!wrapper || !renderer || !scene || !camera) return;
    frameCamera(scene, camera);
    const width = wrapper.clientWidth || 640;
    const height = wrapper.clientHeight || 360;
    renderer.setPixelRatio(window.devicePixelRatio || 1);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.render(scene, camera);
  }, []);

  const reportError = useCallback((reason: unknown) => {
    const message = reason instanceof Error ? reason.message : String(reason);
    setError(message);
    if (!errorReported.current) { errorReported.current = true; onError?.(message); }
  }, [onError]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    try {
      rendererRef.current = (createRenderer ?? webglRendererFactory)(canvas);
      sceneRef.current = new THREE.Scene();
      sceneRef.current.add(new THREE.AmbientLight('#ffffff', 1.4));
      const light = new THREE.DirectionalLight('#ffffff', 2);
      light.position.set(4, 8, 6);
      sceneRef.current.add(light);
      sceneRef.current.add(new THREE.GridHelper(8, 8));
      cameraRef.current = new THREE.PerspectiveCamera(45, 1, 0.01, 1000);
      renderNow();
    } catch (reason: unknown) { reportError(reason); }
    return () => {
      if (sceneRef.current) { sceneRef.current.traverse((object) => { if (object.parent === sceneRef.current) disposeObject(object); }); sceneRef.current.clear(); }
      rendererRef.current?.dispose();
      rendererRef.current = undefined;
      sceneRef.current = undefined;
      cameraRef.current = undefined;
    };
  }, [createRenderer, renderNow, reportError]);

  useEffect(() => {
    const scene = sceneRef.current;
    if (!scene) return;
    let stale = false;
    setError(null);
    errorReported.current = false;
    scene.children.filter(isContent).forEach((child) => { disposeObject(child); scene.remove(child); });
    if (!vehicle?.has_model || !loadModel) addPlaceholder(scene);
    else {
      void loadModel(vehicle.vehicle_id).then((buffer) => {
        if (stale) return;
        new GLTFLoader().parse(buffer, '', (gltf) => { if (!stale) { scene.add(gltf.scene); renderNow(); } }, (reason) => { if (!stale) { addPlaceholder(scene); reportError(reason); renderNow(); } });
      }).catch((reason: unknown) => { if (!stale) { addPlaceholder(scene); reportError(reason); renderNow(); } });
    }
    renderNow();
    return () => { stale = true; };
  }, [loadModel, modelVersion, renderNow, reportError, vehicle?.has_model, vehicle?.vehicle_id]);

  useEffect(() => {
    const wrapper = wrapperRef.current;
    if (!wrapper) return;
    const observer = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(renderNow) : undefined;
    observer?.observe(wrapper);
    renderNow();
    return () => observer?.disconnect();
  }, [renderNow]);

  return <div ref={wrapperRef} className="fu-vehicle-3d">
    <canvas ref={canvasRef} data-testid="vehicle-3d" aria-label={`3D vehicle view ${vehicle?.name ?? 'placeholder'}`} />
    {error ? <div data-testid="vehicle-3d-error" role="alert">3D vehicle unavailable: {error}</div> : null}
    <div data-testid="vehicle-3d-claim" className="fu-vehicle-3d-claim">3D model is display only · {vehicle?.claim_level ?? 'Level-0'}</div>
  </div>;
}
