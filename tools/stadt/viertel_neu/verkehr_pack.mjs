// verkehr_roh.glb → stadt/v/verkehr.glb: сжатие meshopt. node verkehr_pack.mjs <roh> <ziel> (NODE_PATH с @gltf-transform и meshoptimizer)
import {createRequire} from 'module';const rq=createRequire(process.env.NM+'/x.js'),im=n=>import(rq.resolve(n));
const {NodeIO}=await im('@gltf-transform/core'),{ALL_EXTENSIONS}=await im('@gltf-transform/extensions'),{weld,dedup,prune,meshopt}=await im('@gltf-transform/functions'),{MeshoptEncoder,MeshoptDecoder}=await im('meshoptimizer');
await MeshoptEncoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});const d=await io.read(process.argv[2]);
for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){const na=d.getRoot().listNodes().find(n=>n.getMesh()===m)?.getName()||m.getName();if(/^bus/.test(na))continue;if(/karosse/.test(na))p.setAttribute('COLOR_0',null);else p.setAttribute('TEXCOORD_0',null)}
await d.transform(weld(),dedup(),prune({keepAttributes:true}),meshopt({encoder:MeshoptEncoder,level:'high'}));await io.write(process.argv[3],d);
for(const n of d.getRoot().listNodes()){const p=n.getMesh()?.listPrimitives()[0];if(p)console.log(n.getName(),p.getIndices().getCount()/3,p.listSemantics().join(),n.getScale()[0].toFixed(3))}
