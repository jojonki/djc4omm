// CAD から印刷用の STL を書き出す。
// usage: cd tools && npm install && node export-stl.mjs
import {createOpenSCAD} from 'openscad-wasm';
import fs from 'node:fs';

const V1 = new URL('../models/v1/', import.meta.url);
const PARTS = {
  platter: ['platter', 'grip_plate', 'platter_base', 'ring', 'nut'],
  stand: ['stand'],
  buttons: ['button_base', 'button_cover', 'mcu_base', 'cable_holder'],
};
for (const [file, parts] of Object.entries(PARTS)) {
  for (const part of parts) {
    const scad = (await createOpenSCAD({printErr: t => /WARN|ERR/.test(t) && console.log(t)})).getInstance();
    scad.FS.writeFile('/a.scad', fs.readFileSync(new URL(`cad/${file}.scad`, V1)));
    const code = scad.callMain(['--backend=Manifold', '--export-format=binstl',
      ...(file === 'stand' ? [] : ['-D', `part="${part}"`]), '-o', '/a.stl', '/a.scad']);
    if (code) throw new Error(`${part}: ${code}`);
    fs.writeFileSync(new URL(`stl/${part}.stl`, V1), scad.FS.readFile('/a.stl'));
    console.log(`stl/${part}.stl`);
  }
}
