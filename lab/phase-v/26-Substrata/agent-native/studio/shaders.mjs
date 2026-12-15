import * as T from 'three';import {color,positionLocal,sin,mix,uniform} from 'three/tsl';
// Parametric TSL material: shared parameters are plain scene data; no arbitrary shader code.
export function signalMaterial(){const phase=uniform(0),strength=uniform(.6);const m=new T.MeshStandardNodeMaterial({metalness:.52,roughness:.28});
 const band=sin(positionLocal.y.mul(12).add(positionLocal.x.mul(5)).add(phase)).mul(.5).add(.5);
 m.colorNode=mix(color(0x102b35),color(0x6be6ca),band.mul(strength));m.emissiveNode=color(0x1dd8b4).mul(band.mul(strength).mul(.7));
 return {material:m,phase,strength}}

