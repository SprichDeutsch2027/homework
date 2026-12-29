// Человек Rocketbox → лёгкая модель для сайта: только нужные формы лица, WebP 1024/512, meshopt. node leute.mjs ID…
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {prune,dedup,quantize,meshopt,textureCompress,resample} from '@gltf-transform/functions';
import {MeshoptDecoder,MeshoptEncoder} from 'meshoptimizer';import sharp from 'sharp';import fs from 'fs';
await MeshoptDecoder.ready;await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const KEEP=['AA_VI_01_PP','AA_VI_02_FF','AA_VI_03_TH','AA_VI_04_DD','AA_VI_05_KK','AA_VI_06_CH','AA_VI_07_SS','AA_VI_08_nn','AA_VI_09_RR','AA_VI_10_aa','AA_VI_11_E','AA_VI_12_I','AA_VI_13_O','AA_VI_14_U','AK_01_BrowDownLeft','AK_02_BrowDownRight','AK_03_BrowInnerUp','AK_04_BrowOuterUpLeft','AK_05_BrowOuterUpRight','AK_07_CheekSquintLeft','AK_08_CheekSquintRight','AK_09_EyeBlinkLeft','AK_10_EyeBlinkRight','AK_11_EyeLookDownLeft','AK_12_EyeLookDownRight','AK_13_EyeLookInLeft','AK_14_EyeLookInRight','AK_15_EyeLookOutLeft','AK_16_EyeLookOutRight','AK_17_EyeLookUpLeft','AK_18_EyeLookUpRight','AK_19_EyeSquintLeft','AK_20_EyeSquintRight','AK_21_EyeWideLeft','AK_22_EyeWideRight','AK_25_JawOpen','AK_27_MouthClose','AK_28_MouthDimpleLeft','AK_29_MouthDimpleRight','AK_30_MouthFrownLeft','AK_31_MouthFrownRight','AK_32_MouthFunnel','AK_34_MouthLowerDownLeft','AK_35_MouthLowerDownRight','AK_36_MouthPressLeft','AK_37_MouthPressRight','AK_38_MouthPucker','AK_44_MouthSmileLeft','AK_45_MouthSmileRight','AK_46_MouthStretchLeft','AK_47_MouthStretchRight','AK_48_MouthUpperUpLeft','AK_49_MouthUpperUpRight','AK_50_NoseSneerLeft','AK_51_NoseSneerRight'];
for(const id of process.argv.slice(2)){
 const src=`/tmp/rb/a/${id}.objects.glb`;const d=await io.read(src);
 for(const m of d.getRoot().listMeshes()){const N=m.getExtras().targetNames;const ix=KEEP.map(k=>N.indexOf(k));
  for(const p of m.listPrimitives()){const T=p.listTargets();const head=/head/.test(p.getMaterial().getName())||/opacity/.test(p.getMaterial().getName());T.forEach((t,i)=>{if(!ix.includes(i))p.removeTarget(t);});
   for(const t of p.listTargets()){for(const s of t.listSemantics())if(s!=='POSITION'&&s!=='NORMAL')t.setAttribute(s,null)}}
  const kept=N.filter((n,i)=>ix.includes(i));m.setExtras({targetNames:kept});m.setWeights(kept.map(()=>0));for(const n of d.getRoot().listNodes())if(n.getMesh()===m)n.setWeights(kept.map(()=>0));}
 if(!fs.existsSync(`/tmp/rb/a/${id}.info`)){const i=d.getRoot().listMaterials().map(m=>[m.getName(),m.getAlphaMode(),m.getDoubleSided(),['BaseColor','Normal','MetallicRoughness','Occlusion'].map(k=>{const t=m['get'+k+'Texture']();return t?k+' '+t.getSize()+' '+Math.round(t.getImage().length/1024)+'K':''}).filter(Boolean).join('; '),m.getRoughnessFactor(),m.getMetallicFactor()]);console.log(id,JSON.stringify(i));fs.writeFileSync(`/tmp/rb/a/${id}.info`,JSON.stringify(i))}
 // волосы: цвет растягиваем под прозрачные края — без светлых точек
 for(const m of d.getRoot().listMaterials())if(/opacity/.test(m.getName())&&m.getBaseColorTexture()){const t=m.getBaseColorTexture(),{data:a,info:I}=await sharp(t.getImage()).resize(1024,1024,{fit:'fill'}).ensureAlpha().raw().toBuffer({resolveWithObject:true}),W=I.width,H=I.height,ok=new Uint8Array(W*H);let S=[0,0,0,0];for(let i=0;i<W*H;i++)if(a[i*4+3]>150){ok[i]=1;S[0]+=a[i*4];S[1]+=a[i*4+1];S[2]+=a[i*4+2];S[3]++}
  for(let k=0;k<14;k++){const n=[];for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){const i=y*W+x;if(ok[i])continue;let r=0,g=0,b=0,c=0;for(const j of[i-1,i+1,i-W,i+W,i-W-1,i-W+1,i+W-1,i+W+1])if(ok[j]){r+=a[j*4];g+=a[j*4+1];b+=a[j*4+2];c++}if(c){a[i*4]=r/c;a[i*4+1]=g/c;a[i*4+2]=b/c;n.push(i)}}for(const i of n)ok[i]=1}
  for(let i=0;i<W*H;i++)if(!ok[i]&&S[3]){a[i*4]=S[0]/S[3];a[i*4+1]=S[1]/S[3];a[i*4+2]=S[2]/S[3]}
  t.setImage(await sharp(a,{raw:{width:W,height:H,channels:4}}).webp({quality:84,alphaQuality:90,exact:true}).toBuffer()).setMimeType('image/webp')}
 await d.transform(prune({keepAttributes:false}),dedup(),
  textureCompress({encoder:sharp,targetFormat:'webp',resize:[2048,2048],quality:80,slots:/baseColor/,pattern:/head/i}),
  textureCompress({encoder:sharp,targetFormat:'webp',resize:[1024,1024],quality:82,slots:/baseColor/,pattern:/body/i}),
  textureCompress({encoder:sharp,targetFormat:'webp',resize:[1024,1024],quality:80,slots:/normal/}),
  textureCompress({encoder:sharp,targetFormat:'webp',resize:[512,512],quality:75,slots:/metallic|occlusion/}),
  meshopt({encoder:MeshoptEncoder,level:'medium'}));
 fs.mkdirSync('/tmp/wb/out/p',{recursive:true});await io.write(`/tmp/wb/out/p/${id}.glb`,d);console.log(id,Math.round(fs.statSync(`/tmp/wb/out/p/${id}.glb`).size/1024)+'K');
}
