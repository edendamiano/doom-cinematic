/* Before distribution, remove the machine-local home directory stored in Blender's
   default file-browser panel. No vertex or mesh data is modified. Requires Node 24. */
const fs=require("node:fs"),path=require("node:path"),os=require("node:os"),z=require("node:zlib");
const target=process.argv[2]||'final3d';
const dir=process.argv[3]||'portable';
fs.mkdirSync(dir,{recursive:true});
let files=0;
for(const file of fs.readdirSync(target).filter(n=>n.endsWith(".blend"))){
 const source=fs.readFileSync(path.join(target,file));
 const b=source.subarray(0,7).toString()==='BLENDER'?Buffer.from(source):z.zstdDecompressSync(source);
 if(b.subarray(0,7).toString()!=='BLENDER'||!b.subarray(-40).includes('ENDB'))throw new Error('Unexpected file '+file);
 const home=Buffer.from(os.homedir()+'\0');
 let c=0;
 if(home.length>4)for(let i=b.indexOf(home);i>=0;i=b.indexOf(home,i+home.length)){
  b.fill(0,i,i+home.length);b.write('//',i);c++
 }
 for(const needle of ['/Users/','/home/','/private/var/','/var/folders/','/Library/Frameworks/','/Applications/','Documents/Codex/',os.homedir()]){
  if(needle.length>3 && b.includes(needle))throw new Error('Inspect local file reference in '+file)
 }
 const output=z.zstdCompressSync(b,{params:{[z.constants.ZSTD_c_compressionLevel]:5}});
 if(!b.equals(z.zstdDecompressSync(output)))throw new Error('Roundtrip failure');
 fs.writeFileSync(path.join(dir,file),output);
 console.log(file,'home fields cleared',c);
 files++
}
if(files!==12)throw new Error('Expected 12 models, got '+files)
