import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import rail from '../dcc/umbral-veta-r1.5/export/camera-rail.json';
import modelUrl from '../dcc/umbral-veta-r1.5/export/umbral-veta-r1.5-opt.glb?url';

export async function createPlayer(frame) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.info.autoReset = false;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#192327');
  const camera = new THREE.PerspectiveCamera(35, 16 / 9, .05, 150);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const model = await loader.loadAsync(modelUrl);
  const anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  // Diffuse maps already include Cycles lighting and the AgX display transform.
  model.scene.traverse(mesh => {
    if (!mesh.isMesh) return;
    const { map } = mesh.material;
    if (!map) throw new Error('Missing Cycles bake: ' + mesh.name);
    map.anisotropy = anisotropy;
    mesh.material.dispose();
    mesh.material = new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide });
  });
  scene.add(model.scene);
  const canvas = renderer.domElement;
  frame.append(canvas);
  const curves = {};
  for (const profile of ['mobile','desktop']) {
    const points = rail[profile];
    const curve = key => new THREE.CatmullRomCurve3(points.map(point => new THREE.Vector3(...point[key])));
    curves[profile] = { position:curve('pos'), target:curve('target'), points };
  }

  function draw(profile, progress) {
    const {position,target,points} = curves[profile];
    const width = Math.round(frame.clientWidth * Math.min(devicePixelRatio, 1.5));
    camera.aspect = profile === 'mobile' ? 9/16 : 16/9;
    const height = Math.round(width / camera.aspect);
    if (canvas.width !== width || canvas.height !== height) renderer.setSize(width,height,false);
    const key = progress * (points.length - 1);
    const index = Math.min(points.length - 2, Math.floor(key));
    camera.fov = THREE.MathUtils.lerp(points[index].fov, points[index+1].fov, key-index);
    camera.position.copy(position.getPoint(progress));
    camera.lookAt(target.getPoint(progress));
    camera.updateProjectionMatrix();
    renderer.info.reset();
    renderer.render(scene,camera);
    return renderer.info.render.calls;
  }

  return { canvas, draw, scene, curves };
}
