// Use an environment with the supported @oai/artifact-tool installed;
// native desktop/export may be used instead for unsupported objects/fonts.
import fs from 'node:fs/promises';
import path from 'node:path';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';
const [input,out,...which]=process.argv.slice(2);
if(!input||!out)throw Error('Usage: node render_pptx.mjs input.pptx preview [slide ...]');
await fs.mkdir(out,{recursive:true});
const deck=await PresentationFile.importPptx(await FileBlob.load(input));
const pages=which.length?which.map(Number):deck.slides.items.map((_,i)=>i+1);
for(const n of pages){
 if(n<1||n>deck.slides.items.length||!Number.isInteger(n))throw Error('Invalid page '+n);
 const img=await deck.export({slide:deck.slides.items[n-1],format:'png',scale:1.5});
 await fs.writeFile(path.join(out,n+'.png'),Buffer.from(await img.arrayBuffer()));
}
console.log('Rendered',pages.length,'of',deck.slides.items.length,'pages.');
