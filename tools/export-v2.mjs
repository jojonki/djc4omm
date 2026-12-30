// djc4omm v2（A04）。v1 の印刷データには書き込まない。
import {createOpenSCAD} from 'openscad-wasm';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const models = new URL('../models/', import.meta.url);
const folder = fileURLToPath(new URL('v2/', models));
const parts = ['stand','button_cover','platter_base','platter','grip_plate','mcu_base'];
for (const part of process.argv.length > 2 ? process.argv.slice(2) : parts) {
  if (!parts.includes(part)) throw new Error(part);
  const output = folder + 'stl/' + part + '.stl';
  if (part === 'mcu_base') {
    const cli = process.env.SOLIDCRAFT_CLI || '/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli';
    execFileSync(cli, ['run',folder+'cad/mcu_base.json','--out',output,'--chord','0.01',
      '--flat-faces','compact','--curved-faces','chord']);
  } else {
    const scad = (await createOpenSCAD({printErr: t => /WARN|ERR/.test(t) && console.log(t)})).getInstance();
    for (const dir of ['v2','v1']) scad.FS.mkdirTree('/'+dir+'/cad');
    for (const p of ['v2/cad/v2.scad','v1/cad/platter.scad','v1/cad/stand.scad'])
      scad.FS.writeFile('/'+p,fs.readFileSync(new URL(p,models)));
    const code = scad.callMain(['--backend=Manifold','--export-format=binstl',
      '-D','part="'+part+'"','-o','/p.stl','/v2/cad/v2.scad']);
    if (code) throw new Error(part+': '+code);
    fs.writeFileSync(output,scad.FS.readFile('/p.stl'));
  }
  console.log('v2',part);
}
