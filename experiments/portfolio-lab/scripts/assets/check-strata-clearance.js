import { Vector3, Triangle } from 'three';

// On each spline segment the path is cubic. Recover the two inner Bezier
// controls from samples at thirds, then bound the whole convex hull.
function boundSegment(curve, start, end) {
  const a = curve.getPoint(start);
  const b = curve.getPoint((2 * start + end) / 3);
  const c = curve.getPoint((start + 2 * end) / 3);
  const d = curve.getPoint(end);
  const u = b.clone().multiplyScalar(18).addScaledVector(c,-9)
    .addScaledVector(a,-5).addScaledVector(d,2).divideScalar(6);
  const v = c.clone().multiplyScalar(18).addScaledVector(b,-9)
    .addScaledVector(d,-5).addScaledVector(a,2).divideScalar(6);
  const center = curve.getPoint((start + end) / 2);
  return { center, radius: Math.max(...[a,u,v,d].map(p => p.distanceTo(center))) };
}

export function clearance(scene, curves, profile) {
  const triangles = [];
  scene.updateMatrixWorld(true);
  scene.traverse(mesh => {
    if (!mesh.isMesh) return;
    const { index, attributes } = mesh.geometry;
    const point = i => new Vector3().fromBufferAttribute(attributes.position, index ? index.getX(i) : i)
      .applyMatrix4(mesh.matrixWorld);
    const count = index ? index.count : attributes.position.count;
    for (let i = 0; i < count; i += 3) {
      triangles.push({ name:mesh.name, face:new Triangle(point(i), point(i+1), point(i+2)) });
    }
  });

  const { position, points } = curves[profile];
  const aspect = profile === 'desktop' ? 16/9 : 9/16;
  // A sphere containing the near rectangle also encloses the pyramid
  // between the eye and that rectangle, for any camera orientation.
  const eyeRadius = Math.max(...points.map(key => {
    const h = key.near * Math.tan(key.fov * Math.PI / 360);
    return Math.hypot(key.near, h, aspect*h);
  }));
  const steps = (points.length-1)*32;
  const closest = new Vector3();
  let worst = { lowerBound:Infinity };
  for (let i = 0; i < steps; i++) {
    const start = i / steps;
    const end = (i+1) / steps;
    const {center, radius} = boundSegment(position,start,end);
    for (const {name,face} of triangles) {
      face.closestPointToPoint(center,closest);
      const lowerBound = center.distanceTo(closest) - radius - eyeRadius;
      if (lowerBound < worst.lowerBound) worst = {lowerBound, name, start, end};
    }
  }
  if (!Number.isFinite(worst.lowerBound) || worst.lowerBound <= 0) {
    throw new Error('Unresolved camera clearance ' + JSON.stringify(worst));
  }
  return { ...worst, eyeRadius, steps, triangleCount:triangles.length };
}
